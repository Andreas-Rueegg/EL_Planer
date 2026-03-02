# -*- coding: utf-8 -*-
"""Create next schema and activate it."""

import os

from sgk_library.i18n import tr

from sgk_library.elektro.commands.schema_pages import (
    create_schema_group,
    ensure_schema_document,
    get_schema_root,
    next_schema_name,
    set_active_schema,
    set_page_size,
    DEFAULT_FORMAT,
    DEFAULT_ORIENTATION,
)


def _icon_path():
    try:
        import sgk_library

        mod_dir = os.path.abspath(os.path.join(os.path.dirname(sgk_library.__file__), os.pardir))
        path = os.path.join(mod_dir, "Resources", "icons", "sgk_schema.svg")
        return path if os.path.isfile(path) else ""
    except Exception:
        return ""


def _get_doc():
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


def _ensure_doc_flags(doc):
    if not hasattr(doc, "SGK_has_schema"):
        doc.addProperty("App::PropertyBool", "SGK_has_schema", "SGK", "Projekt enthaelt Schema-Datencontainer")
    if not hasattr(doc, "SGK_schema_root_name"):
        doc.addProperty("App::PropertyString", "SGK_schema_root_name", "SGK", "Name der Schema-Root-Group")
    doc.SGK_has_schema = True
    doc.SGK_schema_root_name = "SGK_Schemas"


def create_next_schema_and_activate(doc=None, create_first_page=True, page_format=None, orientation=None):
    doc = doc or _get_doc()
    if not doc:
        return False, "Kein aktives Dokument offen."

    root = get_schema_root(doc)
    if not root:
        return False, "SGK_Schemas konnte nicht angelegt werden."

    _ensure_doc_flags(doc)

    schema_name = next_schema_name(root)
    schema = create_schema_group(doc, root, schema_name)
    if not schema:
        return False, "Schema konnte nicht erstellt werden."

    set_active_schema(doc, schema)
    ensure_schema_document(doc, schema)
    if page_format or orientation:
        try:
            fmt = page_format or DEFAULT_FORMAT
            ori = orientation or DEFAULT_ORIENTATION
            set_page_size(doc, schema, 1, fmt, ori)
        except Exception:
            pass

    # keep one initial page in schema document (created by ensure_schema_document)

    try:
        doc.recompute()
    except Exception:
        pass

    return True, "Neues Schema angelegt: %s" % schema_name


class CmdElektroSchemaInit:
    def GetResources(self):
        return {
            "Pixmap": _icon_path(),
            "MenuText": tr("Schema erstellen"),
            "ToolTip": tr("Erstellt ein neues Schema und setzt es als aktiv."),
        }

    def IsActive(self):
        return _get_doc() is not None

    def Activated(self):
        ok, msg = create_next_schema_and_activate()
        if ok:
            try:
                from sgk_library.elektro.commands.schema_pages import get_active_doc, get_active_schema
                from sgk_library.elektro.ui.schema_mdi_view import open_or_focus_schema_view
                doc = get_active_doc()
                schema = get_active_schema(doc, prefer_selection=False) if doc else None
                open_or_focus_schema_view(schema=schema)
            except Exception:
                pass
        try:
            from PySide2 import QtWidgets
        except Exception:
            try:
                from PySide6 import QtWidgets  # type: ignore
            except Exception:
                QtWidgets = None

        if QtWidgets:
            QtWidgets.QMessageBox.information(None, "SGK ELEKTRO Schema", msg if ok else ("Fehler: %s" % msg))
        else:
            try:
                import FreeCAD as App

                (App.Console.PrintMessage if ok else App.Console.PrintError)(msg + "\n")
            except Exception:
                pass
