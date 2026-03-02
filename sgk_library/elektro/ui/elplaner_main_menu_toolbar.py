# -*- coding: utf-8 -*-
"""Main menu toolbar (left column) with Start button only."""

from sgk_library.i18n import tr as _tr
try:
    from PySide2 import QtCore, QtWidgets
except Exception:
    from PySide6 import QtCore, QtWidgets  # type: ignore


class ELPlanerMainMenuToolbar(QtWidgets.QWidget):
    def __init__(self, parent=None, controller=None):
        super().__init__(parent)
        self.setObjectName("ELPlaner_MainMenuToolbar")
        self._controller = controller
        self._build()

    def _build(self):
        root = QtWidgets.QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(4)
        self._btn_start = QtWidgets.QToolButton(self)
        self._btn_start.setText(_tr("Start"))
        self._btn_start.setToolButtonStyle(QtCore.Qt.ToolButtonTextOnly)
        self._btn_start.clicked.connect(self._focus_start_document)
        root.addWidget(self._btn_start, 0, QtCore.Qt.AlignLeft | QtCore.Qt.AlignTop)
        root.addStretch(1)

    def _focus_start_document(self):
        try:
            import FreeCADGui as Gui
            from sgk_library.elektro.ui import elplaner_start_document
            mw = Gui.getMainWindow() if Gui else None
            elplaner_start_document.open_or_focus_start_document(mw, getattr(self._controller, "doc", None) if self._controller else None)
        except Exception:
            pass

    def start_toolbar(self):
        return None
