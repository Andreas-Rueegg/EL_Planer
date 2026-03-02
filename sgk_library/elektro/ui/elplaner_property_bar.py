# -*- coding: utf-8 -*-
"""ELPlaner property bar (text row + icon row)."""

from sgk_library.i18n import tr as _tr
from sgk_library.elektro.ui.elplaner_main_menu_toolbar import ELPlanerMainMenuToolbar
from sgk_library.elektro.ui.elplaner_schema_grid import ELPlanerSchemaGrid
from sgk_library.elektro.ui.elplaner_schema_toolbar import ELPlanerSchemaToolbar

try:
    from PySide2 import QtCore, QtWidgets
except Exception:
    from PySide6 import QtCore, QtWidgets  # type: ignore


class ELPlanerPropertyBar(QtWidgets.QToolBar):
    def __init__(self, parent=None, controller=None):
        super().__init__(parent)
        self.setObjectName("ELPlaner_PropertyBar")
        self.setMovable(False)
        self.setFloatable(False)
        self.setToolButtonStyle(QtCore.Qt.ToolButtonTextOnly)
        self._controller = controller
        self._active_panel = "start"
        self._user_overrode = False
        self._schema_visible = False
        self._build()

    def _build(self):
        self.clear()
        wrap = QtWidgets.QWidget(self)
        wrap_layout = QtWidgets.QVBoxLayout(wrap)
        wrap_layout.setContentsMargins(0, 0, 0, 0)
        wrap_layout.setSpacing(2)

        main = QtWidgets.QHBoxLayout()
        main.setContentsMargins(0, 0, 0, 0)
        main.setSpacing(8)

        self._main_menu = ELPlanerMainMenuToolbar(wrap, controller=self._controller)
        self._main_menu.set_active_panel(self._active_panel)

        self._schema_grid = ELPlanerSchemaGrid(wrap)
        self._schema_grid.setVisible(bool(self._schema_visible))

        main.addWidget(self._main_menu, 0)
        main.addWidget(self._schema_grid, 1)

        wrap_layout.addLayout(main)

        self.addWidget(wrap)
        if self._controller:
            try:
                self._controller.apply_property_bar(self)
            except Exception:
                pass

    def refresh_rules(self):
        try:
            if self._controller and getattr(self, "_main_menu", None):
                self._controller.apply_start_toolbar(self._main_menu.start_toolbar())
        except Exception:
            pass

    def apply_context(self, schema_open=False):
        if self._user_overrode:
            return
        self._active_panel = "schema" if bool(schema_open) else "start"
        self._schema_visible = bool(schema_open)
        self._build()
        self.refresh_rules()

    def _on_toggle_panel(self, panel):
        self._user_overrode = True
        self._active_panel = panel
        self._build()
        self.refresh_rules()
