# -*- coding: utf-8 -*-
"""Open the ELEKTRO Schema MDI view (2D), without touching the 3D view."""

from sgk_library.i18n import tr

def _icon_path(filename: str) -> str:
    try:
        import os
        import sgk_library
        base = os.path.dirname(sgk_library.__file__)
        # base/../Resources/icons
        ic = os.path.normpath(os.path.join(base, "..", "Resources", "icons", filename))
        if os.path.isfile(ic):
            return ic
    except Exception:
        pass
    return ""

class CmdElektroOpenSchemaView:

    def GetResources(self):
        return {
            "Pixmap": _icon_path("sgk_schema.svg"),  # fallback handled by FreeCAD
            "MenuText": tr("Schema Ansicht"),
            "ToolTip": tr("Oeffnet die Schema-Arbeitsflaeche als eigenes MDI-Fenster (2D)"),
        }

    def IsActive(self):
        try:
            import FreeCAD as App
            return App.ActiveDocument is not None
        except Exception:
            return False

    def Activated(self):
        try:
            from sgk_library.elektro.commands.schema_pages import get_active_doc, get_active_schema
            from sgk_library.elektro.ui.schema_mdi_view import open_or_focus_schema_view
            doc = get_active_doc()
            schema = get_active_schema(doc, prefer_selection=True) if doc else None
            open_or_focus_schema_view(schema=schema)
        except Exception as e:
            try:
                import FreeCAD as App
                App.Console.PrintError("SGK ELEKTRO: cannot open schema view: %s\n" % e)
            except Exception:
                pass
