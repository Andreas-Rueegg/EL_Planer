# -*- coding: utf-8 -*-
"""Open the ELPlaner master layout."""

import os

from sgk_library.i18n import tr as _tr

try:
    from PySide2 import QtWidgets
except Exception:
    from PySide6 import QtWidgets  # type: ignore


def _icon_path(filename):
    try:
        import sgk_library

        base = os.path.normpath(os.path.join(os.path.dirname(sgk_library.__file__), "..", "Resources", "icons"))
        path = os.path.join(base, str(filename or ""))
        return path if os.path.isfile(path) else ""
    except Exception:
        return ""


class CmdElektroOpenELPlaner:
    def GetResources(self):
        return {
            "Pixmap": "",
            "MenuText": _tr("Start"),
            "ToolTip": _tr("Oeffnet ELPlaner (Start)"),
        }

    def Activated(self):
        try:
            from sgk_library.elektro.ui.elplaner_main import open_elplaner_view

            open_elplaner_view()
        except Exception as e:
            QtWidgets.QMessageBox.critical(None, _tr("ELPlaner"), _tr("Kann ELPlaner nicht oeffnen:\n{err}").format(err=str(e)))

    def IsActive(self):
        return True
