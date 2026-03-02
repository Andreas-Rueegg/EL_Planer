# -*- coding: utf-8 -*-
import os
import runpy
import FreeCAD as App
from sgk_library.i18n import tr

def _mod_dir():
    # sgk_library is inside SGK_Library/sgk_library
    return os.path.dirname(os.path.dirname(__file__))

def _icons():
    md = _mod_dir()
    return {
        "library": os.path.join(md, "Resources", "icons", "sgk_library.svg"),
        "db":      os.path.join(md, "Resources", "icons", "sgk_database.svg"),
        "project_new": os.path.join(md, "Resources", "icons", "project_new.svg"),
        "project_manager": os.path.join(md, "Resources", "icons", "project_manager.svg"),
        "save_db": os.path.join(md, "Resources", "icons", "save_db.svg"),
    }

def _macro_dir():
    # FreeCAD provides a macro dir helper in many versions
    try:
        d = App.getUserMacroDir()
        if d:
            return d
    except Exception:
        pass
    return os.path.join(App.getUserAppDataDir(), "Macro")

def _find_library_macro():
    """Find the newest SGK Library macro in the user's Macro directory.

    Looks for common patterns used in this project, e.g.
    SGK_Library_*.FCMacro or SGK_Library_V*.FCMacro.
    """
    mdir = _macro_dir()
    if not os.path.isdir(mdir):
        return None

    patterns = ("SGK_Library", "SGK Library")
    candidates = []
    for fn in os.listdir(mdir):
        low = fn.lower()
        if not low.endswith(".fcmacro"):
            continue
        if any(p.lower().replace(" ", "_") in low.replace(" ", "_") for p in patterns):
            candidates.append(os.path.join(mdir, fn))

    if not candidates:
        return None

    # Choose newest by mtime
    candidates.sort(key=lambda p: os.path.getmtime(p), reverse=True)
    return candidates[0]

def ensure_commands():
    import FreeCADGui as Gui

    icons = _icons()

    # --- Command: open addon panel (existing) ---
    if "SGK_Library_Open" not in Gui.listCommands():
        class CmdOpen:
            def GetResources(self):
                return {
                    "MenuText": tr("SGK Library"),
                    "ToolTip":  tr("Oeffnet die SGK Library (Addon/Workbench UI)"),
                    "Pixmap":   icons["library"],
                }

            def IsActive(self):
                return True

            def Activated(self):
                try:
                    from sgk_library.core import run
                    run()
                except Exception as e:
                    App.Console.PrintError("SGK Library: cannot open panel: %s\n" % e)

        Gui.addCommand("SGK_Library_Open", CmdOpen())

    

    # --- Command: DB Library Browser (Addon .py, legacy v4.10 port) ---
    if "SGK_Library_DB_Browser" not in Gui.listCommands():
        class CmdDBBrowser:
            def GetResources(self):
                return {
                    "MenuText": tr("DB Library"),
                    "ToolTip":  tr("Oeffnet den DB Library Browser (Addon-Python, basiert auf V4.10 Macro, DB Settings aus db_settings.py)."),
                    "Pixmap":   icons["db"],
                }

            def IsActive(self):
                return True

            def Activated(self):
                try:
                    from sgk_library.ui.library_browser_legacy_v410 import run_library_browser
                    run_library_browser()
                except Exception as e:
                    App.Console.PrintError("SGK Library: LibraryBrowser fehlgeschlagen: %s\n" % e)

        Gui.addCommand("SGK_Library_DB_Browser", CmdDBBrowser())

# --- Command: run the legacy macro (database library) ---
    if "SGK_Library_RunMacro" not in Gui.listCommands():
        class CmdRunMacro:
            def GetResources(self):
                return {
                    "MenuText": tr("DB Library (Macro legacy)"),
                    "ToolTip":  tr("Legacy: Startet ein SGK_Library_*.FCMacro aus dem Macro-Ordner (nicht empfohlen, nur zu Diagnose/Altbestand)."),
                    "Pixmap":   icons["db"],
                }

            def IsActive(self):
                return True

            def Activated(self):
                macro = _find_library_macro()
                if not macro:
                    App.Console.PrintError(
                        "SGK Library: Kein passendes Macro gefunden. Erwartet z.B. 'SGK_Library_*.FCMacro' in: %s\n"
                        % _macro_dir()
                    )
                    return
                try:
                    # Run macro in its own global namespace
                    runpy.run_path(macro, run_name="__main__")
                    App.Console.PrintMessage("SGK Library: Macro gestartet: %s\n" % os.path.basename(macro))
                except Exception as e:
                    App.Console.PrintError("SGK Library: Macro-Start fehlgeschlagen: %s\n" % e)

        Gui.addCommand("SGK_Library_RunMacro", CmdRunMacro())

# --- Command: new project popup (Addon) ---
    if "SGK_Library_NewProject" not in Gui.listCommands():
        class CmdNewProject:
            def GetResources(self):
                return {
                    "MenuText": tr("Neues Projekt..."),
                    "ToolTip":  tr("Neues Projekt anlegen (Popup + DB Insert via lokale Settings)"),
                    "Pixmap":   icons.get("project_new", ""),
                }

            def IsActive(self):
                return True

            def Activated(self):
                try:
                    mw = Gui.getMainWindow()
                except Exception:
                    mw = None
                try:
                    from sgk_library.ui.project_new_dialog import run_new_project_popup
                    res = run_new_project_popup(mw)
                    if res:
                        project_id, data = res
                        file_id = data.get("project_file_id")
                        doc_name = data.get("__doc_name")
                        try:
                            if doc_name:
                                Gui.activateDocument(doc_name)
                        except Exception:
                            pass
                        App.Console.PrintMessage(
                            "SGK Library: Projekt angelegt: %s (ID: %s)\n" % (data.get("name"), str(project_id) + " / file_id: " + str(file_id))
                        )
                except Exception as e:
                    App.Console.PrintError("SGK Library: NewProject fehlgeschlagen: %s\n" % e)

        Gui.addCommand("SGK_Library_NewProject", CmdNewProject())

# --- Command: project manager (list/open/edit/delete) ---
    if "SGK_Library_ProjectManager" not in Gui.listCommands():
        class CmdProjectManager:
            def GetResources(self):
                return {
                    "MenuText": tr("Projekt oeffnen..."),
                    "ToolTip":  tr("Projektverwaltung: Liste, Oeffnen, Loeschen, Edit"),
                    "Pixmap":   icons.get("project_manager", ""),
                }

            def IsActive(self):
                return True

            def Activated(self):
                try:
                    mw = Gui.getMainWindow()
                except Exception:
                    mw = None
                try:
                    from sgk_library.ui.project_manager_dialog import run_project_manager
                    run_project_manager(mw)
                except Exception as e:
                    App.Console.PrintError("SGK Library: ProjectManager fehlgeschlagen: %s\n" % e)

        Gui.addCommand("SGK_Library_ProjectManager", CmdProjectManager())

# --- Command: save active project to DB (UPDATE project_file) ---
    if "SGK_Library_SaveToDB" not in Gui.listCommands():
        class CmdSaveToDB:
            def GetResources(self):
                return {
                    "MenuText": tr("In DB speichern"),
                    "ToolTip":  tr("Speichert das aktive Projekt direkt in die DB (UPDATE project_file)"),
                    "Pixmap":   icons.get("save_db", ""),
                }

            def IsActive(self):
                return True

            def Activated(self):
                try:
                    mw = Gui.getMainWindow()
                except Exception:
                    mw = None

                try:
                    from PySide2 import QtWidgets
                    res = QtWidgets.QMessageBox.question(
                        mw,
                        "In DB speichern",
                        "Änderungen in die Datenbank speichern?",
                        QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
                        QtWidgets.QMessageBox.Yes
                    )
                    if res != QtWidgets.QMessageBox.Yes:
                        return
                except Exception:
                    pass

                try:
                    from sgk_library.ui.project_db_save import save_active_doc_to_db
                    pid, fid, sha, size = save_active_doc_to_db(mw)
                    App.Console.PrintMessage(
                        "SGK Library: DB gespeichert (project_id=%s, file_id=%s, %s bytes)\n" % (pid, fid, size)
                    )
                    try:
                        from PySide2 import QtWidgets
                        QtWidgets.QMessageBox.information(
                            mw, "DB gespeichert",
                            "Gespeichert in DB.\nproject_id=%s\nfile_id=%s\nbytes=%s" % (pid, fid, size)
                        )
                    except Exception:
                        pass
                except Exception as e:
                    App.Console.PrintError("SGK Library: SaveToDB fehlgeschlagen: %s\n" % e)
                    try:
                        from PySide2 import QtWidgets
                        QtWidgets.QMessageBox.critical(mw, "DB Speichern fehlgeschlagen", str(e))
                    except Exception:
                        pass
        Gui.addCommand("SGK_Library_SaveToDB", CmdSaveToDB())




    # --- Optional: register ELEKTRO commands so SGK_ELEKTRO_Open exists even when used from SGK Library toolbar ---
    try:
        from sgk_library.elektro.commands import ensure_commands as ensure_elektro_commands
        ensure_elektro_commands()
    except Exception as e:
        try:
            App.Console.PrintError("SGK ELEKTRO: command registration failed: %s\n" % e)
        except Exception:
            pass
