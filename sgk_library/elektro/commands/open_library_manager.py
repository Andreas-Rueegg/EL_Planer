# -*- coding: utf-8 -*-
import os
from sgk_library.i18n import tr

def _icon_path():
    try:
        import sgk_library
        mod_dir = os.path.abspath(os.path.join(os.path.dirname(sgk_library.__file__), os.pardir))
        p = os.path.join(mod_dir, "Resources", "icons", "sgk_elektro_library.svg")
        return p if os.path.isfile(p) else ""
    except Exception:
        return ""

class CmdElektroLibraryManager:
    """Open the ELEKTRO library manager (categories + SVG import)."""

    def GetResources(self):
        return {
            "Pixmap": _icon_path(),
            "MenuText": tr("ELEKTRO Icon Library"),
            "ToolTip": tr("ELEKTRO Symbolkategorien verwalten und SVG-Icons importieren")
        }

    def Activated(self):
        try:
            from ..ui.library_manager_dialog import LibraryManagerDialog
            import FreeCADGui as Gui
            dlg = LibraryManagerDialog(Gui.getMainWindow())
            dlg.exec_()
        except Exception as e:
            try:
                import FreeCAD as App
                App.Console.PrintError("SGK ELEKTRO: failed to open library manager: %s\n" % e)
            except Exception:
                pass

    def IsActive(self):
        return True
