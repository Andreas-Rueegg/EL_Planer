# -*- coding: utf-8 -*-
"""Schema toolbar mock grid for layout planning."""

import os
from sgk_library.i18n import tr as _tr

try:
    from PySide2 import QtCore, QtGui, QtWidgets
except Exception:
    from PySide6 import QtCore, QtGui, QtWidgets  # type: ignore


class ELPlanerSchemaGrid(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ELPlaner_SchemaGrid")
        self._show_cell_tooltips = True
        self._build()

    def _icon_path(self, filename):
        try:
            import sgk_library
            base = os.path.normpath(os.path.join(os.path.dirname(sgk_library.__file__), "..", "Resources", "icons"))
            path = os.path.join(base, filename)
            return path if os.path.isfile(path) else ""
        except Exception:
            return ""

    def _icon(self, filename):
        path = self._icon_path(filename)
        if path:
            return QtGui.QIcon(path)
        return QtGui.QIcon()

    def _build(self):
        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)

        grid = QtWidgets.QTableWidget(6, 20, self)
        grid.setShowGrid(True)
        grid.horizontalHeader().setVisible(False)
        grid.verticalHeader().setVisible(False)
        grid.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        grid.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
        grid.setFocusPolicy(QtCore.Qt.NoFocus)

        for r in range(6):
            grid.setRowHeight(r, 22)
        for c in range(20):
            grid.setColumnWidth(c, 70)

        # Row 1: r1c1..r1c20
        for c in range(20):
            self._set_cell(grid, 0, c, f"r1c{c+1}")

        # Row 2: r2c2..r2c20 (leave c1 empty)
        for c in range(1, 20):
            self._set_cell(grid, 1, c, f"r2c{c+1}")

        # Row 3: r3c1..r3c20
        for c in range(20):
            self._set_cell(grid, 2, c, f"r3c{c+1}")

        # Row 4: r4c1..r4c20
        for c in range(20):
            self._set_cell(grid, 3, c, f"r4c{c+1}")

        # Row 5: r5c1..r5c20
        for c in range(20):
            self._set_cell(grid, 4, c, f"r5c{c+1}")

        # Row 6: r6c1..r6c20
        for c in range(20):
            self._set_cell(grid, 5, c, f"r6c{c+1}")

        # Top menu buttons in row 1
        self._set_button(grid, 0, 0, _tr("Datei"), menu=self._file_menu())
        self._set_button(grid, 0, 1, _tr("Einfuegen"), menu=self._insert_menu())
        self._set_button(grid, 0, 2, _tr("Einstellungen"), menu=self._settings_menu())
        self._set_button(grid, 0, 3, _tr("Library"))
        self._set_button(grid, 0, 4, _tr("Zeichnen"), on_click=self._toggle_draw_tools)
        self._set_button(grid, 0, 14, _tr("Hilfe"))
        self._set_button(grid, 0, 17, _tr("Symbol speichern"))
        self._set_button(grid, 0, 18, "", icon=self.style().standardIcon(QtWidgets.QStyle.SP_ArrowBack))
        self._set_button(grid, 0, 19, "", icon=self.style().standardIcon(QtWidgets.QStyle.SP_ArrowForward))

        # Row 2: schema label spanning c1..c2
        grid.setSpan(1, 0, 1, 2)
        self._set_cell(grid, 1, 0, _tr("Schema"))

        # Row 3/4/5: page ops in first column
        self._set_button(grid, 2, 0, "", icon=self._icon("sgk_page_add.svg"), on_click=self._page_insert)
        self._set_button(grid, 3, 0, "", icon=self._icon("sgk_page_del.svg"), on_click=self._page_delete)
        self._set_button(grid, 4, 0, "", icon=self._icon("sgk_page_copy.svg"), on_click=self._page_copy)

        # Row 3: new schema placeholder in c2
        self._set_button(grid, 2, 1, "", icon=self._icon("sgk_page_add.svg"))
        try:
            w = grid.cellWidget(2, 1)
            if w:
                w.setToolTip(_tr("neues Schema"))
        except Exception:
            pass

        # Row 6: schema save icon
        self._set_button(grid, 5, 0, "", icon=self._icon("save_db.svg"))
        try:
            w = grid.cellWidget(5, 0)
            if w:
                w.setToolTip(_tr("Schema Speichern"))
        except Exception:
            pass

        lay.addWidget(grid)
        self._grid = grid

    def _set_cell(self, grid, row, col, text):
        item = QtWidgets.QTableWidgetItem(str(text))
        item.setTextAlignment(QtCore.Qt.AlignCenter)
        if self._show_cell_tooltips:
            item.setToolTip(str(text))
        grid.setItem(int(row), int(col), item)

    def _set_button(self, grid, row, col, text, menu=None, icon=None, on_click=None):
        btn = QtWidgets.QToolButton(grid)
        btn.setToolButtonStyle(QtCore.Qt.ToolButtonTextOnly if not icon else QtCore.Qt.ToolButtonIconOnly)
        if icon:
            btn.setIcon(icon)
            btn.setIconSize(QtCore.QSize(16, 16))
        if text:
            btn.setText(str(text))
        if menu is not None:
            btn.setMenu(menu)
            btn.setPopupMode(QtWidgets.QToolButton.InstantPopup)
        if callable(on_click):
            btn.clicked.connect(on_click)
        cell_name = f"r{int(row)+1}c{int(col)+1}"
        if self._show_cell_tooltips:
            btn.setToolTip(cell_name)
        grid.setCellWidget(int(row), int(col), btn)

    def _file_menu(self):
        from sgk_library.elektro.ui import schema_mdi_view as smv
        menu = QtWidgets.QMenu(self)
        act_template = menu.addAction(_tr("Template"))
        menu.addAction(_tr("In DB speichern"))
        menu.addAction(_tr("PDF erstellen"))
        menu.addAction(_tr("Drucken"))
        menu.addSeparator()
        menu.addAction(_tr("Schliessen"))
        act_template.triggered.connect(smv.designer_open_template_selector)
        return menu

    def _insert_menu(self):
        from sgk_library.elektro.ui import schema_mdi_view as smv
        menu = QtWidgets.QMenu(self)
        act_bg = menu.addAction(_tr("Hintergrundbild einfuegen"))
        act_bg_clear = menu.addAction(_tr("Hintergrundbild entfernen"))
        act_image = menu.addAction(_tr("Bild"))
        act_import = menu.addAction(_tr("Import DXF/SVG"))
        act_table = menu.addAction(_tr("Tabelle"))
        act_template = menu.addAction(_tr("Template"))

        act_bg.triggered.connect(smv.designer_insert_background_image)
        act_bg_clear.triggered.connect(smv.designer_clear_background_image)
        act_image.triggered.connect(smv.designer_insert_image_tool)
        act_import.triggered.connect(smv.designer_import_reference_2d)
        act_table.triggered.connect(smv.designer_insert_table_tool)
        act_template.triggered.connect(smv.designer_open_template_selector)

        actions = (act_bg, act_bg_clear, act_image, act_import, act_table, act_template)

        def _sync():
            enabled = smv.has_active_schema_context()
            for act in actions:
                act.setEnabled(enabled)

        menu.aboutToShow.connect(_sync)
        return menu

    def _settings_menu(self):
        from sgk_library.elektro.ui import schema_mdi_view as smv
        menu = QtWidgets.QMenu(self)
        m_workspace = menu.addMenu(_tr("Arbeitsbereich"))
        act_grid = m_workspace.addAction(_tr("Grid Einstellungen..."))
        act_ws = m_workspace.addAction(_tr("Massstab/Format..."))
        act_vars = menu.addAction(_tr("Variablen"))
        act_schema = menu.addAction(_tr("Schema"))
        act_company = menu.addAction(_tr("Unternehmen"))

        act_grid.triggered.connect(smv.designer_open_grid_settings)
        act_ws.triggered.connect(smv.designer_open_workspace_settings)
        act_schema.triggered.connect(smv.schema_open_settings_dialog)
        act_company.triggered.connect(smv.schema_open_company_settings_dialog)
        act_vars.setEnabled(False)

        actions = (act_grid, act_ws, act_schema, act_company)

        def _sync():
            enabled = smv.has_active_schema_context()
            for act in actions:
                act.setEnabled(enabled)

        menu.aboutToShow.connect(_sync)
        return menu

    def _toggle_draw_tools(self):
        from sgk_library.elektro.ui import schema_mdi_view as smv
        smv.designer_toggle_draw_toolbar()

    def _page_insert(self):
        from sgk_library.elektro.ui import schema_mdi_view as smv
        smv.schema_insert_page_after()

    def _page_delete(self):
        from sgk_library.elektro.ui import schema_mdi_view as smv
        smv.schema_delete_page()

    def _page_copy(self):
        from sgk_library.elektro.ui import schema_mdi_view as smv
        smv.schema_copy_page()

    def set_cell_tooltips_enabled(self, enabled):
        self._show_cell_tooltips = bool(enabled)
        try:
            grid = getattr(self, "_grid", None)
            if not grid:
                return
            for r in range(grid.rowCount()):
                for c in range(grid.columnCount()):
                    item = grid.item(r, c)
                    if item is None:
                        continue
                    item.setToolTip(item.text() if self._show_cell_tooltips else "")
        except Exception:
            pass
