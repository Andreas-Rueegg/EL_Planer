# -*- coding: utf-8 -*-
"""Project management dialog.

- Lists projects from DB (`project`)
- Buttons: open, edit, delete
- Open: loads newest FCStd from `project_file` blob into FreeCAD
- No permanent local files: uses temporary buffer and deletes it
"""

from PySide2 import QtWidgets
import importlib
import os
import tempfile
import hashlib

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
from sgk_library.ui import project_crm


def _connect_mysql(cfg):
    try:
        import mysql.connector  # type: ignore
        try:
            return mysql.connector.connect(
                host=cfg["host"],
                port=int(cfg["port"]),
                user=cfg["user"],
                password=cfg["password"],
                database=cfg["database"],
                charset=cfg.get("charset", "utf8mb4"),
                autocommit=False,
            )
        except Exception as e:
            raise RuntimeError("DB connection failed (mysql-connector): %s" % e)
    except ImportError:
        pass

    try:
        import pymysql  # type: ignore
        try:
            return pymysql.connect(
                host=cfg["host"],
                port=int(cfg["port"]),
                user=cfg["user"],
                password=cfg["password"],
                db=cfg["database"],
                charset=cfg.get("charset", "utf8mb4"),
                autocommit=False,
            )
        except Exception as e:
            raise RuntimeError("DB connection failed (pymysql): %s" % e)
    except ImportError:
        pass

    raise RuntimeError("No MySQL driver found. Install 'mysql-connector-python' or 'pymysql'.")


def _cfg():
    importlib.invalidate_caches()
    importlib.reload(db_settings)
    return db_settings.as_dict()


def _ensure_schema(conn, cfg):
    project_crm.ensure_crm_schema(conn, cfg)


def list_projects(limit=500, search_text=None, date_from=None, date_to=None):
    cfg = _cfg()
    conn = _connect_mysql(cfg)
    cols = cfg.get("project_cols") or {}
    table = cfg.get("project_table", "project")
    pk = cfg.get("project_pk", "id")

    sel = [
        "`%s` AS id" % pk,
        "`%s` AS project_no" % cols.get("project_no", "project_no"),
        "`%s` AS name" % cols.get("name", "name"),
        "`%s` AS customer" % cols.get("customer", "customer"),
        "`%s` AS address" % cols.get("address", "address"),
        "`%s` AS status" % cols.get("status", "status"),
        "`%s` AS created_at" % cols.get("created_at", "created_at"),
        "`%s` AS updated_at" % cols.get("updated_at", "updated_at"),
    ]
    where = []
    params = []
    if search_text:
        like = "%%%s%%" % search_text
        where.append(
            "(" + " OR ".join([
                "`%s` LIKE %%s" % cols.get("project_no", "project_no"),
                "`%s` LIKE %%s" % cols.get("name", "name"),
                "`%s` LIKE %%s" % cols.get("address", "address"),
                "`%s` LIKE %%s" % cols.get("status", "status"),
            ]) + ")"
        )
        params.extend([like, like, like, like])

    date_col = cols.get("updated_at", "updated_at")
    if date_from:
        where.append("`%s` >= %%s" % date_col)
        params.append(str(date_from) + " 00:00:00")
    if date_to:
        where.append("`%s` <= %%s" % date_col)
        params.append(str(date_to) + " 23:59:59")

    sql = "SELECT %s FROM `%s`" % (", ".join(sel), table)
    if where:
        sql += " WHERE " + " AND ".join(where)
    sql += " ORDER BY `%s` DESC LIMIT %%s" % pk

    try:
        _ensure_schema(conn, cfg)
        cur = conn.cursor()
        cur.execute(sql, tuple(params + [int(limit)]))
        rows = cur.fetchall()
        out = []
        for r in rows:
            out.append(
                {
                    "id": r[0],
                    "project_no": r[1],
                    "name": r[2],
                    "customer": r[3],
                    "address": r[4],
                    "status": r[5],
                    "created_at": r[6],
                    "updated_at": r[7],
                }
            )
        return out
    finally:
        try:
            conn.close()
        except Exception:
            pass


def get_project_detail(project_id):
    cfg = _cfg()
    conn = _connect_mysql(cfg)
    cols = cfg.get("project_cols") or {}
    table = cfg.get("project_table", "project")
    pk = cfg.get("project_pk", "id")

    names = {
        "project_no": cols.get("project_no", "project_no"),
        "name": cols.get("name", "name"),
        "customer": cols.get("customer", "customer"),
        "address": cols.get("address", "address"),
        "postal_code": cols.get("postal_code", "postal_code"),
        "city": cols.get("city", "city"),
        "canton": cols.get("canton", "canton"),
        "country_code": cols.get("country_code", "country_code"),
        "building_no": cols.get("building_no", "building_no"),
        "parcel_no": cols.get("parcel_no", "parcel_no"),
        "contact": cols.get("contact", "contact"),
        "email": cols.get("email", "email"),
        "phone": cols.get("phone", "phone"),
        "currency": cols.get("currency", "currency"),
        "notes": cols.get("notes", "notes"),
        "description": cols.get("description", "description"),
        "status": cols.get("status", "status"),
    }

    sql = "SELECT %s FROM `%s` WHERE `%s`=%%s LIMIT 1" % (
        ", ".join(["`%s`" % v for v in names.values()]),
        table,
        pk,
    )

    try:
        _ensure_schema(conn, cfg)
        cur = conn.cursor()
        cur.execute(sql, (int(project_id),))
        row = cur.fetchone()
        if not row:
            return None

        detail = {}
        for idx, k in enumerate(names.keys()):
            detail[k] = row[idx]

        roles = project_crm.get_project_role_names(conn, int(project_id))
        role_ids = project_crm.get_project_role_org_ids(conn, int(project_id))
        detail["builder"] = roles.get(project_crm.ROLE_CLIENT, "")
        detail["owner"] = roles.get(project_crm.ROLE_OWNER, "")
        detail["architect"] = roles.get(project_crm.ROLE_ARCHITECT, "")
        detail["contractor"] = roles.get(project_crm.ROLE_CONTRACTOR, "")
        detail["builder_org_id"] = role_ids.get(project_crm.ROLE_CLIENT)
        detail["owner_org_id"] = role_ids.get(project_crm.ROLE_OWNER)
        detail["architect_org_id"] = role_ids.get(project_crm.ROLE_ARCHITECT)
        detail["contractor_org_id"] = role_ids.get(project_crm.ROLE_CONTRACTOR)
        return detail
    finally:
        try:
            conn.close()
        except Exception:
            pass


def get_latest_project_file(project_id):
    """Return dict {filename, mime_type, bytes_blob, sha256, size_bytes} for latest row."""
    cfg = _cfg()
    conn = _connect_mysql(cfg)
    table = cfg.get("project_file_table", "project_file")
    cols = cfg.get("project_file_cols") or {}

    c_pid = cols.get("project_id", "project_id")
    c_fn = cols.get("filename", "filename")
    c_mt = cols.get("mime_type", "mime_type")
    c_blob = cols.get("bytes_blob", "bytes_blob")
    c_sha = cols.get("sha256", "sha256")
    c_size = cols.get("size_bytes", "size_bytes")
    c_created = cols.get("created_at", "created_at")

    sql = """SELECT `id`, `%s`, `%s`, `%s`, `%s`, `%s`
             FROM `%s`
             WHERE `%s`=%%s
             ORDER BY `%s` DESC, `id` DESC
             LIMIT 1""" % (c_fn, c_mt, c_blob, c_sha, c_size, table, c_pid, c_created)
    try:
        _ensure_schema(conn, cfg)
        cur = conn.cursor()
        cur.execute(sql, (int(project_id),))
        r = cur.fetchone()
        if not r:
            return None
        return {
            "file_id": r[0],
            "filename": r[1],
            "mime_type": r[2],
            "bytes_blob": r[3],
            "sha256": r[4],
            "size_bytes": r[5],
        }
    finally:
        try:
            conn.close()
        except Exception:
            pass


def delete_project(project_id):
    """Delete project and related project_file rows (minimal)."""
    cfg = _cfg()
    conn = _connect_mysql(cfg)
    p_table = cfg.get("project_table", "project")
    p_pk = cfg.get("project_pk", "id")
    pf_table = cfg.get("project_file_table", "project_file")
    pf_cols = cfg.get("project_file_cols") or {}
    pf_pid = pf_cols.get("project_id", "project_id")

    try:
        _ensure_schema(conn, cfg)
        cur = conn.cursor()
        cur.execute("DELETE FROM `%s` WHERE `%s`=%%s" % (pf_table, pf_pid), (int(project_id),))
        cur.execute("DELETE FROM `%s` WHERE `%s`=%%s" % (p_table, p_pk), (int(project_id),))
        conn.commit()
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        try:
            conn.close()
        except Exception:
            pass


def update_project(project_id, data):
    """Update project fields (edit) and CRM role mapping."""
    cfg = _cfg()
    conn = _connect_mysql(cfg)
    cols = cfg.get("project_cols") or {}
    table = cfg.get("project_table", "project")
    pk = cfg.get("project_pk", "id")

    field_map = {
        "project_no": data.get("project_no"),
        "name": data.get("name"),
        "customer": data.get("customer"),
        "address": data.get("address"),
        "postal_code": data.get("postal_code"),
        "city": data.get("city"),
        "canton": data.get("canton"),
        "country_code": data.get("country_code") or "CH",
        "building_no": data.get("building_no"),
        "parcel_no": data.get("parcel_no"),
        "contact": data.get("contact"),
        "email": data.get("email"),
        "phone": data.get("phone"),
        "currency": data.get("currency"),
        "notes": data.get("notes"),
        "description": data.get("description"),
        "status": data.get("status"),
    }

    sets = []
    vals = []
    for k, v in field_map.items():
        if v is None:
            continue
        col = cols.get(k, k)
        sets.append("`%s`=%%s" % col)
        vals.append(v)

    upd_col = cols.get("updated_at", "updated_at")
    sets.append("`%s`=CURRENT_TIMESTAMP" % upd_col)

    if not sets:
        return

    sql = "UPDATE `%s` SET %s WHERE `%s`=%%s" % (table, ", ".join(sets), pk)
    vals.append(int(project_id))

    try:
        _ensure_schema(conn, cfg)
        cur = conn.cursor()
        cur.execute(sql, tuple(vals))

        project_crm.apply_project_roles_by_org_ids(
            conn,
            project_id=int(project_id),
            role_org_ids={
                "client": data.get("builder_org_id"),
                "owner": data.get("owner_org_id"),
                "architect": data.get("architect_org_id"),
                "contractor": data.get("contractor_org_id"),
            },
        )

        project_crm.apply_project_roles(
            conn,
            project_id=int(project_id),
            role_data={
                "client": data.get("builder"),
                "owner": data.get("owner"),
                "architect": data.get("architect"),
                "contractor": data.get("contractor"),
            },
        )

        project_crm.get_or_create_address(
            conn,
            usage_type="PROJECT",
            line1=data.get("address"),
            postal_code=data.get("postal_code"),
            locality=data.get("city"),
            canton=data.get("canton"),
            country_code=data.get("country_code") or "CH",
        )

        conn.commit()
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        try:
            conn.close()
        except Exception:
            pass


def open_project_from_db(project_id):
    """Open latest FCStd from DB using a transient temp file buffer.
    Tags opened document with SGK metadata for save/close hooks.
    """
    if not App:
        raise RuntimeError("FreeCAD App module not available.")

    try:
        target_id = int(project_id)
    except Exception:
        target_id = None

    if target_id:
        try:
            docs = list(getattr(App, "listDocuments", lambda: {})().values())
        except Exception:
            docs = []
        for d in docs:
            try:
                pid, _fid = meta.get_project_link(d)
                if pid and int(pid) == int(target_id):
                    if Gui:
                        try:
                            Gui.activateDocument(d.Name)
                        except Exception:
                            pass
                    try:
                        from sgk_library.elektro.ui.elplaner_main import refresh_elplaner_rules
                        refresh_elplaner_rules(d)
                    except Exception:
                        pass
                    try:
                        from sgk_library.elektro.ui import elplaner_start_document
                        mw = Gui.getMainWindow() if Gui else None
                        elplaner_start_document.open_or_focus_start_document(mw, d)
                    except Exception:
                        pass
                    return d
            except Exception:
                pass
            try:
                reg = session_state.get_for_doc(getattr(d, "Name", ""))
                pid = reg.get("project_id") if isinstance(reg, dict) else None
                if pid and int(pid) == int(target_id):
                    if Gui:
                        try:
                            Gui.activateDocument(d.Name)
                        except Exception:
                            pass
                    try:
                        from sgk_library.elektro.ui.elplaner_main import refresh_elplaner_rules
                        refresh_elplaner_rules(d)
                    except Exception:
                        pass
                    try:
                        from sgk_library.elektro.ui import elplaner_start_document
                        mw = Gui.getMainWindow() if Gui else None
                        elplaner_start_document.open_or_focus_start_document(mw, d)
                    except Exception:
                        pass
                    return d
            except Exception:
                pass

    pf = get_latest_project_file(project_id)
    if not pf:
        raise RuntimeError("No project_file row found for this project.")

    blob = pf["bytes_blob"]
    filename = pf.get("filename") or ("project_%s.FCStd" % project_id)
    sha_db = (pf.get("sha256") or "").lower()

    sha = hashlib.sha256(blob).hexdigest().lower()
    if sha_db and sha != sha_db:
        raise RuntimeError("SHA256 mismatch: DB=%s != DATA=%s" % (sha_db, sha))

    tmpdir = tempfile.mkdtemp(prefix="sgk_open_")
    fpath = os.path.join(tmpdir, filename)
    with open(fpath, "wb") as f:
        f.write(blob)

    try:
        doc = App.openDocument(fpath)

        try:
            meta.set_project_link(doc, project_id, pf.get("file_id"))
            try:
                session_state.register_doc(doc.Name, project_id, pf.get("file_id"))
            except Exception:
                pass
        except Exception:
            pass
        try:
            if Gui:
                Gui.activateDocument(doc.Name)
        except Exception:
            pass

        try:
            from sgk_library.elektro.ui.elplaner_main import refresh_elplaner_rules
            refresh_elplaner_rules(doc)
        except Exception:
            pass
        try:
            from sgk_library.elektro.ui import elplaner_start_document
            mw = Gui.getMainWindow() if Gui else None
            elplaner_start_document.open_or_focus_start_document(mw, doc)
        except Exception:
            pass

        try:
            doc.FileName = ""
        except Exception:
            pass

        return doc
    finally:
        try:
            os.remove(fpath)
        except Exception:
            pass
        try:
            os.rmdir(tmpdir)
        except Exception:
            pass


class ProjectManagerDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Projektverwaltung")
        self.setModal(True)
        self.resize(900, 520)

        self.tbl = QtWidgets.QTableWidget(0, 7)
        self.tbl.setHorizontalHeaderLabels([
            "ID", "Projekt-Nr", "Name", "Kunde", "Status", "Erstellt", "Aktualisiert"
        ])
        self.tbl.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.tbl.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.tbl.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.tbl.horizontalHeader().setStretchLastSection(True)
        self.tbl.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeToContents)
        self.tbl.itemSelectionChanged.connect(self._on_sel_change)

        self.btnNew = QtWidgets.QPushButton("Neues Projekt")
        self.btnOpen = QtWidgets.QPushButton("Oeffnen")
        self.btnEdit = QtWidgets.QPushButton("Edit")
        self.btnDelete = QtWidgets.QPushButton("Loeschen")
        self.btnCRM = QtWidgets.QPushButton("CRM")
        self.btnRefresh = QtWidgets.QPushButton("Aktualisieren")
        self.btnClose = QtWidgets.QPushButton("Schliessen")

        self.btnNew.clicked.connect(self._new_project)
        self.btnOpen.clicked.connect(self._open_selected)
        self.btnEdit.clicked.connect(self._edit_selected)
        self.btnDelete.clicked.connect(self._delete_selected)
        self.btnCRM.clicked.connect(self._open_crm_master)
        self.btnRefresh.clicked.connect(self.refresh)
        self.btnClose.clicked.connect(self.reject)

        btn_row = QtWidgets.QHBoxLayout()
        btn_row.addWidget(self.btnNew)
        btn_row.addWidget(self.btnEdit)
        btn_row.addWidget(self.btnOpen)
        btn_row.addWidget(self.btnDelete)
        btn_row.addWidget(self.btnCRM)
        btn_row.addStretch(1)
        btn_row.addWidget(self.btnRefresh)
        btn_row.addWidget(self.btnClose)

        lay = QtWidgets.QVBoxLayout(self)
        lay.addWidget(self.tbl)
        lay.addLayout(btn_row)

        self._set_buttons(False)
        self.refresh()

    def _new_project(self):
        try:
            if Gui and "SGK_Library_NewProject" in Gui.listCommands():
                Gui.runCommand("SGK_Library_NewProject", 0)
            else:
                from sgk_library.ui.project_new_dialog import run_new_project_popup
                run_new_project_popup(self)
        except Exception as e:
            try:
                QtWidgets.QMessageBox.critical(self, "Neues Projekt", str(e))
            except Exception:
                pass
        try:
            self.refresh()
        except Exception:
            pass

    def _set_buttons(self, enabled):
        self.btnOpen.setEnabled(enabled)
        self.btnEdit.setEnabled(enabled)
        self.btnDelete.setEnabled(enabled)

    def _on_sel_change(self):
        self._set_buttons(self.current_project_id() is not None)

    def current_project_id(self):
        items = self.tbl.selectedItems()
        if not items:
            return None
        try:
            return int(items[0].text())
        except Exception:
            return None

    def refresh(self):
        try:
            rows = list_projects()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "DB Fehler", str(e))
            return

        self.tbl.setRowCount(0)
        for r in rows:
            row = self.tbl.rowCount()
            self.tbl.insertRow(row)
            vals = [
                r["id"], r["project_no"], r["name"], r["customer"], r["status"],
                str(r["created_at"] or ""), str(r["updated_at"] or "")
            ]
            for c, v in enumerate(vals):
                it = QtWidgets.QTableWidgetItem("" if v is None else str(v))
                self.tbl.setItem(row, c, it)

        self._set_buttons(False)

    def _open_selected(self):
        pid = self.current_project_id()
        if pid is None:
            return
        try:
            open_project_from_db(pid)
            self.accept()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Oeffnen fehlgeschlagen", str(e))

    def _delete_selected(self):
        pid = self.current_project_id()
        if pid is None:
            return
        if QtWidgets.QMessageBox.question(
            self,
            "Loeschen",
            "Projekt %s wirklich loeschen?" % pid,
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
        ) != QtWidgets.QMessageBox.Yes:
            return
        try:
            delete_project(pid)
            self.refresh()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Loeschen fehlgeschlagen", str(e))

    def _open_crm_master(self):
        try:
            from sgk_library.ui.crm_master_dialog import run_crm_master_dialog

            run_crm_master_dialog(self)
            # refresh in case project-related labels changed indirectly
            self.refresh()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))

    def _edit_selected(self):
        pid = self.current_project_id()
        if pid is None:
            return
        try:
            from sgk_library.ui.project_new_dialog import NewProjectDialog
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Fehler", "NewProject Dialog nicht verfuegbar: %s" % e)
            return

        detail = get_project_detail(pid)
        if not detail:
            QtWidgets.QMessageBox.warning(self, "Nicht gefunden", "Projekt nicht gefunden")
            return

        dlg = NewProjectDialog(self)
        dlg.set_values(detail)

        if dlg.exec_() != QtWidgets.QDialog.Accepted:
            return

        data = dlg.values()
        try:
            update_project(pid, data)
            self.refresh()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Update fehlgeschlagen", str(e))


def run_project_manager(parent=None):
    dlg = ProjectManagerDialog(parent)
    return dlg.exec_()
