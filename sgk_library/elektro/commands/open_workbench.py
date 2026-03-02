# -*- coding: utf-8 -*-
import os
from sgk_library.i18n import tr

def _icon_path():
    try:
        import sgk_library
        mod_dir = os.path.abspath(os.path.join(os.path.dirname(sgk_library.__file__), os.pardir))
        p = os.path.join(mod_dir, "Resources", "icons", "sgk_elektro.svg")
        return p if os.path.isfile(p) else ""
    except Exception:
        return ""

class CmdElektroOpen:
    """Open the ELEKTRO schema panel."""
    def GetResources(self):
        return {
            "Pixmap": _icon_path(),
            "MenuText": tr("ELEKTRO Schema"),
            "ToolTip": tr("Oeffnet den ELEKTRO Mehrseiten-Schemaeditor")
        }

    def Activated(self):
        try:
            from ..ui.panel import show_elektro_panel
            show_elektro_panel()
        except Exception as e:
            try:
                import FreeCAD as App
                App.Console.PrintError("SGK ELEKTRO: failed to open panel: %s\n" % e)
            except Exception:
                pass

    def IsActive(self):
        return True
