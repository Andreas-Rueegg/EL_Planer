# -*- coding: utf-8 -*-
"""Page tools (add/delete/title) for SGK ELEKTRO schematics."""

import os

from sgk_library.i18n import tr


def _icon_path(filename):
    try:
        import sgk_library

        base = os.path.normpath(os.path.join(os.path.dirname(sgk_library.__file__), ".."))
        path = os.path.join(base, "Resources", "icons", filename)
        return path if os.path.isfile(path) else ""
    except Exception:
        return ""


def _active_doc():
    try:
        import FreeCADGui as Gui

        if Gui.ActiveDocument:
            return Gui.ActiveDocument.Document
    except Exception:
        pass
    try:
        import FreeCAD as App

        return App.ActiveDocument
    except Exception:
        return None


def _active_schema(doc):
    try:
        from sgk_library.elektro.commands.schema_pages import get_active_schema

        return get_active_schema(doc, prefer_selection=True)
    except Exception:
        return None


def _refresh_panel_pages(page_no=None):
    try:
        import FreeCADGui as Gui
        try:
            from PySide2 import QtWidgets
        except Exception:
            from PySide6 import QtWidgets  # type: ignore

        mw = Gui.getMainWindow()
        panel = mw.findChild(QtWidgets.QWidget, "ELEKTRO_PanelRoot") if mw else None
        if panel and hasattr(panel, "refresh_pages_from_schema"):
            panel.refresh_pages_from_schema(select_page_no=page_no)
    except Exception:
        pass


def _open_schema_view(schema=None):
    try:
        from sgk_library.elektro.ui.schema_mdi_view import open_or_focus_schema_view

        open_or_focus_schema_view(schema=schema)
    except Exception:
        pass


class CmdElektroPageAdd:
    def GetResources(self):
        return {
            "Pixmap": _icon_path("sgk_page_add.svg"),
            "MenuText": tr("Seite +"),
            "ToolTip": tr("Neue Seite im aktiven/markierten Schema erstellen."),
        }

    def IsActive(self):
        return _active_doc() is not None

    def Activated(self):
        doc = _active_doc()
        schema = _active_schema(doc)
        if not (doc and schema):
            return
        try:
            from sgk_library.elektro.commands.schema_pages import append_page

            page = append_page(doc, schema)
            doc.recompute()
            _refresh_panel_pages(page_no=(page or {}).get("no"))
        except Exception:
            pass
        _open_schema_view(schema=schema)


class CmdElektroPageDelete:
    def GetResources(self):
        return {
            "Pixmap": _icon_path("sgk_page_del.svg"),
            "MenuText": tr("Seite -"),
            "ToolTip": tr("Aktive Seite im aktiven/markierten Schema loeschen."),
        }

    def IsActive(self):
        return _active_doc() is not None

    def Activated(self):
        doc = _active_doc()
        schema = _active_schema(doc)
        if not (doc and schema):
            return
        try:
            from sgk_library.elektro.commands.schema_pages import delete_page

            page = delete_page(doc, schema)
            doc.recompute()
            _refresh_panel_pages(page_no=(page or {}).get("no"))
        except Exception:
            pass
        _open_schema_view(schema=schema)


class CmdElektroPageTitle:
    def GetResources(self):
        return {
            "Pixmap": _icon_path("sgk_page_rename.svg"),
            "MenuText": tr("Titel"),
            "ToolTip": tr("Titel der aktiven Seite setzen."),
        }

    def IsActive(self):
        return _active_doc() is not None

    def Activated(self):
        doc = _active_doc()
        schema = _active_schema(doc)
        if not (doc and schema):
            return

        try:
            from sgk_library.elektro.commands.schema_pages import get_active_page, set_page_title
            try:
                from PySide2 import QtWidgets
            except Exception:
                from PySide6 import QtWidgets  # type: ignore

            current = get_active_page(doc, schema) or {}
            text, ok = QtWidgets.QInputDialog.getText(
                None,
                "Seitentitel",
                "Titel:",
                text=current.get("title", ""),
            )
            if not ok:
                return
            page = set_page_title(doc, schema, current.get("no", 1), text)
            doc.recompute()
            _refresh_panel_pages(page_no=(page or {}).get("no"))
        except Exception:
            pass
        _open_schema_view(schema=schema)
