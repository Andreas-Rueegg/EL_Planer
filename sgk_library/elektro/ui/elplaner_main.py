# -*- coding: utf-8 -*-
"""ELPlaner master layout bootstrap (dock widgets)."""

from sgk_library.elektro.ui.elplaner_dock_manager import ELPlanerDockManager
from sgk_library.elektro.ui.elplaner_controller import ELPlanerController
from sgk_library.elektro.ui import elplaner_start_document

try:
    from PySide2 import QtCore, QtWidgets
except Exception:
    from PySide6 import QtCore, QtWidgets  # type: ignore


def _main_window():
    try:
        import FreeCADGui as Gui

        return Gui.getMainWindow()
    except Exception:
        return None


_ELPLANER_MANAGER = None
_ELPLANER_CONTROLLER = None


def open_elplaner_view():
    global _ELPLANER_MANAGER
    global _ELPLANER_CONTROLLER
    mw = _main_window()
    if not mw:
        return

    if _ELPLANER_MANAGER is None:
        controller = ELPlanerController()
        _ELPLANER_CONTROLLER = controller
        _ELPLANER_MANAGER = ELPlanerDockManager(mw, controller)

    try:
        _ELPLANER_MANAGER.show()
    except Exception:
        pass
    try:
        elplaner_start_document.open_or_focus_start_document(mw, _ELPLANER_CONTROLLER.doc if _ELPLANER_CONTROLLER else None)
    except Exception:
        pass


def refresh_elplaner_rules(doc=None):
    manager = _ELPLANER_MANAGER
    controller = _ELPLANER_CONTROLLER
    if not manager or not controller:
        return
    try:
        if doc is None:
            from sgk_library.elektro.commands.schema_pages import get_active_doc
            doc = get_active_doc()
        controller.set_doc(doc)
    except Exception:
        pass
    try:
        try:
            from sgk_library.elektro.ui import schema_mdi_view
            schema_open = bool(schema_mdi_view.is_schema_mdi_open())
            manager.apply_context(schema_open=schema_open)
        except Exception:
            pass
        # start toolbar removed with main dock
        try:
            elplaner_start_document.update_start_document(doc)
        except Exception:
            pass
    except Exception:
        pass
