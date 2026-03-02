# -*- coding: utf-8 -*-
"""SGK ELEKTRO commands.

Tiny registration helper so SGK_Library can register ELEKTRO commands even when
the ELEKTRO workbench hasn't been activated yet.
"""

def ensure_commands():
    """Register all ELEKTRO GUI commands with FreeCADGui (idempotent)."""
    try:
        import FreeCADGui as Gui
    except Exception:
        return False

    wanted = {
        "SGK_ELEKTRO_Open": ("sgk_library.elektro.commands.open_workbench", "CmdElektroOpen"),
        "SGK_ELEKTRO_LibraryManager": ("sgk_library.elektro.commands.open_library_manager", "CmdElektroLibraryManager"),
        "SGK_ELEKTRO_SchemaInit": ("sgk_library.elektro.commands.schema_init", "CmdElektroSchemaInit"),
        "SGK_ELEKTRO_SchemaView": ("sgk_library.elektro.commands.open_schema_view", "CmdElektroOpenSchemaView"),
        "SGK_ELEKTRO_ELPlaner": ("sgk_library.elektro.commands.open_elplaner", "CmdElektroOpenELPlaner"),
        "SGK_ELEKTRO_PageAdd": ("sgk_library.elektro.commands.page_tools", "CmdElektroPageAdd"),
        "SGK_ELEKTRO_PageDelete": ("sgk_library.elektro.commands.page_tools", "CmdElektroPageDelete"),
        "SGK_ELEKTRO_PageTitle": ("sgk_library.elektro.commands.page_tools", "CmdElektroPageTitle"),
        "SGK_ELEKTRO_SetLanguage": ("sgk_library.elektro.commands.set_language", "CmdElektroSetLanguage"),
    }

    ok = True
    for cmd_name, (mod_name, cls_name) in wanted.items():
        try:
            if cmd_name in Gui.listCommands():
                continue
        except Exception:
            pass

        try:
            mod = __import__(mod_name, fromlist=[cls_name])
            cls = getattr(mod, cls_name)
            Gui.addCommand(cmd_name, cls())
        except Exception as e:
            ok = False
            try:
                import FreeCAD as App
                App.Console.PrintError("SGK ELEKTRO: command registration failed (%s): %s\n" % (cmd_name, e))
            except Exception:
                pass

    return ok
