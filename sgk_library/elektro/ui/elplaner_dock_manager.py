# -*- coding: utf-8 -*-
"""ELPlaner dock widgets manager (main menu + schema docks)."""

try:
    from PySide2 import QtCore, QtWidgets
except Exception:
    from PySide6 import QtCore, QtWidgets  # type: ignore


class ELPlanerDockManager:
    def __init__(self, main_window, controller):
        self._mw = main_window
        self._controller = controller
        self._dock_schema = None
        self._schema_grid = None
        self._build()

    def _build(self):
        if not self._mw:
            return
        # Schema grid dock removed.
        return

    def main_menu(self):
        return None

    def show(self):
        for dock in (self._dock_schema,):
            if dock:
                try:
                    dock.show()
                except Exception:
                    pass

    def apply_context(self, schema_open=False):
        if self._dock_schema:
            self._dock_schema.setVisible(bool(schema_open))

    def refresh_overview(self, doc=None):
        return
