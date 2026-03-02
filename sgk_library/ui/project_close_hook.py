# -*- coding: utf-8 -*-
"""Hook: Close/X Save prompt for SGK DB projects.

Shows our own Yes/No/Cancel dialog when closing a modified SGK project document.
On Yes -> save to DB (UPDATE project_file), then allow close without FreeCAD default prompt.
"""

from PySide2 import QtCore, QtWidgets

try:
    import FreeCAD as App
except Exception:
    App = None
try:
    import FreeCADGui as Gui
except Exception:
    Gui = None

from sgk_library import meta
from sgk_library import session_state


def _pick_doc_for_close():
    # Prefer GUI active if SGK else single SGK doc
    docs=[]
    try:
        if App:
            docs=list(getattr(App,'listDocuments',lambda:{})().values())
    except Exception:
        docs=[]
    try:
        if Gui and getattr(Gui,'ActiveDocument',None):
            d=Gui.ActiveDocument.Document
            if d and meta.is_sgk_doc(d):
                return d
    except Exception:
        pass
    try:
        d=App.ActiveDocument if App else None
        if d and meta.is_sgk_doc(d):
            return d
    except Exception:
        pass
    sgk=[d for d in docs if d and meta.is_sgk_doc(d)]
    if len(sgk)==1:
        return sgk[0]
    return None

from sgk_library.ui.project_db_save import _mark_unmodified


def _active_doc():
    # Prefer GUI active document
    try:
        if Gui and getattr(Gui, "ActiveDocument", None):
            gd = Gui.ActiveDocument
            d = getattr(gd, "Document", None)
            if d:
                return d
    except Exception:
        pass
    try:
        return App.ActiveDocument if App else None
    except Exception:
        return None


class _SGKCloseFilter(QtCore.QObject):
    def eventFilter(self, obj, event):
        try:
            if event.type() != QtCore.QEvent.Close:
                return False

            # We only care about MDI subwindows / their widgets
            if not isinstance(obj, (QtWidgets.QMdiSubWindow, QtWidgets.QWidget)):
                return False

            doc = _pick_doc_for_close()
            if not doc:
                return False

            try:
                if not getattr(doc, "Modified", False):
                    return False
            except Exception:
                return False

            if not (meta.is_sgk_doc(doc) or session_state.get_for_doc(getattr(doc,'Name',''))):
                return False

            mw = Gui.getMainWindow() if Gui else None
            res = QtWidgets.QMessageBox.question(
                mw,
                "Projekt speichern",
                "Änderungen in die Datenbank speichern?",
                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No | QtWidgets.QMessageBox.Cancel,
                QtWidgets.QMessageBox.Yes
            )

            if res == QtWidgets.QMessageBox.Cancel:
                event.ignore()
                return True

            if res == QtWidgets.QMessageBox.No:
                try:
                    _mark_unmodified(doc)
                except Exception:
                    pass
                event.accept()
                return False

            # Yes -> DB save
            try:
                from sgk_library.ui.project_db_save import save_doc_to_db
                save_doc_to_db(doc)
                event.accept()
                return False
            except Exception as e:
                try:
                    QtWidgets.QMessageBox.critical(mw, "DB Speichern fehlgeschlagen", str(e))
                except Exception:
                    pass
                event.ignore()
                return True

        except Exception:
            return False

        return False


_installed = False

def install_close_hook():
    """Install the close-event hook (idempotent)."""
    global _installed
    if _installed:
        return True
    if not Gui:
        return False

    mw = Gui.getMainWindow()
    mdi = mw.findChild(QtWidgets.QMdiArea)
    if not mdi:
        return False

    flt = _SGKCloseFilter(mw)
    flt.setObjectName("SGK_CLOSE_FILTER")
    mw._sgk_close_filter = flt  # keep alive

    def _attach(sw):
        try:
            if sw:
                sw.installEventFilter(flt)
                w = sw.widget()
                if w:
                    w.installEventFilter(flt)
        except Exception:
            pass

    for sw in mdi.subWindowList():
        _attach(sw)

    try:
        mdi.viewport().installEventFilter(flt)
    except Exception:
        pass

    mdi.subWindowActivated.connect(_attach)

    _installed = True
    return True
