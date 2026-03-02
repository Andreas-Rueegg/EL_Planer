# -*- coding: utf-8 -*-
"""
SGK ELEKTRO - command registration

This module is intentionally lightweight: it only registers GUI commands.
All heavy imports (Qt widgets, etc.) happen inside Activated() methods.
"""

def _get_Gui():
    try:
        import FreeCADGui as Gui
        return Gui
    except Exception:
        return None

def ensure_commands():
    Gui = _get_Gui()
    if not Gui:
        return

    # idempotent
    if getattr(ensure_commands, "_done", False):
        return

    from .commands.open_workbench import CmdElektroOpen

    try:
        Gui.addCommand("SGK_ELEKTRO_Open", CmdElektroOpen())
    except Exception:
        # If already registered, FreeCAD may throw; ignore.
        pass

    ensure_commands._done = True
