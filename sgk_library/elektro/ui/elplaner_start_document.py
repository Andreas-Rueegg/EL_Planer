# -*- coding: utf-8 -*-
"""ELPlaner Start document (standalone/top-level) showing projects/schemas overview."""

import json

try:
    from PySide2 import QtCore, QtGui, QtWidgets
except Exception:
    from PySide6 import QtCore, QtGui, QtWidgets  # type: ignore

from sgk_library.i18n import tr as _tr
from sgk_library.elektro.ui.elplaner_project_overview import ELPlanerProjectOverview
from sgk_library.elektro.ui import elplaner_start_rules
from sgk_library.ui import project_manager_dialog

import os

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


_START_SUBWINDOW = None
_START_WIDGET = None
_START_STANDALONE_WINDOW = True
_MID_DEV_PREF_PATH = "User parameter:BaseApp/Preferences/SGKLibrary/Elektro"
_MID_DEV_PREF_KEY = "mid_developer_editor_settings_json"


def _mdi_area(main_window):
    if not main_window:
        return None
    return main_window.findChild(QtWidgets.QMdiArea)


def _mid_dev_param():
    try:
        import FreeCAD as App
    except Exception:
        return None
    try:
        return App.ParamGet(_MID_DEV_PREF_PATH)
    except Exception:
        return None


def _load_mid_dev_editor_settings():
    param = _mid_dev_param()
    if param is None:
        return {}
    try:
        raw = str(param.GetString(_MID_DEV_PREF_KEY, "") or "").strip()
    except Exception:
        raw = ""
    if not raw:
        return {}
    try:
        data = json.loads(raw)
    except Exception:
        return {}
    return dict(data) if isinstance(data, dict) else {}


def _save_mid_dev_editor_settings(editor_settings):
    param = _mid_dev_param()
    if param is None:
        return
    data = dict(editor_settings or {})
    try:
        raw = json.dumps(data, ensure_ascii=True, separators=(",", ":"))
    except Exception:
        return
    try:
        param.SetString(_MID_DEV_PREF_KEY, raw)
    except Exception:
        pass


class _StartDocumentWidget(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ELPlaner_StartDocument")
        self._force_projects = False
        self._last_doc_key = None
        self._project_row_ids = []
        self._open_project_doc_by_name = {}
        self._sort_key = "name"
        self._sort_asc = True
        self._build()

    def _build(self):
        root = QtWidgets.QVBoxLayout(self)
        root.setContentsMargins(6, 6, 6, 6)
        root.setSpacing(6)

        self._header = QtWidgets.QLabel(_tr("Start"), self)
        self._header.setStyleSheet("QLabel { font-weight: bold; font-size: 12pt; }")
        self._header.setVisible(False)

        self._tabs = QtWidgets.QTabWidget(self)
        root.addWidget(self._tabs, 1)

        # Project list view
        self._project_view = QtWidgets.QWidget(self)
        pv_l = QtWidgets.QVBoxLayout(self._project_view)
        pv_l.setContentsMargins(0, 0, 0, 0)
        pv_l.setSpacing(6)

        self._project_top_wrap = QtWidgets.QWidget(self._project_view)
        top_row = QtWidgets.QHBoxLayout(self._project_top_wrap)
        top_row.setContentsMargins(0, 0, 0, 0)
        top_row.setSpacing(6)
        self.btnNewProject = QtWidgets.QPushButton(_tr("Neues Projekt"), self._project_view)
        top_row.addWidget(self.btnNewProject)
        self.edProjectSearch = QtWidgets.QLineEdit(self._project_view)
        self.edProjectSearch.setPlaceholderText(_tr("Suche: Nr/Name/Strasse/Status"))
        self.btnProjectSearch = QtWidgets.QToolButton(self._project_view)
        self.btnProjectSearch.setText(_tr("Suchen"))
        try:
            self.btnProjectSearch.setToolButtonStyle(QtCore.Qt.ToolButtonTextOnly)
        except Exception:
            pass
        try:
            if Gui:
                if "SGK_ELEKTRO_SchemaView" in Gui.listCommands():
                    Gui.runCommand("SGK_ELEKTRO_SchemaView", 0)
        except Exception:
            pass

        self.dtProjectFrom = QtWidgets.QDateEdit(self._project_view)
        self.dtProjectTo = QtWidgets.QDateEdit(self._project_view)
        for dt in (self.dtProjectFrom, self.dtProjectTo):
            dt.setCalendarPopup(True)
            dt.setDisplayFormat("dd.MM.yy")
        try:
            min_date = QtCore.QDate(1900, 1, 1)
            self.dtProjectFrom.setMinimumDate(min_date)
            self.dtProjectTo.setMinimumDate(min_date)
            self.dtProjectFrom.setSpecialValueText(_tr("von"))
            self.dtProjectTo.setSpecialValueText(_tr("bis"))
            self.dtProjectFrom.setDate(min_date)
            self.dtProjectTo.setDate(min_date)
        except Exception:
            pass
        self.dtProjectFrom.setToolTip(_tr("Von-Datum"))
        self.dtProjectTo.setToolTip(_tr("Bis-Datum"))

        top_row.addSpacing(12)
        top_row.addWidget(self.edProjectSearch, 1)
        top_row.addWidget(self.btnProjectSearch, 0)
        top_row.addWidget(self.dtProjectFrom, 0)
        top_row.addWidget(self.dtProjectTo, 0)
        top_row.addStretch(1)
        self.btnMidDeveloper = QtWidgets.QToolButton(self._project_view)
        self.btnMidDeveloper.setIcon(_icon("sgk_template_edit.svg"))
        self.btnMidDeveloper.setIconSize(QtCore.QSize(20, 20))
        self.btnMidDeveloper.setToolTip(_tr("MID Developer oeffnen"))
        self.btnMidDeveloper.setAutoRaise(True)
        top_row.addWidget(self.btnMidDeveloper, 0, QtCore.Qt.AlignRight)
        pv_l.addWidget(self._project_top_wrap, 0)

        self._project_table = None
        self._project_header = QtWidgets.QTableWidget(1, 17, self._project_view)
        self._project_header.verticalHeader().setVisible(False)
        self._project_header.horizontalHeader().setVisible(False)
        self._project_header.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self._project_header.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
        self._project_header.setFocusPolicy(QtCore.Qt.NoFocus)
        self._project_header.setShowGrid(False)
        self._project_header.setMouseTracking(False)
        self._project_header.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self._project_header.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        try:
            self._project_header.setStyleSheet(
                "QTableWidget { background: #f5f5f5; }"
                "QTableWidget::item:hover { background: transparent; }"
                "QTableWidget::item:selected { background: transparent; }"
                "QTableWidget::item:focus { outline: none; }"
            )
        except Exception:
            pass
        try:
            hdr = self._project_header.horizontalHeader()
            for c in range(17):
                hdr.setSectionResizeMode(c, QtWidgets.QHeaderView.Fixed)
            self._project_header.setRowHeight(0, 24)
        except Exception:
            pass

        self._project_grid = QtWidgets.QTableWidget(10, 17, self._project_view)
        self._project_grid.verticalHeader().setVisible(False)
        self._project_grid.horizontalHeader().setVisible(False)
        self._project_grid.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self._project_grid.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
        self._project_grid.setFocusPolicy(QtCore.Qt.NoFocus)
        self._project_grid.setShowGrid(False)
        self._project_grid.setMouseTracking(False)
        self._project_grid.setAlternatingRowColors(False)
        self._project_grid.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        self._project_grid.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
        try:
            self._project_grid.setStyleSheet(
                "QTableWidget { background: #ffffff; }"
                "QTableWidget::item:hover { background: transparent; }"
                "QTableWidget::item:selected { background: transparent; }"
                "QTableWidget::item:focus { outline: none; }"
                "QTableWidget::item { background-clip: border; }"
                "QScrollBar:vertical { width: 0px; }"
                "QScrollBar::handle:vertical { width: 0px; }"
                "QScrollBar::add-line:vertical { height: 0px; }"
                "QScrollBar::sub-line:vertical { height: 0px; }"
                "QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical { background: none; }"
            )
        except Exception:
            pass
        for r in range(10):
            self._project_grid.setRowHeight(r, 26)
        for c in range(17):
            self._project_grid.setColumnWidth(c, 1)
        try:
            hdr = self._project_grid.horizontalHeader()
            for c in range(17):
                hdr.setSectionResizeMode(c, QtWidgets.QHeaderView.Fixed)
            self._project_grid.setColumnWidth(0, 15)
            self._project_grid.setColumnWidth(16, 15)
        except Exception:
            pass
        self._project_header_wrap = QtWidgets.QWidget(self._project_view)
        header_l = QtWidgets.QHBoxLayout(self._project_header_wrap)
        header_l.setContentsMargins(0, 0, 0, 0)
        header_l.setSpacing(0)
        header_l.addWidget(self._project_header, 0, QtCore.Qt.AlignLeft)
        pv_l.addWidget(self._project_header_wrap, 0)

        self._project_grid_wrap = QtWidgets.QWidget(self._project_view)
        wrap_l = QtWidgets.QHBoxLayout(self._project_grid_wrap)
        wrap_l.setContentsMargins(0, 0, 0, 0)
        wrap_l.setSpacing(0)
        wrap_l.addWidget(self._project_grid, 0, QtCore.Qt.AlignLeft)
        pv_l.addWidget(self._project_grid_wrap, 1)
        self._schedule_grid_width_update()

        # Schema list view
        self._schema_view = QtWidgets.QWidget(self)
        sv_l = QtWidgets.QVBoxLayout(self._schema_view)
        sv_l.setContentsMargins(0, 0, 0, 0)
        sv_l.setSpacing(6)

        sv_top = QtWidgets.QHBoxLayout()
        self.btnNewSchema = QtWidgets.QPushButton(_tr("Neues Schema"), self._schema_view)
        sv_top.addWidget(self.btnNewSchema)
        sv_top.addStretch(1)
        sv_l.addLayout(sv_top)

        self._schema_overview = ELPlanerProjectOverview(self._schema_view)
        sv_l.addWidget(self._schema_overview, 1)

        # Open projects tabs view (one tab per open project)
        self._open_projects_view = QtWidgets.QWidget(self)
        op_l = QtWidgets.QVBoxLayout(self._open_projects_view)
        op_l.setContentsMargins(0, 0, 0, 0)
        op_l.setSpacing(6)
        self._open_project_tabs = QtWidgets.QTabWidget(self._open_projects_view)
        try:
            self._open_project_tabs.setTabsClosable(False)
            self._open_project_tabs.setMovable(False)
        except Exception:
            pass
        op_l.addWidget(self._open_project_tabs, 1)

        try:
            self._tabs.addTab(self._project_view, _tr("Start"))
            self._tabs.addTab(self._schema_view, _tr("Schema"))
        except Exception:
            pass
        try:
            self._tabs.currentChanged.connect(self._on_tab_changed)
        except Exception:
            pass

        self.btnNewProject.clicked.connect(self._run_new_project)
        self.btnProjectSearch.clicked.connect(self._apply_project_filters)
        self.edProjectSearch.returnPressed.connect(self._apply_project_filters)
        self._project_grid.cellDoubleClicked.connect(self._on_project_grid_double_click)
        self.btnMidDeveloper.clicked.connect(self._open_mid_developer)
        self.btnNewSchema.clicked.connect(self._run_new_schema)
        # Projects button removed in schema tab.

    def refresh(self, doc=None):
        doc_key = None
        try:
            doc_key = getattr(doc, "Name", None)
        except Exception:
            doc_key = None
        if doc_key != self._last_doc_key:
            self._force_projects = False
        self._last_doc_key = doc_key
        open_docs = self._list_open_project_docs()
        self._ensure_schema_tab(bool(open_docs))
        self._ensure_open_projects_tab(bool(open_docs))
        self._refresh_open_projects_tabs(open_docs)
        if open_docs and not self._force_projects:
            if len(open_docs) == 1:
                one = open_docs[0]
                name = str(getattr(one, "Label", "") or getattr(one, "Name", "") or "")
                self._header.setText(_tr("Projekt: {name}").format(name=name))
            else:
                self._header.setText(_tr("Offene Projekte"))
            try:
                self._tabs.setCurrentWidget(self._schema_view)
            except Exception:
                pass
            try:
                self._schema_overview.refresh_schema_overview(docs=open_docs)
            except Exception:
                pass
        else:
            self._header.setText(_tr("Start"))
            try:
                self._tabs.setCurrentWidget(self._project_view)
            except Exception:
                pass
            self._load_projects()
            self._schedule_grid_width_update()

    def showEvent(self, event):
        try:
            super().showEvent(event)
        except Exception:
            pass
        self._schedule_grid_width_update()

    def resizeEvent(self, event):
        try:
            super().resizeEvent(event)
        except Exception:
            pass
        self._schedule_grid_width_update()

    def _schedule_grid_width_update(self):
        try:
            QtCore.QTimer.singleShot(0, self._update_project_grid_width)
            QtCore.QTimer.singleShot(60, self._update_project_grid_width)
        except Exception:
            self._update_project_grid_width()

    def _on_tab_changed(self, _index):
        try:
            if self._tabs.currentWidget() is self._project_view:
                self._load_projects()
                self._schedule_grid_width_update()
        except Exception:
            pass
        try:
            if self._tabs.currentWidget() is self._schema_view:
                open_docs = self._list_open_project_docs()
                if not open_docs:
                    self._tabs.setCurrentWidget(self._project_view)
                else:
                    self._schema_overview.refresh_schema_overview(docs=open_docs)
            if self._tabs.currentWidget() is self._open_projects_view:
                open_docs = self._list_open_project_docs()
                if not open_docs:
                    self._tabs.setCurrentWidget(self._project_view)
                else:
                    self._refresh_open_projects_tabs(open_docs)
        except Exception:
            pass

    def _update_project_grid_width(self):
        wrap = getattr(self, "_project_grid_wrap", None)
        view = getattr(self, "_project_view", None)
        tabs = getattr(self, "_tabs", None)
        if not (wrap and view):
            return
        try:
            _ = tabs
            wrap.setMinimumWidth(0)
            wrap.setMaximumWidth(16777215)
            try:
                self._project_grid.setMinimumWidth(0)
                self._project_grid.setMaximumWidth(16777215)
            except Exception:
                pass

            grid = self._project_grid
            if not grid:
                return
            fm = grid.fontMetrics()

            def _max_text(col):
                max_w = 0
                for r in range(grid.rowCount()):
                    item = grid.item(r, col)
                    if item:
                        max_w = max(max_w, fm.horizontalAdvance(item.text()))
                return max_w

            def _max_widget(col):
                max_w = 0
                for r in range(grid.rowCount()):
                    w = grid.cellWidget(r, col)
                    if w:
                        try:
                            max_w = max(max_w, w.sizeHint().width())
                        except Exception:
                            pass
                return max_w

            grid.setColumnWidth(0, 15)
            grid.setColumnWidth(16, 15)
            for c in range(13, 16):
                grid.setColumnWidth(c, 1)

            grid.setColumnWidth(1, 28)
            grid.setColumnWidth(2, 28)

            for col in (3, 4, 5, 6, 7, 8):
                w = _max_text(col)
                grid.setColumnWidth(col, max(50, w + 16))

            for col in (9, 10, 11, 12):
                w = _max_widget(col)
                if w <= 0:
                    w = fm.horizontalAdvance(_tr("Edit Info"))
                grid.setColumnWidth(col, max(60, w + 16))

            try:
                total_w = 0
                for c in range(grid.columnCount()):
                    total_w += grid.columnWidth(c)
                total_w += int(grid.frameWidth() * 2)
                grid.setMinimumWidth(total_w)
                wrap.setMinimumWidth(total_w)
                try:
                    if getattr(self, "_project_top_wrap", None):
                        self._project_top_wrap.setFixedWidth(total_w)
                    if getattr(self, "_project_header_wrap", None):
                        self._project_header_wrap.setFixedWidth(total_w)
                    if getattr(self, "_project_header", None):
                        self._project_header.setFixedWidth(total_w)
                except Exception:
                    pass
                try:
                    header = getattr(self, "_project_header", None)
                    if header:
                        for c in range(header.columnCount()):
                            header.setColumnWidth(c, grid.columnWidth(c))
                except Exception:
                    pass
            except Exception:
                pass
        except Exception:
            pass

    def _list_open_project_docs(self):
        docs = []
        try:
            import FreeCAD as App
            docs = list(getattr(App, "listDocuments", lambda: {})().values())
        except Exception:
            docs = []
        out = []
        for d in docs:
            try:
                if elplaner_start_rules._is_sgk_project_doc(d):
                    out.append(d)
            except Exception:
                continue
        return out

    def _ensure_schema_tab(self, visible):
        try:
            idx = self._tabs.indexOf(self._schema_view)
        except Exception:
            idx = -1
        if visible:
            if idx < 0:
                try:
                    self._tabs.addTab(self._schema_view, _tr("Schema"))
                except Exception:
                    pass
        else:
            if idx >= 0:
                try:
                    self._tabs.removeTab(idx)
                except Exception:
                    pass

    def _ensure_open_projects_tab(self, visible):
        try:
            idx = self._tabs.indexOf(self._open_projects_view)
        except Exception:
            idx = -1
        if visible:
            if idx < 0:
                try:
                    self._tabs.addTab(self._open_projects_view, _tr("Offene Projekte"))
                except Exception:
                    pass
        else:
            if idx >= 0:
                try:
                    self._tabs.removeTab(idx)
                except Exception:
                    pass

    def _doc_display_name(self, doc):
        label = str(getattr(doc, "Label", "") or "").strip()
        name = str(getattr(doc, "Name", "") or "").strip()
        return label or name or _tr("Projekt")

    def _refresh_open_projects_tabs(self, open_docs):
        tabs = getattr(self, "_open_project_tabs", None)
        if tabs is None:
            return
        docs = [d for d in (open_docs or []) if d]
        docs.sort(key=lambda d: self._doc_display_name(d).lower())
        self._open_project_doc_by_name = {}
        tabs.clear()
        for doc in docs:
            doc_name = str(getattr(doc, "Name", "") or "")
            if not doc_name:
                continue
            self._open_project_doc_by_name[doc_name] = doc
            page = QtWidgets.QWidget(tabs)
            lay = QtWidgets.QVBoxLayout(page)
            lay.setContentsMargins(0, 0, 0, 0)
            lay.setSpacing(6)

            top = QtWidgets.QHBoxLayout()
            top.setContentsMargins(0, 0, 0, 0)
            top.setSpacing(6)
            btn_save = QtWidgets.QToolButton(page)
            btn_save.setText(_tr("Speichern"))
            btn_save.setToolButtonStyle(QtCore.Qt.ToolButtonTextOnly)
            btn_close = QtWidgets.QToolButton(page)
            btn_close.setText(_tr("Schliessen"))
            btn_close.setToolButtonStyle(QtCore.Qt.ToolButtonTextOnly)
            top.addWidget(btn_save, 0)
            top.addWidget(btn_close, 0)
            top.addStretch(1)
            lay.addLayout(top)

            ov = ELPlanerProjectOverview(page)
            ov.refresh_schema_overview(docs=[doc])
            lay.addWidget(ov, 1)

            btn_save.clicked.connect(lambda _=False, n=doc_name: self._save_open_project_doc(n))
            btn_close.clicked.connect(lambda _=False, n=doc_name: self._close_open_project_doc(n))

            tabs.addTab(page, self._doc_display_name(doc))

    def _save_open_project_doc(self, doc_name):
        doc = self._open_project_doc_by_name.get(str(doc_name or ""))
        if doc is None:
            return
        try:
            from sgk_library.ui.project_db_save import save_doc_to_db
            save_doc_to_db(doc)
            try:
                QtWidgets.QMessageBox.information(self, _tr("Projekt"), _tr("Projekt gespeichert."))
            except Exception:
                pass
        except Exception as e:
            try:
                QtWidgets.QMessageBox.critical(self, _tr("Speichern"), str(e))
            except Exception:
                pass

    def _close_open_project_doc(self, doc_name):
        doc = self._open_project_doc_by_name.get(str(doc_name or ""))
        if doc is None:
            return
        try:
            reply = QtWidgets.QMessageBox.question(
                self,
                _tr("Projekt schliessen"),
                _tr("Projekt vor dem Schliessen speichern?"),
                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No | QtWidgets.QMessageBox.Cancel,
                QtWidgets.QMessageBox.Yes,
            )
        except Exception:
            reply = QtWidgets.QMessageBox.No
        if reply == QtWidgets.QMessageBox.Cancel:
            return
        if reply == QtWidgets.QMessageBox.Yes:
            try:
                from sgk_library.ui.project_db_save import save_doc_to_db
                save_doc_to_db(doc)
            except Exception as e:
                try:
                    QtWidgets.QMessageBox.critical(self, _tr("Speichern"), str(e))
                except Exception:
                    pass
                return
        try:
            import FreeCAD as App
            App.closeDocument(str(getattr(doc, "Name", "") or ""))
        except Exception as e:
            try:
                QtWidgets.QMessageBox.critical(self, _tr("Projekt schliessen"), str(e))
            except Exception:
                pass
            return
        self.refresh()

    def _load_projects(self):
        grid = self._project_grid
        header = getattr(self, "_project_header", None)
        if grid is None:
            return
        try:
            filters = self._current_project_filters()
            rows = project_manager_dialog.list_projects(
                limit=200,
                search_text=filters.get("search_text"),
                date_from=filters.get("date_from"),
                date_to=filters.get("date_to"),
            )
        except Exception:
            rows = []
        rows = self._sort_rows(rows)
        self._project_row_ids = [r.get("id") for r in rows]
        total_rows = max(10, len(rows) * 3)
        grid.clearContents()
        grid.setRowCount(total_rows)
        grid.setColumnCount(17)
        for r in range(total_rows):
            grid.setRowHeight(r, 26)

        if header is not None:
            self._build_sort_header(header)

        def _pad_cols_white():
            white = QtGui.QBrush(QtGui.QColor(255, 255, 255))
            for rr in range(grid.rowCount()):
                for cc in (0, 16):
                    item = grid.item(rr, cc)
                    if item is None:
                        item = QtWidgets.QTableWidgetItem("")
                        item.setFlags(QtCore.Qt.NoItemFlags)
                        grid.setItem(rr, cc, item)
                    try:
                        item.setBackground(white)
                    except Exception:
                        pass

        def _apply_row_bg(start_row, brush):
            if brush is None:
                return
            for rr in range(start_row, start_row + 3):
                for cc in range(grid.columnCount()):
                    if cc in (0, 16):
                        continue
                    item = grid.item(rr, cc)
                    if item is None:
                        item = QtWidgets.QTableWidgetItem("")
                        item.setFlags(QtCore.Qt.NoItemFlags)
                        grid.setItem(rr, cc, item)
                    try:
                        item.setBackground(brush)
                    except Exception:
                        pass

        def _set_text(row, col, text, align=QtCore.Qt.AlignVCenter | QtCore.Qt.AlignLeft, bg=None):
            it = QtWidgets.QTableWidgetItem(str(text or ""))
            it.setTextAlignment(align)
            if bg is not None:
                try:
                    it.setBackground(bg)
                except Exception:
                    pass
            grid.setItem(row, col, it)

        def _set_button(row, col, text, on_click, bg=None):
            if bg is not None:
                try:
                    item = QtWidgets.QTableWidgetItem("")
                    item.setFlags(QtCore.Qt.NoItemFlags)
                    item.setBackground(bg)
                    grid.setItem(row, col, item)
                except Exception:
                    pass
            btn = QtWidgets.QToolButton(grid)
            btn.setText(str(text))
            btn.setToolButtonStyle(QtCore.Qt.ToolButtonTextOnly)
            try:
                btn.setStyleSheet("QToolButton { background: transparent; } QToolButton:hover { background: transparent; }")
            except Exception:
                pass
            btn.clicked.connect(on_click)
            grid.setCellWidget(row, col, btn)

        for idx, row in enumerate(rows):
            base = idx * 3
            mid = base + 1
            if base + 2 >= total_rows:
                break
            alt_brush = QtGui.QBrush(QtGui.QColor(230, 230, 230)) if idx % 2 == 1 else None
            _apply_row_bg(base, alt_brush)
            try:
                grid.setSpan(base, 1, 3, 2)
            except Exception:
                pass

            icon = QtGui.QPixmap(_icon_path("project_manager.svg"))
            icon_lbl = QtWidgets.QLabel(grid)
            icon_lbl.setAlignment(QtCore.Qt.AlignCenter)
            if not icon.isNull():
                icon_lbl.setPixmap(icon.scaled(56, 56, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
            try:
                icon_lbl.setStyleSheet("QLabel { background: transparent; }")
            except Exception:
                pass
            grid.setCellWidget(base, 1, icon_lbl)

            _set_text(mid, 3, row.get("project_no", "") or "", bg=alt_brush)
            _set_text(mid, 4, row.get("name", "") or "", bg=alt_brush)
            _set_text(mid, 5, row.get("address", "") or "", bg=alt_brush)
            _set_text(mid, 6, self._format_date(row.get("created_at")), bg=alt_brush)
            _set_text(mid, 7, self._format_date(row.get("updated_at")), bg=alt_brush)
            _set_text(mid, 8, row.get("status", "") or "", QtCore.Qt.AlignVCenter | QtCore.Qt.AlignHCenter, bg=alt_brush)

            pid = row.get("id")
            _set_button(mid, 9, _tr("Oeffnen"), lambda _=False, pid=pid: self._open_project_by_id(pid), bg=alt_brush)
            _set_button(mid, 10, _tr("Edit Info"), lambda _=False, pid=pid, data=row: self._edit_project_by_id(pid, data), bg=alt_brush)
            _set_button(mid, 11, _tr("Copy"), lambda _=False, pid=pid: self._copy_project_by_id(pid), bg=alt_brush)
            _set_button(mid, 12, _tr("Loeschen"), lambda _=False, pid=pid: self._delete_project_by_id(pid), bg=alt_brush)

            if alt_brush is not None:
                for rr in range(base, base + 3):
                    for cc in (9, 10, 11, 12):
                        item = grid.item(rr, cc)
                        if item is None:
                            item = QtWidgets.QTableWidgetItem("")
                            item.setFlags(QtCore.Qt.NoItemFlags)
                            grid.setItem(rr, cc, item)
                        try:
                            item.setBackground(alt_brush)
                        except Exception:
                            pass

        _pad_cols_white()

    def _show_projects(self):
        self._force_projects = True
        self._header.setText(_tr("Start"))
        try:
            self._tabs.setCurrentWidget(self._project_view)
        except Exception:
            pass
        self._load_projects()

    def _run_new_project(self):
        try:
            import FreeCADGui as Gui
        except Exception:
            Gui = None
        try:
            if Gui:
                if "SGK_Library_NewProject" not in Gui.listCommands():
                    try:
                        from sgk_library import commands as sgk_commands
                        sgk_commands.ensure_commands()
                    except Exception:
                        pass
                if "SGK_Library_NewProject" in Gui.listCommands():
                    Gui.runCommand("SGK_Library_NewProject", 0)
                    return
        except Exception:
            pass
        try:
            from sgk_library.ui.project_new_dialog import run_new_project_popup
            mw = Gui.getMainWindow() if Gui else None
            run_new_project_popup(mw)
        except Exception:
            pass

    def _open_mid_developer(self):
        try:
            from sgk_library.elektro.ui.template_editor_dialog import TemplateEditorDialog
            from sgk_library.elektro.importer import titleblock_importer as tb_importer
        except Exception as exc:
            QtWidgets.QMessageBox.warning(self, _tr("MID Developer"), str(exc))
            return
        editor_settings = _load_mid_dev_editor_settings()
        try:
            xml_source = tb_importer._build_simple_xml(
                "MID Developer",
                [],
                cols_spec="",
                rows_spec="",
                shapes=[],
                constraints=[],
                editor_settings=editor_settings,
            )
        except Exception:
            xml_source = ""
        template_row = {
            "id": 0,
            "name": "MID Developer",
            "xml_source": xml_source,
            "source_file": "",
            "designer_mode": "master",
        }
        dlg = TemplateEditorDialog(
            template_row,
            [],
            parent=self,
            designer_mode="master",
            developer_mode=True,
        )
        dlg.setWindowTitle(_tr("MID Developer"))
        try:
            dlg._set_ribbon_tab(_tr("Arbeitsflaechen"))
        except Exception:
            pass
        try:
            dlg._redraw_preview()
            dlg._fit_preview_scene()
        except Exception:
            pass
        try:
            dlg.exec_()
        except Exception:
            dlg.exec()
        try:
            payload = dlg.result_payload() or {}
            _save_mid_dev_editor_settings(payload.get("editor_settings", {}))
        except Exception:
            pass

    def _run_new_schema(self):
        target_doc = self._select_schema_project_doc()
        if not target_doc:
            return
        fmt = None
        orient = None
        try:
            from sgk_library.elektro.ui.template_editor_dialog import prompt_workspace_format
            from sgk_library.elektro.commands import schema_pages
        except Exception:
            prompt_workspace_format = None
            schema_pages = None
        if prompt_workspace_format:
            formats = None
            if schema_pages:
                try:
                    formats = list(schema_pages.PAGE_FORMAT_MM.keys())
                except Exception:
                    formats = None
            result = prompt_workspace_format(
                parent=self,
                scale_locked=True,
                scale_value="1:1",
                page_format="A4",
                orientation="landscape",
                units="metric",
                formats=formats,
            )
            if not result:
                return
            fmt = result.get("page_format")
            orient = result.get("orientation")
        else:
            try:
                QtWidgets.QMessageBox.information(self, _tr("Schema"), _tr("Format-Dialog nicht verfuegbar."))
            except Exception:
                pass
            return
        try:
            import FreeCAD as App
        except Exception:
            App = None
        try:
            import FreeCADGui as Gui
        except Exception:
            Gui = None
        try:
            if App and getattr(target_doc, "Name", None):
                App.setActiveDocument(target_doc.Name)
        except Exception:
            pass
        try:
            if Gui and getattr(target_doc, "Name", None):
                Gui.activateDocument(target_doc.Name)
        except Exception:
            pass
        try:
            from sgk_library.elektro.commands.schema_init import create_next_schema_and_activate
            ok, msg = create_next_schema_and_activate(
                doc=target_doc,
                page_format=fmt,
                orientation=orient,
            )
            if ok:
                try:
                    from sgk_library.elektro.commands.schema_pages import get_active_schema
                    from sgk_library.elektro.ui.schema_mdi_view import open_or_focus_schema_view
                    schema = get_active_schema(target_doc, prefer_selection=False)
                    if schema:
                        open_or_focus_schema_view(schema=schema, doc=target_doc)
                except Exception:
                    pass
                try:
                    from sgk_library.ui.project_db_save import save_doc_to_db
                    save_doc_to_db(target_doc)
                except Exception:
                    pass
            try:
                QtWidgets.QMessageBox.information(self, _tr("SGK ELEKTRO Schema"), msg if ok else (_tr("Fehler: {msg}").format(msg=str(msg))))
            except Exception:
                pass
            return
        except Exception:
            pass

    def _select_schema_project_doc(self):
        docs = self._list_open_project_docs()
        if not docs:
            try:
                QtWidgets.QMessageBox.information(self, _tr("Schema"), _tr("Kein Projekt geoeffnet."))
            except Exception:
                pass
            return None
        if len(docs) == 1:
            return docs[0]
        items = []
        mapping = {}
        for doc in docs:
            name = str(getattr(doc, "Name", "") or "")
            label = str(getattr(doc, "Label", "") or "")
            display = label if label else name
            if name and display != name:
                display = "{} [{}]".format(display, name)
            items.append(display)
            mapping[display] = doc
        try:
            title = _tr("Projekt auswaehlen")
            prompt = _tr("Schema erstellen in:")
            selected, ok = QtWidgets.QInputDialog.getItem(self, title, prompt, items, 0, False)
            if not ok:
                return None
            return mapping.get(str(selected))
        except Exception:
            return None

    def _open_selected_project(self):
        return

    def _on_project_grid_double_click(self, row, _col):
        if row is None or row < 0:
            return
        idx = int(row // 3)
        if idx < 0 or idx >= len(self._project_row_ids):
            return
        pid = self._project_row_ids[idx]
        if pid:
            self._open_project_by_id(pid)

    def _open_project_by_id(self, project_id):
        try:
            project_manager_dialog.open_project_from_db(int(project_id))
            try:
                self._ensure_schema_tab(True)
                self._ensure_open_projects_tab(True)
                self._tabs.setCurrentWidget(self._open_projects_view)
            except Exception:
                pass
        except Exception as e:
            try:
                QtWidgets.QMessageBox.critical(self, _tr("Projekt oeffnen"), str(e))
            except Exception:
                pass

    def _apply_project_filters(self):
        self._load_projects()
        self._schedule_grid_width_update()

    def _format_date(self, value):
        if value is None:
            return ""
        try:
            if hasattr(value, "strftime"):
                return value.strftime("%d.%m.%y")
        except Exception:
            pass
        try:
            text = str(value)
        except Exception:
            return ""
        if not text:
            return ""
        try:
            from datetime import datetime
            for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y-%m-%d %H:%M:%S.%f"):
                try:
                    dt = datetime.strptime(text, fmt)
                    return dt.strftime("%d.%m.%y")
                except Exception:
                    continue
        except Exception:
            pass
        return text

    def _sort_rows(self, rows):
        key = str(getattr(self, "_sort_key", "name") or "name")
        asc = bool(getattr(self, "_sort_asc", True))

        def _parse_dt(val):
            if val is None:
                return ""
            try:
                if hasattr(val, "strftime"):
                    return val
            except Exception:
                pass
            try:
                from datetime import datetime
                for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d", "%Y-%m-%d %H:%M:%S.%f"):
                    try:
                        return datetime.strptime(str(val), fmt)
                    except Exception:
                        continue
            except Exception:
                pass
            return str(val)

        def _val(row):
            v = row.get(key)
            if key in ("created_at", "updated_at"):
                return _parse_dt(v)
            return str(v or "")

        try:
            return sorted(rows, key=_val, reverse=not asc)
        except Exception:
            return rows

    def _toggle_sort(self, key):
        if self._sort_key == key:
            self._sort_asc = not self._sort_asc
        else:
            self._sort_key = key
            self._sort_asc = True
        self._load_projects()
        self._schedule_grid_width_update()

    def _sort_label(self, label, key):
        if self._sort_key == key:
            return "{} {}".format(label, "^" if self._sort_asc else "v")
        return label

    def _build_sort_header(self, grid):
        if not grid:
            return
        try:
            grid.clearContents()
            grid.setRowCount(1)
            grid.setColumnCount(17)
            grid.setRowHeight(0, 24)
        except Exception:
            pass
        header_bg = QtGui.QBrush(QtGui.QColor(230, 230, 230))
        for c in range(grid.columnCount()):
            item = grid.item(0, c)
            if item is None:
                item = QtWidgets.QTableWidgetItem("")
            item.setFlags(QtCore.Qt.NoItemFlags)
            try:
                item.setBackground(header_bg)
            except Exception:
                pass
            grid.setItem(0, c, item)

        def _add(col, label, key):
            btn = QtWidgets.QToolButton(grid)
            btn.setText(self._sort_label(label, key))
            btn.setToolButtonStyle(QtCore.Qt.ToolButtonTextOnly)
            try:
                btn.setStyleSheet("QToolButton { background: transparent; } QToolButton:hover { background: transparent; }")
            except Exception:
                pass
            btn.clicked.connect(lambda _=False, k=key: self._toggle_sort(k))
            grid.setCellWidget(0, col, btn)

        _add(3, _tr("Projekt-Nr"), "project_no")
        _add(4, _tr("Projekt Name"), "name")
        _add(5, _tr("Adresse"), "address")
        _add(6, _tr("Erstellt"), "created_at")
        _add(7, _tr("Geaendert"), "updated_at")
        _add(8, _tr("Status"), "status")

    def _current_project_filters(self):
        out = {"search_text": None, "date_from": None, "date_to": None}
        try:
            text = str(self.edProjectSearch.text() or "").strip()
            out["search_text"] = text if text else None
        except Exception:
            pass
        try:
            min_date = QtCore.QDate(1900, 1, 1)
            d1 = self.dtProjectFrom.date()
            d2 = self.dtProjectTo.date()
            if d1 and d1.isValid() and d1 > min_date:
                out["date_from"] = d1.toString("yyyy-MM-dd")
            if d2 and d2.isValid() and d2 > min_date:
                out["date_to"] = d2.toString("yyyy-MM-dd")
        except Exception:
            pass
        return out

    def _edit_project_by_id(self, project_id, data=None):
        try:
            from sgk_library.ui.project_new_dialog import NewProjectDialog
        except Exception as e:
            try:
                QtWidgets.QMessageBox.critical(self, _tr("Fehler"), _tr("NewProject Dialog nicht verfuegbar: {err}").format(err=str(e)))
            except Exception:
                pass
            return
        dlg = NewProjectDialog(self)
        if data:
            try:
                dlg.edProjectNo.setText(str(data.get("project_no", "") or ""))
                dlg.edName.setText(str(data.get("name", "") or ""))
                dlg.edCustomer.setText(str(data.get("customer", "") or ""))
                dlg.edAddress.setText(str(data.get("address", "") or ""))
                try:
                    dlg.cbStatus.setCurrentText(str(data.get("status", "") or "draft"))
                except Exception:
                    pass
            except Exception:
                pass
        if dlg.exec_() != QtWidgets.QDialog.Accepted:
            return
        try:
            project_manager_dialog.update_project(int(project_id), dlg.values())
            self._load_projects()
        except Exception as e:
            try:
                QtWidgets.QMessageBox.critical(self, _tr("Update fehlgeschlagen"), str(e))
            except Exception:
                pass

    def _copy_project_by_id(self, project_id):
        _ = project_id
        try:
            QtWidgets.QMessageBox.information(self, _tr("Copy"), _tr("Projekt kopieren ist noch nicht implementiert."))
        except Exception:
            pass

    def _delete_project_by_id(self, project_id):
        try:
            if QtWidgets.QMessageBox.question(
                self,
                _tr("Loeschen"),
                _tr("Projekt wirklich loeschen?"),
                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
                QtWidgets.QMessageBox.No,
            ) != QtWidgets.QMessageBox.Yes:
                return
        except Exception:
            return
        try:
            project_manager_dialog.delete_project(int(project_id))
            self._load_projects()
        except Exception as e:
            try:
                QtWidgets.QMessageBox.critical(self, _tr("Loeschen fehlgeschlagen"), str(e))
            except Exception:
                pass


def open_or_focus_start_document(main_window, doc=None):
    global _START_SUBWINDOW
    global _START_WIDGET
    if _START_STANDALONE_WINDOW:
        if _START_WIDGET is not None:
            try:
                _START_WIDGET.show()
                _START_WIDGET.raise_()
                _START_WIDGET.activateWindow()
            except Exception:
                pass
        else:
            _START_WIDGET = _StartDocumentWidget(None)
            flags = QtCore.Qt.Window | QtCore.Qt.WindowMinimizeButtonHint | QtCore.Qt.WindowMaximizeButtonHint | QtCore.Qt.WindowCloseButtonHint
            try:
                _START_WIDGET.setWindowFlags(flags)
            except Exception:
                pass
            _START_WIDGET.setAttribute(QtCore.Qt.WA_DeleteOnClose, True)
            _START_WIDGET.setWindowTitle(_tr("Start"))

            def _clear_refs(*_args):
                global _START_SUBWINDOW
                global _START_WIDGET
                _START_SUBWINDOW = None
                _START_WIDGET = None

            try:
                _START_WIDGET.destroyed.connect(_clear_refs)
            except Exception:
                pass
            try:
                _START_WIDGET.show()
            except Exception:
                pass
        _START_SUBWINDOW = None
    else:
        mdi = _mdi_area(main_window)
        if not mdi:
            return
        if _START_SUBWINDOW and _START_SUBWINDOW in mdi.subWindowList():
            try:
                mdi.setActiveSubWindow(_START_SUBWINDOW)
            except Exception:
                pass
        else:
            _START_WIDGET = _StartDocumentWidget(mdi)
            sub = mdi.addSubWindow(_START_WIDGET)
            sub.setWindowTitle(_tr("Start"))
            _START_SUBWINDOW = sub
            try:
                sub.show()
            except Exception:
                pass
    update_start_document(doc)


def update_start_document(doc=None):
    if _START_WIDGET and hasattr(_START_WIDGET, "refresh"):
        try:
            _START_WIDGET.refresh(doc)
        except Exception:
            pass
