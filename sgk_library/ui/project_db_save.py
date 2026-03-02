# -*- coding: utf-8 -*-
"""DB Save (Update) – separates Script

Policy:
- Speichern geht in die DB (project_file UPDATE), nicht auf Disk.
- Revision History kommt später: aktuell wird die bestehende project_file Zeile aktualisiert.

Erwartet Meta am Dokument:
  SGK_project_id
  SGK_project_file_id
"""

from PySide2 import QtWidgets, QtCore, QtGui
import importlib
import os
import tempfile
import hashlib
import re

try:
    import FreeCAD as App
except Exception:
    App = None
try:
    import FreeCADGui as Gui
except Exception:
    Gui = None

from sgk_library import db_settings
from sgk_library import meta
from sgk_library import session_state


def _mark_unmodified(doc):
    """Best-effort: clear modified flag so FreeCAD won't ask to save."""
    if not doc:
        return
    try:
        fn = getattr(doc, "setModified", None)
        if callable(fn):
            fn(False)
            return
    except Exception:
        pass
    try:
        doc.Modified = False
    except Exception:
        pass

def _read_doc_int(doc, key):
    if not doc or not key:
        return None
    val = None
    try:
        getter = getattr(doc, "getMeta", None)
        if callable(getter):
            val = getter(key)
    except Exception:
        val = None
    if not val:
        try:
            val = getattr(doc, key, "")
        except Exception:
            val = ""
    try:
        sval = str(val or "").strip()
        return int(sval) if sval.isdigit() else None
    except Exception:
        return None

def _pick_sgk_doc():
    """Pick doc to save, preferring registered SGK project docs."""
    docs_map = {}
    docs = []
    try:
        if App:
            docs_map = getattr(App, "listDocuments", lambda: {})()
            docs = list(docs_map.values())
    except Exception:
        docs_map = {}
        docs = []

    open_names = []
    try:
        open_names = [d.Name for d in docs if d]
    except Exception:
        open_names = []

    try:
        if Gui and getattr(Gui, "ActiveDocument", None):
            d = Gui.ActiveDocument.Document
            if d and session_state.get_for_doc(d.Name):
                return d
    except Exception:
        pass

    try:
        d = App.ActiveDocument if App else None
        if d and session_state.get_for_doc(d.Name):
            return d
    except Exception:
        pass

    one = session_state.pick_registered_doc_name(open_names)
    if one:
        try:
            return docs_map.get(one) or (App.getDocument(one) if App else None)
        except Exception:
            pass

    try:
        if Gui and getattr(Gui, "ActiveDocument", None):
            d = Gui.ActiveDocument.Document
            if d and meta.is_sgk_doc(d):
                return d
    except Exception:
        pass

    names = []
    for d in docs:
        try:
            names.append(f"{d.Name}:reg={bool(session_state.get_for_doc(d.Name))},sgk={meta.is_sgk_doc(d)}")
        except Exception:
            pass
    raise RuntimeError(
        "Dieses Dokument ist keinem DB-Projekt zugeordnet (Meta fehlt). "
        "Offene Dokumente: " + (", ".join(names) if names else "(keine)")
    )

def save_active_doc_to_db(parent=None):
    if not App:
        raise RuntimeError("FreeCAD App Modul nicht verfügbar.")
    doc = _pick_sgk_doc()
    return save_doc_to_db(doc)



class _DBSaveShortcut(QtCore.QObject):
    """Ctrl+S -> DB Save when active doc is SGK project."""
    def __init__(self, parent_widget):
        super().__init__(parent_widget)
        self._shortcut = QtWidgets.QShortcut(QtGui.QKeySequence("Ctrl+S"), parent_widget)
        self._shortcut.activated.connect(self.on_trigger)

    def on_trigger(self):
        try:
            res = save_active_doc_to_db()
            if res:
                pid, fid, sha, size = res
                App.Console.PrintMessage(
                    f"SGK Library: DB gespeichert (project_id={pid}, file_id={fid}, {size} bytes)\n"
                )
        except Exception as e:
            try:
                QtWidgets.QMessageBox.critical(None, "DB Speichern fehlgeschlagen", str(e))
            except Exception:
                pass

def install_ctrl_s_shortcut():
    """Install Ctrl+S shortcut in main window (best-effort)."""
    try:
        if not Gui:
            return False
        mw = Gui.getMainWindow()
        # avoid double install
        if mw.findChild(QtCore.QObject, "SGK_DB_SAVE_SHORTCUT"):
            return True
        # Create a lightweight handler object with an objectName
        handler = QtCore.QObject(mw)
        handler.setObjectName("SGK_DB_SAVE_SHORTCUT")
        # Use QShortcut directly (no QtGui import needed)
        sc = QtWidgets.QShortcut(QtGui.QKeySequence("Ctrl+S"), mw)
        sc.activated.connect(lambda: save_active_doc_to_db(mw))
        # keep refs
        handler._sgk_sc = sc  # type: ignore
        return True
    except Exception:
        return False



def save_doc_to_db(doc):
    """Save given FreeCAD document into DB (UPDATE project_file)."""
    if not App:
        raise RuntimeError("FreeCAD App Modul nicht verfügbar.")
    if not doc:
        raise RuntimeError("Kein Dokument angegeben.")

    progress = None
    try:
        parent = None
        try:
            parent = Gui.getMainWindow() if Gui else None
        except Exception:
            parent = None
        progress = QtWidgets.QProgressDialog("Speichere Projekt...", None, 0, 5, parent)
        progress.setWindowTitle("Speichern")
        progress.setCancelButton(None)
        progress.setMinimumDuration(0)
        progress.setValue(0)
    except Exception:
        progress = None

    def _step(val, text):
        if not progress:
            return
        try:
            progress.setLabelText(str(text))
            progress.setValue(int(val))
            QtWidgets.QApplication.processEvents()
        except Exception:
            pass

    # Determine linkage (meta object first, then session_state)
    _step(0, "PrÃ¼fe ProjektverknÃ¼pfung...")
    project_id, file_id = meta.get_project_link(doc)
    if not project_id or not file_id:
        st = session_state.get_for_doc(getattr(doc, "Name", ""))
        if st:
            project_id = st.get("project_id")
            file_id = st.get("project_file_id")
    if not project_id or not file_id:
        pid = _read_doc_int(doc, "SGK_project_id")
        fid = _read_doc_int(doc, "SGK_project_file_id")
        if pid and fid:
            project_id = pid
            file_id = fid
            try:
                meta.set_project_link(doc, project_id, file_id)
            except Exception:
                pass
            try:
                session_state.register_doc(getattr(doc, "Name", ""), project_id, file_id)
            except Exception:
                pass

    if not project_id or not file_id:
        raise RuntimeError("Dieses Dokument ist keinem DB-Projekt zugeordnet (Meta fehlt).")

    cfg = db_settings.as_dict()
    pf_cols = cfg.get("project_file_cols") or {}
    pf_table = cfg.get("project_file_table", "project_file")
    c_pid = pf_cols.get("project_id", "project_id")
    c_fn = pf_cols.get("filename", "filename")
    c_mt = pf_cols.get("mime_type", "mime_type")
    c_blob = pf_cols.get("bytes_blob", "bytes_blob")
    c_sha = pf_cols.get("sha256", "sha256")
    c_size = pf_cols.get("size_bytes", "size_bytes")
    c_created = pf_cols.get("created_at", "")

    # Use same MySQL connect helper as NewProject dialog
    try:
        from sgk_library.ui.project_new_dialog import _connect_mysql  # reuse
    except Exception as e:
        raise RuntimeError("DB Connect Helper fehlt: %s" % e)

    _step(1, "Verbinde mit Datenbank...")
    conn = _connect_mysql(cfg)

    tmp = None
    try:
        fd, tmp = tempfile.mkstemp(prefix="sgk_save_", suffix=".FCStd")
        os.close(fd)

        # Save to temp file
        _step(2, "Exportiere Dokument...")
        try:
            doc.saveAs(tmp)
        except Exception:
            # fallback: if saveAs fails, try saveCopy
            try:
                doc.saveCopy(tmp)
            except Exception as e:
                raise RuntimeError("FreeCAD Speichern fehlgeschlagen: %s" % e)

        _step(3, "Lese Daten...")
        with open(tmp, "rb") as f:
            data = f.read()

        sha = hashlib.sha256(data).hexdigest()
        size = len(data)

        cur = conn.cursor()
        set_cols = [
            f"`{c_blob}`=%s",
            f"`{c_sha}`=%s",
            f"`{c_size}`=%s",
            f"`{c_fn}`=%s",
            f"`{c_mt}`=%s",
        ]
        if c_created:
            set_cols.append(f"`{c_created}`=NOW()")
        sql = (
            f"UPDATE `{pf_table}` "
            f"SET {', '.join(set_cols)} "
            f"WHERE `id`=%s AND `{c_pid}`=%s"
        )
        filename = getattr(doc, "Label", None) or getattr(doc, "Name", None) or f"project_{project_id}.FCStd"
        if not str(filename).lower().endswith(".fcstd"):
            filename = str(filename) + ".FCStd"
        mime = "application/octet-stream"
        _step(4, "Schreibe Daten in DB...")
        cur.execute(sql, (data, sha, size, filename, mime, int(file_id), int(project_id)))
        if int(getattr(cur, "rowcount", 0) or 0) == 0:
            pf_field_map = {
                "project_id": int(project_id),
                "filename": filename,
                "mime_type": mime,
                "bytes_blob": data,
                "sha256": sha,
                "size_bytes": int(size),
            }
            pf_fields = [f"`{pf_cols.get(k,k)}`" for k in pf_field_map.keys()]
            pf_placeholders = ", ".join(["%s"] * len(pf_field_map))
            pf_sql = f"INSERT INTO `{pf_table}` ({', '.join(pf_fields)}) VALUES ({pf_placeholders})"
            cur.execute(pf_sql, tuple(pf_field_map.values()))
            new_id = None
            try:
                new_id = cur.lastrowid
            except Exception:
                new_id = None
            if not new_id:
                try:
                    cur2 = conn.cursor()
                    cur2.execute("SELECT LAST_INSERT_ID()")
                    new_id = cur2.fetchone()[0]
                except Exception:
                    new_id = None
            if new_id:
                file_id = int(new_id)
                try:
                    meta.set_project_link(doc, project_id, file_id)
                except Exception:
                    pass
                try:
                    session_state.register_doc(getattr(doc, "Name", ""), project_id, file_id)
                except Exception:
                    pass
                try:
                    doc.setMeta("SGK_project_file_id", str(file_id))
                except Exception:
                    pass
                try:
                    if hasattr(doc, "SGK_project_file_id"):
                        doc.SGK_project_file_id = str(file_id)
                except Exception:
                    pass
        conn.commit()
        try:
            cur.close()
        except Exception:
            pass

        # Mark unmodified (avoid FreeCAD save prompt)
        _mark_unmodified(doc)
        _step(5, "Fertig.")

        return int(project_id), int(file_id), sha, int(size)

    finally:
        try:
            if tmp and os.path.exists(tmp):
                os.remove(tmp)
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass
        try:
            if progress:
                progress.close()
        except Exception:
            pass
