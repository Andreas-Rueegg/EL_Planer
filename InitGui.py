# -*- coding: utf-8 -*-
# SGK Library Workbench entry point (v1.0 - startup-safe)

import os
import FreeCAD as App

# Some FreeCAD startup paths execute InitGui.py via exec() with *different*
# globals/locals mappings. In that case, assignments can land in a locals dict,
# while class attribute evaluation resolves names from the module globals.
# Define ICON_PATH early and also assign via globals() before using it.
ICON_PATH = ""

def _msg(s):
    try:
        App.Console.PrintMessage(s + "\n")
    except Exception:
        pass

def _err(s):
    try:
        App.Console.PrintError(s + "\n")
    except Exception:
        pass

globals().get("_msg", lambda s: None)("SGK Library v1.0: InitGui imported")

try:
    import FreeCADGui as Gui
except Exception as e:
    Gui = None
    globals().get("_err", lambda s: None)("SGK Library v1.0: FreeCADGui import failed: %s" % e)

if Gui:
    import sys, inspect
    _m = sys.modules.get(__name__)
    _file = getattr(_m, '__file__', None)
    if not _file:
        try:
            _file = inspect.getsourcefile(lambda: 0)
        except Exception:
            _file = None
    MOD_DIR = os.path.dirname(_file) if _file else os.path.join(App.getUserAppDataDir(), 'Mod', 'SGK_Library')
    _icon = os.path.join(MOD_DIR, "Resources", "icons", "sgk_library.svg")
    # Make sure the name exists in *module globals* for class body evaluation.
    globals()["ICON_PATH"] = _icon
    ICON_PATH = _icon

    class SGKLibraryWorkbench(Gui.Workbench):
        MenuText = "Elektro Schematic"
        ToolTip  = "Elektro Schematic Workbench"
        # Do not crash startup if icon is missing.
        Icon     = ICON_PATH if ICON_PATH and os.path.isfile(ICON_PATH) else ""

        def Initialize(self):
            try:
                from sgk_library.commands import ensure_commands
                ensure_commands()
                try:
                    from sgk_library.elektro.commands import ensure_commands as ensure_elektro_commands
                    ensure_elektro_commands()
                except Exception:
                    pass
                self.appendToolbar(
                    "Elektro Schematic T1",
                    [
                        "SGK_Library_ProjectManager",
                        "SGK_Library_NewProject",
                        "SGK_Library_SaveToDB",
                        "SGK_Library_DB_Browser",
                        "SGK_ELEKTRO_Open",
                        "SGK_ELEKTRO_SetLanguage",
                    ],
                )
                self.appendToolbar(
                    "Elektro Schematic T2",
                    [
                        "SGK_ELEKTRO_Open",
                        "SGK_ELEKTRO_SchemaInit",
                        "SGK_ELEKTRO_SchemaView",
                        "SGK_ELEKTRO_ELPlaner",
                        "SGK_ELEKTRO_PageAdd",
                        "SGK_ELEKTRO_PageDelete",
                        "SGK_ELEKTRO_PageTitle",
                        "SGK_ELEKTRO_LibraryManager",
                        "SGK_ELEKTRO_SetLanguage",
                    ],
                )
                self.appendMenu(
                    "Elektro Schematic",
                    [
                        "SGK_Library_Open",
                        "SGK_Library_ProjectManager",
                        "SGK_Library_NewProject",
                        "SGK_Library_SaveToDB",
                        "SGK_Library_DB_Browser",
                        "SGK_Library_RunMacro",
                        "SGK_ELEKTRO_Open",
                        "SGK_ELEKTRO_SchemaInit",
                        "SGK_ELEKTRO_SchemaView",
                        "SGK_ELEKTRO_ELPlaner",
                        "SGK_ELEKTRO_SetLanguage",
                    ],
                )
            except Exception as e:
                globals().get("_err", lambda s: None)("SGK Library v1.0: Initialize failed: %s" % e)

        def GetClassName(self):
            return "Gui::PythonWorkbench"

        def Activated(self):
            try:
                from sgk_library.elektro.ui.elplaner_main import open_elplaner_view
                open_elplaner_view()
            except Exception:
                pass


    # --- ELEKTRO workbench (subprogram of SGK_Library) ---
    ELEKTRO_ICON_PATH = os.path.join(MOD_DIR, "Resources", "icons", "sgk_elektro.svg")
    globals()["ELEKTRO_ICON_PATH"] = ELEKTRO_ICON_PATH

    class SGKElektroWorkbench(Gui.Workbench):
        MenuText = "ELEKTRO"
        ToolTip  = "ELEKTRO Schema Workbench (multi-page schematics)"
        Icon     = ELEKTRO_ICON_PATH if ELEKTRO_ICON_PATH and os.path.isfile(ELEKTRO_ICON_PATH) else ""

        def Initialize(self):
            try:
                from sgk_library.elektro.commands import ensure_commands as ensure_elektro_commands
                ensure_elektro_commands()
                self.appendToolbar("ELEKTRO", ["SGK_ELEKTRO_Open", "SGK_ELEKTRO_SchemaInit", "SGK_ELEKTRO_SchemaView", "SGK_ELEKTRO_PageAdd", "SGK_ELEKTRO_PageDelete", "SGK_ELEKTRO_PageTitle", "SGK_ELEKTRO_LibraryManager", "SGK_ELEKTRO_SetLanguage"])
                self.appendToolbar("ELPlaner", ["SGK_ELEKTRO_ELPlaner"])
                self.appendMenu("ELEKTRO", ["SGK_ELEKTRO_Open", "SGK_ELEKTRO_LibraryManager", "SGK_ELEKTRO_SetLanguage"])
            except Exception as e:
                globals().get("_err", lambda s: None)("SGK ELEKTRO: Initialize failed: %s" % e)

        def GetClassName(self):
            return "Gui::PythonWorkbench"

    # --- ELPlaner workbench (separate master layout) ---
    ELPLANER_ICON_PATH = os.path.join(MOD_DIR, "Resources", "icons", "sgk_elektro.svg")
    globals()["ELPLANER_ICON_PATH"] = ELPLANER_ICON_PATH

    class SGKELPlanerWorkbench(Gui.Workbench):
        MenuText = "ELPlaner"
        ToolTip = "ELPlaner Masterlayout"
        Icon = ELPLANER_ICON_PATH if ELPLANER_ICON_PATH and os.path.isfile(ELPLANER_ICON_PATH) else ""

        def Initialize(self):
            try:
                from sgk_library.elektro.commands import ensure_commands as ensure_elektro_commands
                ensure_elektro_commands()
                self.appendToolbar("ELPlaner", ["SGK_ELEKTRO_ELPlaner"])
                self.appendMenu("ELPlaner", ["SGK_ELEKTRO_ELPlaner"])
            except Exception as e:
                globals().get("_err", lambda s: None)("ELPlaner: Initialize failed: %s" % e)

        def GetClassName(self):
            return "Gui::PythonWorkbench"

        def Activated(self):
            try:
                from sgk_library.elektro.ui.elplaner_main import open_elplaner_view
                open_elplaner_view()
            except Exception:
                pass

    try:
        Gui.addWorkbench(SGKLibraryWorkbench())
        Gui.addWorkbench(SGKElektroWorkbench())
        Gui.addWorkbench(SGKELPlanerWorkbench())
        globals().get("_msg", lambda s: None)("SGK Library v1.0: Workbench registered as 'SGKLibraryWorkbench'")
    except Exception as e:
        globals().get("_err", lambda s: None)("SGK Library v1.0: Gui.addWorkbench failed: %s" % e)
