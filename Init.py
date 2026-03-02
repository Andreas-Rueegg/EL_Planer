# -*- coding: utf-8 -*-
"""SGK Library add-on core (Init.py).

FreeCAD executes Init.py at application start (GUI and console).
Normally, in GUI mode, FreeCAD also executes InitGui.py for each workbench
found in the Mod folder.

On some setups the automatic InitGui execution can be skipped (e.g. when
package metadata is not recognized early enough, or when GUI modules are not
importable at the first scan). This Init.py therefore performs a safe,
idempotent fallback:

- Tries to import FreeCADGui.
- If FreeCADGui is available, executes InitGui.py once.
- If FreeCADGui is not available yet, schedules retries using Qt (PySide6/2)
  without relying on App.GuiUp being True at import time.

It does NOT start any UI by itself; it only ensures the workbench is registered.
"""

from __future__ import annotations

import importlib.util
import os

import FreeCAD as App

_RAN = False


def _msg(text: str) -> None:
    try:
        App.Console.PrintMessage(text + "\n")
    except Exception:
        pass


def _err(text: str) -> None:
    try:
        App.Console.PrintError(text + "\n")
    except Exception:
        pass


def _exec_initgui_once() -> bool:
    global _RAN
    if _RAN:
        return True

    initgui_path = os.path.join(os.path.dirname(__file__), "InitGui.py")
    if not os.path.isfile(initgui_path):
        _err("SGK Library v0.9: InitGui.py not found at %s" % initgui_path)
        return False

    try:
        spec = importlib.util.spec_from_file_location("SGK_Library_InitGui", initgui_path)
        if not spec or not spec.loader:
            _err("SGK Library v0.9: failed to build import spec for InitGui.py")
            return False
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)  # type: ignore[attr-defined]
        _RAN = True
        _msg("SGK Library v0.9: InitGui.py executed via Init.py fallback")
        return True
    except Exception as e:
        _err("SGK Library v0.9: InitGui.py exec failed: %s" % e)
        return False


def _schedule_retry(delay_ms: int, tries_left: int) -> None:
    # Prefer PySide6, fallback to PySide2
    QtCore = None
    try:
        from PySide6 import QtCore as _QtCore  # type: ignore
        QtCore = _QtCore
    except Exception:
        try:
            from PySide2 import QtCore as _QtCore  # type: ignore
            QtCore = _QtCore
        except Exception:
            QtCore = None

    if QtCore is None:
        # No Qt yet. Nothing safe we can do here.
        _err("SGK Library v0.9: QtCore not available yet; cannot retry InitGui load")
        return

    QtCore.QTimer.singleShot(delay_ms, lambda: _try_load_gui(tries_left - 1, delay_ms))


def _try_load_gui(tries_left: int = 40, delay_ms: int = 250) -> None:
    # If already ran, stop.
    if _RAN:
        return

    try:
        import FreeCADGui  # noqa: F401
        # GUI is importable: register workbench now.
        _exec_initgui_once()
        return
    except Exception:
        pass

    if tries_left <= 0:
        _err("SGK Library v0.9: FreeCADGui never became available; giving up")
        return

    _schedule_retry(delay_ms, tries_left)


# Kick off load attempt (works in GUI; in console it will just eventually give up quietly).
_try_load_gui()
