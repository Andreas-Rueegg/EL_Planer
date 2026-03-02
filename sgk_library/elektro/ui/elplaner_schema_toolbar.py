# -*- coding: utf-8 -*-
"""ELPlaner Schema toolbar (two rows, segmented)."""

import os

from sgk_library.i18n import tr as _tr

try:
    from PySide2 import QtCore, QtGui, QtWidgets
except Exception:
    from PySide6 import QtCore, QtGui, QtWidgets  # type: ignore

try:
    import FreeCADGui as Gui
except Exception:
    Gui = None


def _icon_path(filename):
    try:
        import sgk_library

        base = os.path.normpath(os.path.join(os.path.dirname(sgk_library.__file__), "..", "Resources", "icons"))
        path = os.path.join(base, str(filename or ""))
        return path if os.path.isfile(path) else ""
    except Exception:
        return ""


def _icon(filename):
    path = _icon_path(filename)
    if path:
        return QtGui.QIcon(path)
    return QtGui.QIcon()


class ELPlanerSchemaToolbar(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ELPlaner_SchemaToolbar")
        self._build()

    def _build(self):
        root = QtWidgets.QHBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(14)

        segments = [
            {
                "title": _tr("Schema"),
                "top": [
                    ("SGK_ELEKTRO_SchemaView", _tr("Schema Ansicht"), ""),
                    ("SGK_ELEKTRO_SchemaInit", _tr("Schema erstellen"), ""),
                ],
                "bottom": [
                    ("SGK_ELEKTRO_PageAdd", _tr("Seite +"), ""),
                    ("SGK_ELEKTRO_PageDelete", _tr("Seite -"), ""),
                    ("SGK_ELEKTRO_PageTitle", _tr("Titel"), ""),
                ],
            },
            {
                "title": _tr("Bibliothek"),
                "top": [
                    ("SGK_ELEKTRO_LibraryManager", _tr("Symbolbibliothek"), ""),
                ],
                "bottom": [
                    ("SGK_Library_DB_Browser", _tr("DB Browser"), ""),
                ],
            },
        ]

        for idx, seg in enumerate(segments):
            seg_widget = self._build_segment(seg.get("title"), seg.get("top"), seg.get("bottom"))
            root.addWidget(seg_widget)
            if idx < len(segments) - 1:
                sep = QtWidgets.QFrame(self)
                sep.setFrameShape(QtWidgets.QFrame.VLine)
                sep.setFrameShadow(QtWidgets.QFrame.Sunken)
                root.addWidget(sep)
        root.addStretch(1)

    def _build_segment(self, title, top_actions, bottom_actions):
        w = QtWidgets.QWidget(self)
        lay = QtWidgets.QVBoxLayout(w)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(4)

        row_top = QtWidgets.QHBoxLayout()
        row_top.setContentsMargins(0, 0, 0, 0)
        row_top.setSpacing(8)

        row_bottom = QtWidgets.QHBoxLayout()
        row_bottom.setContentsMargins(0, 0, 0, 0)
        row_bottom.setSpacing(6)

        for cmd, text, icon_name in top_actions or []:
            act = self._action_from_command(cmd, text, icon_name)
            btn = QtWidgets.QToolButton(self)
            btn.setToolButtonStyle(QtCore.Qt.ToolButtonTextUnderIcon)
            btn.setIconSize(QtCore.QSize(36, 36))
            btn.setDefaultAction(act)
            row_top.addWidget(btn)

        for cmd, text, icon_name in bottom_actions or []:
            act = self._action_from_command(cmd, text, icon_name)
            btn = QtWidgets.QToolButton(self)
            btn.setToolButtonStyle(QtCore.Qt.ToolButtonIconOnly)
            btn.setIconSize(QtCore.QSize(20, 20))
            btn.setDefaultAction(act)
            row_bottom.addWidget(btn)

        lbl = QtWidgets.QLabel(title or "", w)
        lbl.setAlignment(QtCore.Qt.AlignCenter)

        lay.addLayout(row_top)
        lay.addLayout(row_bottom)
        lay.addWidget(lbl)
        return w

    def _action_from_command(self, cmd_name, fallback_text, fallback_icon):
        text = fallback_text
        icon = _icon(fallback_icon)
        if Gui:
            try:
                if cmd_name in Gui.listCommands():
                    cmd = Gui.getCommand(cmd_name)
                    res = cmd.GetResources() if cmd else {}
                    text = res.get("MenuText") or text
                    pix = res.get("Pixmap") or ""
                    if pix:
                        icon = QtGui.QIcon(pix)
            except Exception:
                pass
        act = QtWidgets.QAction(icon, text, self)
        act.triggered.connect(lambda _=False, c=cmd_name, t=text: self._run_command(c, t))
        return act

    def _run_command(self, cmd_name, title):
        if not Gui:
            QtWidgets.QMessageBox.warning(self, title, _tr("FreeCAD GUI nicht verfuegbar."))
            return
        try:
            if cmd_name not in Gui.listCommands():
                from sgk_library import commands as sgk_commands
                sgk_commands.ensure_commands()
                try:
                    from sgk_library.elektro.commands import ensure_commands as ensure_elektro_commands
                    ensure_elektro_commands()
                except Exception:
                    pass
        except Exception:
            pass
        try:
            Gui.runCommand(cmd_name, 0)
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, title, _tr("Befehl fehlgeschlagen:\n{err}").format(err=str(e)))
