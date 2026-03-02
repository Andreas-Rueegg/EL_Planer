# -*- coding: utf-8 -*-
"""Change SGK UI language."""

import os

from sgk_library.i18n import available_languages, current_language, language_label, set_language, tr

try:
    from PySide2 import QtWidgets
except Exception:
    from PySide6 import QtWidgets  # type: ignore


def _icon_path():
    try:
        import sgk_library

        mod_dir = os.path.abspath(os.path.join(os.path.dirname(sgk_library.__file__), os.pardir))
        p = os.path.join(mod_dir, "Resources", "icons", "sgk_library.svg")
        return p if os.path.isfile(p) else ""
    except Exception:
        return ""


class CmdElektroSetLanguage:
    def GetResources(self):
        return {
            "Pixmap": _icon_path(),
            "MenuText": tr("Sprache"),
            "ToolTip": tr("Programm-Sprache"),
        }

    def Activated(self):
        langs = available_languages()
        if not langs:
            return
        items = ["%s (%s)" % (row["name"], row["code"]) for row in langs]
        codes = [row["code"] for row in langs]
        current = current_language()
        try:
            idx = codes.index(current)
        except Exception:
            idx = 0
        picked, ok = QtWidgets.QInputDialog.getItem(
            None,
            tr("Sprache"),
            tr("Sprache waehlen"),
            items,
            idx,
            False,
        )
        if not ok:
            return
        chosen_code = current
        for i, text in enumerate(items):
            if text == picked:
                chosen_code = codes[i]
                break
        set_language(chosen_code)
        QtWidgets.QMessageBox.information(
            None,
            tr("Sprache gesetzt"),
            tr("Sprache wurde auf {name} gesetzt. Bereits geoeffnete Fenster bitte neu oeffnen.").format(
                name=language_label(chosen_code)
            ),
        )

    def IsActive(self):
        return True

