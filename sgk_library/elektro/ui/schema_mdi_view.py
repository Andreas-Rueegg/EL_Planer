# -*- coding: utf-8 -*-
"""Schema MDI view (2D) with integrated page manager."""

import os
import math
import json
import re
import hashlib
import time

from sgk_library.elektro.commands.schema_pages import (
    assign_titleblock,
    append_page,
    clear_titleblock,
    copy_page,
    delete_page,
    get_effective_page_variables,
    get_active_doc,
    get_active_page,
    get_active_schema,
    get_master_titleblock_id,
    get_page_template_id,
    get_master_template_variables,
    insert_page,
    list_pages,
    move_page,
    reorder_pages,
    set_master_template_variables,
    set_page_template_detached,
    set_page_template_variables,
    set_schema_global_variables,
    set_active_page,
    set_active_schema,
    set_page_size,
    set_page_title,
    ensure_schema_document,
    get_schema_global_variables,
    get_schema_visual_settings,
    set_schema_visual_settings,
)
from sgk_library.elektro import db as elec_db
from sgk_library.elektro.importer import titleblock_importer as tb_importer
from sgk_library.elektro.ui.template_editor_dialog import TemplateEditorDialog, TemplateSelectDialog
from sgk_library.i18n import tr as _tr

try:
    from PySide2 import QtCore, QtGui, QtWidgets
except Exception:
    from PySide6 import QtCore, QtGui, QtWidgets  # type: ignore


_SCHEMA_VIEWS = {}  # (doc_name, schema_guid) -> QMdiSubWindow
_SCHEMA_VIEW_MODE = "designer"  # "designer" or "schema"
_SCHEMA_STANDALONE_WINDOW = True
_FORMAT_KEYS = ["A4", "A3", "A2", "A1", "A0"]
_TEMPLATE_PRINT_MARGIN_MM = 8.0
_PAGE_OUTER_MARGIN_MM = 6.0
_PAGE_HEADER_BAND_MM = 2.0
_TEMPLATE_CELL_INNER_MARGIN_MM = 0.0
_TEMPLATE_ORIGIN_OFFSET_X_MM = 0.0
_TEMPLATE_ORIGIN_OFFSET_Y_MM = 0.0
_COMPANY_PREF_PATH = "User parameter:BaseApp/Preferences/SGKLibrary/Company"
_COMPANY_PREF_KEY = "company_vars_json"

_SCHEMA_VISUAL_DEFAULTS = {
    "margin_top": 6.0,
    "margin_right": 6.0,
    "margin_bottom": 6.0,
    "margin_left": 6.0,
    "band_top": 6.0,
    "band_right": 6.0,
    "band_bottom": 6.0,
    "band_left": 6.0,
    "band_top_on": True,
    "band_right_on": True,
    "band_bottom_on": True,
    "band_left_on": True,
    "grid_on": True,
    "grid_cols": 10,
    "grid_rows": 10,
    "grid_subdiv": 5,
    "grid_sub_color": "#c4d2e0",
    "grid_sub_width": 0.6,
    "grid_main_color": "#7b8ea6",
    "grid_main_width": 1.0,
    "grid_contrast": 100,
    "band_text_color": "#1c2b3a",
    "band_font_px": 10,
    "frame_color": "#202020",
    "frame_width": 0.6,
    "template_anchor": "bottom",
    "template_inside_frame": False,
    "frame_letter_list": "",
    "frame_letter_manual": False,
    "sheet_grid_on": False,
    "sheet_grid_count": 0,
    "sheet_grid_color": "#9fb3c8",
    "sheet_grid_master_color": "#111111",
    "sheet_grid_master_width": 1.25,
    "sheet_grid_sub_color": "#9fb3c8",
    "sheet_grid_sub_width": 1.0,
}

_BACKUP_INTERVAL_MS = 120000
_BACKUP_CHANGE_THRESHOLD = 20
_BACKUP_MIN_WRITE_DT_SEC = 8.0


def _company_param():
    try:
        import FreeCAD as App
    except Exception:
        return None
    try:
        return App.ParamGet(_COMPANY_PREF_PATH)
    except Exception:
        return None


def get_company_default_variables():
    param = _company_param()
    if not param:
        return {}
    try:
        raw = param.GetString(_COMPANY_PREF_KEY, "") or ""
    except Exception:
        raw = ""
    if not raw.strip():
        return {}
    try:
        data = json.loads(raw)
    except Exception:
        data = {}
    if not isinstance(data, dict):
        return {}
    out = {}
    for k, v in data.items():
        key = str(k or "").strip()
        if not key:
            continue
        if isinstance(v, (dict, list, tuple, set)):
            continue
        out[key] = str(v or "")
    return out


def set_company_default_variables(values):
    param = _company_param()
    if not param:
        return
    out = {}
    for k, v in (values or {}).items():
        key = str(k or "").strip()
        if not key:
            continue
        if isinstance(v, (dict, list, tuple, set)):
            continue
        out[key] = str(v or "")
    try:
        raw = json.dumps(out, ensure_ascii=True, separators=(",", ":"))
    except Exception:
        raw = "{}"
    try:
        param.SetString(_COMPANY_PREF_KEY, raw)
    except Exception:
        pass


def _icon_path(filename):
    try:
        import sgk_library

        base = os.path.normpath(os.path.join(os.path.dirname(sgk_library.__file__), "..", "Resources", "icons"))
        path = os.path.join(base, filename)
        return path if os.path.isfile(path) else ""
    except Exception:
        return ""


def _icon(filename):
    path = _icon_path(filename)
    if path:
        return QtGui.QIcon(path)
    return QtGui.QIcon()


def _main_window():
    try:
        import FreeCADGui as Gui

        return Gui.getMainWindow()
    except Exception:
        return None


def _mdi_area(mw):
    if not mw:
        return None
    return mw.findChild(QtWidgets.QMdiArea)


def _view_key(doc, schema):
    return (getattr(doc, "Name", "ActiveDocument"), getattr(schema, "SGK_schema_guid", ""))


def _refresh_panel(select_page_no=None):
    try:
        import FreeCADGui as Gui

        mw = Gui.getMainWindow()
        panel = mw.findChild(QtWidgets.QWidget, "ELEKTRO_PanelRoot") if mw else None
        if panel and hasattr(panel, "refresh_pages_from_schema"):
            panel.refresh_pages_from_schema(select_page_no=select_page_no)
    except Exception:
        pass


def is_schema_mdi_open():
    return bool(_SCHEMA_VIEWS)


def _active_schema_context():
    # Prefer active standalone schema windows first.
    try:
        app = QtWidgets.QApplication.instance()
        aw = app.activeWindow() if app else None
    except Exception:
        aw = None
    if aw is not None and isinstance(aw, (SchemaMDIWidget, SchemaDesignerHost)):
        return aw, getattr(aw, "doc", None), getattr(aw, "schema", None)
    try:
        for w in list(_SCHEMA_VIEWS.values()):
            if isinstance(w, (SchemaMDIWidget, SchemaDesignerHost)) and w.isVisible():
                try:
                    if w.isActiveWindow():
                        return w, getattr(w, "doc", None), getattr(w, "schema", None)
                except Exception:
                    continue
    except Exception:
        pass
    try:
        import FreeCADGui as Gui
        mw = Gui.getMainWindow()
    except Exception:
        mw = None
    mdi = _mdi_area(mw)
    if not mdi:
        return None, None, None
    sub = mdi.activeSubWindow()
    if not sub:
        return None, None, None
    widget = sub.widget()
    if isinstance(widget, (SchemaMDIWidget, SchemaDesignerHost)):
        return widget, getattr(widget, "doc", None), getattr(widget, "schema", None)
    return None, None, None


def has_active_schema_context():
    _widget, doc, schema = _active_schema_context()
    return bool(doc and schema)


def schema_insert_page_before():
    widget, doc, schema = _active_schema_context()
    if not (doc and schema):
        return
    if widget and hasattr(widget, "insert_page_before_current"):
        widget.insert_page_before_current()
        return
    current = get_active_page(doc, schema)
    current_no = int((current or {}).get("no", 1) or 1)
    page = insert_page(doc, schema, after_page_no=max(0, current_no - 1), title="")
    try:
        doc.recompute()
    except Exception:
        pass
    if widget and hasattr(widget, "refresh_pages"):
        widget.refresh_pages(select_page_no=(page or {}).get("no"))
        if page and hasattr(widget, "_load_designer_for_page"):
            widget._load_designer_for_page(int(page.get("no", 0) or 0))


def schema_insert_page_after():
    widget, doc, schema = _active_schema_context()
    if not (doc and schema):
        return
    if widget and hasattr(widget, "insert_page_after_current"):
        widget.insert_page_after_current()
        return
    current = get_active_page(doc, schema)
    after_no = int((current or {}).get("no", 0) or 0)
    page = insert_page(doc, schema, after_page_no=after_no, title="")
    try:
        doc.recompute()
    except Exception:
        pass
    if widget and hasattr(widget, "refresh_pages"):
        widget.refresh_pages(select_page_no=(page or {}).get("no"))
        if page and hasattr(widget, "_load_designer_for_page"):
            widget._load_designer_for_page(int(page.get("no", 0) or 0))


def schema_copy_page():
    widget, doc, schema = _active_schema_context()
    if not (doc and schema):
        return
    if widget and hasattr(widget, "copy_current_page"):
        widget.copy_current_page()
        return
    current = get_active_page(doc, schema)
    if not current:
        return
    page = copy_page(doc, schema, page_no=current["no"], insert_after_no=current["no"])
    try:
        doc.recompute()
    except Exception:
        pass
    if widget and hasattr(widget, "refresh_pages"):
        widget.refresh_pages(select_page_no=(page or {}).get("no"))
        if page and hasattr(widget, "_load_designer_for_page"):
            widget._load_designer_for_page(int(page.get("no", 0) or 0))


def schema_delete_page():
    widget, doc, schema = _active_schema_context()
    if not (doc and schema):
        return
    if widget and hasattr(widget, "delete_current_page"):
        widget.delete_current_page()
        return
    current = get_active_page(doc, schema)
    if not current:
        return
    page = delete_page(doc, schema, page_no=current["no"])
    try:
        doc.recompute()
    except Exception:
        pass
    if widget and hasattr(widget, "refresh_pages"):
        widget.refresh_pages(select_page_no=(page or {}).get("no"))
        if page and hasattr(widget, "_load_designer_for_page"):
            widget._load_designer_for_page(int(page.get("no", 0) or 0))


def schema_rename_page():
    widget, doc, schema = _active_schema_context()
    if not (doc and schema):
        return
    if widget and hasattr(widget, "rename_current_page"):
        widget.rename_current_page()
        return
    current = get_active_page(doc, schema)
    if not current:
        return
    try:
        title, ok = QtWidgets.QInputDialog.getText(
            None,
            _tr("Seitentitel"),
            _tr("Name / Titel:"),
            text=current.get("title", ""),
        )
    except Exception:
        return
    if not ok:
        return
    page = set_page_title(doc, schema, current["no"], title)
    try:
        doc.recompute()
    except Exception:
        pass
    if widget and hasattr(widget, "refresh_pages"):
        widget.refresh_pages(select_page_no=(page or {}).get("no"))
        if page and hasattr(widget, "_load_designer_for_page"):
            widget._load_designer_for_page(int(page.get("no", 0) or 0))


def schema_open_settings_dialog():
    widget, doc, schema = _active_schema_context()
    if not (doc and schema):
        return
    if widget and hasattr(widget, "open_schema_settings_dialog"):
        widget.open_schema_settings_dialog()
        return
    values = dict(get_schema_global_variables(schema) or {})
    dlg = SchemaGlobalSettingsDialog(values, parent=widget)
    if not (dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()):
        return
    set_schema_global_variables(doc, schema, dlg.values())
    try:
        doc.recompute()
    except Exception:
        pass


def schema_open_company_settings_dialog():
    widget, doc, _schema = _active_schema_context()
    values = dict(get_company_default_variables() or {})
    dlg = CompanySettingsDialog(values, parent=widget or _main_window())
    if not (dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()):
        return
    set_company_default_variables(dlg.values())
    if doc:
        try:
            doc.recompute()
        except Exception:
            pass


def schema_open_grid_settings_dialog():
    widget, doc, schema = _active_schema_context()
    if not (doc and schema):
        return
    if widget and hasattr(widget, "open_schema_grid_settings_dialog"):
        widget.open_schema_grid_settings_dialog()
        return
    vis = dict(get_schema_visual_settings(doc, schema) or {})
    dlg = QtWidgets.QDialog(widget)
    dlg.setWindowTitle(_tr("Schema Grid Einstellungen"))
    dlg.resize(520, 360)
    lay = QtWidgets.QVBoxLayout(dlg)
    form = QtWidgets.QFormLayout()
    cb_on = QtWidgets.QCheckBox(_tr("Grid anzeigen"))
    cb_on.setChecked(bool(vis.get("grid_on", True)))
    form.addRow(cb_on)

    sp_cols = QtWidgets.QSpinBox()
    sp_cols.setRange(1, 50)
    sp_cols.setValue(int(vis.get("grid_cols", 10) or 10))
    form.addRow(_tr("Spalten"), sp_cols)
    sp_rows = QtWidgets.QSpinBox()
    sp_rows.setRange(1, 50)
    sp_rows.setValue(int(vis.get("grid_rows", 10) or 10))
    form.addRow(_tr("Zeilen"), sp_rows)

    sp_sub = QtWidgets.QSpinBox()
    sp_sub.setRange(1, 10)
    sp_sub.setValue(int(vis.get("grid_subdiv", 5) or 5))
    form.addRow(_tr("Unterteilung"), sp_sub)

    def _color_row(label_txt, current):
        row = QtWidgets.QHBoxLayout()
        ed = QtWidgets.QLineEdit(str(current or ""))
        btn = QtWidgets.QPushButton(_tr("Farbe"))
        def _pick():
            col = QtWidgets.QColorDialog.getColor(QtGui.QColor(ed.text() or "#000000"), dlg)
            if col.isValid():
                ed.setText(col.name())
        btn.clicked.connect(_pick)
        row.addWidget(ed, 1)
        row.addWidget(btn, 0)
        wrap = QtWidgets.QWidget()
        wrap.setLayout(row)
        form.addRow(label_txt, wrap)
        return ed

    ed_main_col = _color_row(_tr("Master Grid Farbe"), vis.get("grid_main_color", _SCHEMA_VISUAL_DEFAULTS["grid_main_color"]))
    ed_sub_col = _color_row(_tr("Subgrid Farbe"), vis.get("grid_sub_color", _SCHEMA_VISUAL_DEFAULTS["grid_sub_color"]))
    sp_main_w = QtWidgets.QDoubleSpinBox()
    sp_main_w.setRange(0.1, 6.0)
    sp_main_w.setSingleStep(0.1)
    sp_main_w.setValue(float(vis.get("grid_main_width", _SCHEMA_VISUAL_DEFAULTS["grid_main_width"]) or 1.0))
    form.addRow(_tr("Master Grid Dicke (px)"), sp_main_w)
    sp_sub_w = QtWidgets.QDoubleSpinBox()
    sp_sub_w.setRange(0.1, 6.0)
    sp_sub_w.setSingleStep(0.1)
    sp_sub_w.setValue(float(vis.get("grid_sub_width", _SCHEMA_VISUAL_DEFAULTS["grid_sub_width"]) or 0.5))
    form.addRow(_tr("Subgrid Dicke (px)"), sp_sub_w)

    lay.addLayout(form)
    buttons = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
    lay.addWidget(buttons)
    buttons.accepted.connect(dlg.accept)
    buttons.rejected.connect(dlg.reject)

    if not (dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()):
        return
    vis["grid_on"] = bool(cb_on.isChecked())
    vis["grid_cols"] = int(sp_cols.value())
    vis["grid_rows"] = int(sp_rows.value())
    vis["grid_subdiv"] = int(sp_sub.value())
    vis["grid_main_color"] = str(ed_main_col.text() or _SCHEMA_VISUAL_DEFAULTS["grid_main_color"])
    vis["grid_sub_color"] = str(ed_sub_col.text() or _SCHEMA_VISUAL_DEFAULTS["grid_sub_color"])
    vis["grid_main_width"] = float(sp_main_w.value())
    vis["grid_sub_width"] = float(sp_sub_w.value())
    try:
        set_schema_visual_settings(doc, schema, vis)
    except Exception:
        pass
    try:
        doc.recompute()
    except Exception:
        pass


def _active_designer_dialog():
    widget, _doc, _schema = _active_schema_context()
    if widget and hasattr(widget, "_designer"):
        return getattr(widget, "_designer", None)
    return None


def designer_open_template_selector():
    dlg = _active_designer_dialog()
    if not dlg:
        return
    try:
        dlg._open_template_from_db()
    except Exception:
        pass


def designer_insert_background_image():
    dlg = _active_designer_dialog()
    if not dlg:
        return
    try:
        dlg._pick_background_image()
    except Exception:
        pass


def designer_clear_background_image():
    dlg = _active_designer_dialog()
    if not dlg:
        return
    try:
        dlg._clear_background_image()
    except Exception:
        pass


def designer_import_reference_2d():
    dlg = _active_designer_dialog()
    if not dlg:
        return
    try:
        dlg._import_reference_2d()
    except Exception:
        pass


def designer_insert_image_tool():
    dlg = _active_designer_dialog()
    if not dlg:
        return
    try:
        dlg._set_shape_tool("image")
    except Exception:
        pass


def designer_insert_table_tool():
    dlg = _active_designer_dialog()
    if not dlg:
        return
    try:
        dlg._set_shape_tool("table")
    except Exception:
        pass


def designer_open_grid_settings():
    dlg = _active_designer_dialog()
    if not dlg:
        return
    try:
        dlg._open_grid_settings()
    except Exception:
        pass


def designer_open_workspace_settings():
    dlg = _active_designer_dialog()
    if not dlg:
        return
    try:
        dlg._open_workspace_settings()
    except Exception:
        pass


def designer_toggle_draw_toolbar():
    dlg = _active_designer_dialog()
    if not dlg:
        return
    try:
        panel = getattr(dlg, "topControls", None)
        if panel is None:
            return
        panel.setVisible(not panel.isVisible())
    except Exception:
        pass


def _notify_elplaner_rules():
    try:
        from sgk_library.elektro.ui.elplaner_main import refresh_elplaner_rules
        refresh_elplaner_rules(get_active_doc())
    except Exception:
        pass


class _SubWindowCloser(QtCore.QObject):
    def __init__(self, key, sub):
        super().__init__(sub)
        self._key = key
        sub.installEventFilter(self)

    def eventFilter(self, obj, ev):
        if ev.type() == QtCore.QEvent.Close:
            try:
                widget = obj.widget() if hasattr(obj, "widget") else None
            except Exception:
                widget = None
            if widget is not None and hasattr(widget, "confirm_close_if_dirty"):
                try:
                    if not bool(widget.confirm_close_if_dirty()):
                        ev.ignore()
                        return True
                except Exception:
                    pass
        if ev.type() in (QtCore.QEvent.Close, QtCore.QEvent.DeferredDelete, QtCore.QEvent.Destroy):
            _SCHEMA_VIEWS.pop(self._key, None)
            _notify_elplaner_rules()
        return False


class _TopLevelCloser(QtCore.QObject):
    def __init__(self, key, window):
        super().__init__(window)
        self._key = key
        window.installEventFilter(self)

    def eventFilter(self, obj, ev):
        if ev.type() == QtCore.QEvent.Close:
            if obj is not None and hasattr(obj, "confirm_close_if_dirty"):
                try:
                    if not bool(obj.confirm_close_if_dirty()):
                        ev.ignore()
                        return True
                except Exception:
                    pass
        if ev.type() in (QtCore.QEvent.Close, QtCore.QEvent.DeferredDelete, QtCore.QEvent.Destroy):
            _SCHEMA_VIEWS.pop(self._key, None)
            _notify_elplaner_rules()
        return False


class SchemaGraphicsView(QtWidgets.QGraphicsView):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setRenderHint(QtGui.QPainter.Antialiasing, True)
        self.setDragMode(QtWidgets.QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QtWidgets.QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QtWidgets.QGraphicsView.AnchorUnderMouse)
        self._panning = False
        self._pan_start = QtCore.QPoint()
        self._wheel_zoom = True
        self.on_scene_double_click = None
        self.on_scene_context_menu = None

    def setWheelZoomEnabled(self, on):
        self._wheel_zoom = bool(on)

    def wheelEvent(self, event):
        if self._wheel_zoom:
            step = event.angleDelta().y()
            factor = 1.15 if step > 0 else 1 / 1.15
            self.scale(factor, factor)
            event.accept()
            return
        super().wheelEvent(event)

    def mousePressEvent(self, event):
        if event.button() == QtCore.Qt.MiddleButton:
            self._panning = True
            self._pan_start = event.pos()
            self.setCursor(QtCore.Qt.ClosedHandCursor)
            event.accept()
            return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        if self._panning:
            delta = event.pos() - self._pan_start
            self._pan_start = event.pos()
            self.horizontalScrollBar().setValue(self.horizontalScrollBar().value() - delta.x())
            self.verticalScrollBar().setValue(self.verticalScrollBar().value() - delta.y())
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if self._panning and event.button() == QtCore.Qt.MiddleButton:
            self._panning = False
            self.setCursor(QtCore.Qt.ArrowCursor)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        if callable(self.on_scene_double_click):
            scene_pt = self.mapToScene(event.pos())
            try:
                if bool(self.on_scene_double_click(scene_pt)):
                    event.accept()
                    return
            except Exception:
                pass
        super().mouseDoubleClickEvent(event)

    def contextMenuEvent(self, event):
        if callable(self.on_scene_context_menu):
            scene_pt = self.mapToScene(event.pos())
            try:
                if bool(self.on_scene_context_menu(scene_pt, event.globalPos())):
                    event.accept()
                    return
            except Exception:
                pass
        super().contextMenuEvent(event)


class PageListWidget(QtWidgets.QListWidget):
    """List with drag-drop reorder callback."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.on_reordered = None
        self._drag_row = None

    def _order(self):
        out = []
        for i in range(self.count()):
            item = self.item(i)
            try:
                out.append(int(item.data(QtCore.Qt.UserRole) or 0))
            except Exception:
                pass
        return [n for n in out if n > 0]

    def dropEvent(self, event):
        before = self._order()
        try:
            event.setDropAction(QtCore.Qt.MoveAction)
        except Exception:
            pass
        if event.source() is self and self._drag_row is not None and self._drag_row >= 0:
            drop_row = self.indexAt(event.pos()).row()
            if drop_row < 0:
                drop_row = self.count() - 1
            drag_row = int(self._drag_row)
            if drop_row != drag_row:
                item = self.item(drag_row)
                widget = self.itemWidget(item) if item else None
                if item is not None:
                    if widget is not None:
                        try:
                            self.removeItemWidget(item)
                        except Exception:
                            pass
                    item = self.takeItem(drag_row)
                    if drop_row > drag_row:
                        drop_row -= 1
                    self.insertItem(drop_row, item)
                    if widget is not None:
                        try:
                            self.setItemWidget(item, widget)
                        except Exception:
                            pass
                    try:
                        self.setCurrentRow(drop_row)
                    except Exception:
                        pass
            try:
                event.accept()
            except Exception:
                pass
        else:
            super().dropEvent(event)
        self._drag_row = None
        after = self._order()
        if before != after and callable(self.on_reordered):
            self.on_reordered(after)

    def dragEnterEvent(self, event):
        try:
            event.setDropAction(QtCore.Qt.MoveAction)
        except Exception:
            pass
        super().dragEnterEvent(event)

    def dragMoveEvent(self, event):
        try:
            event.setDropAction(QtCore.Qt.MoveAction)
        except Exception:
            pass
        super().dragMoveEvent(event)

    def startDrag(self, supportedActions):
        try:
            self._drag_row = self.currentRow()
            supportedActions = QtCore.Qt.MoveAction
        except Exception:
            pass
        super().startDrag(supportedActions)


class TemplateVariablesDialog(QtWidgets.QDialog):
    def __init__(self, variables, detached=False, parent=None):
        super().__init__(parent)
        self.setWindowTitle(_tr("Template Variablen"))
        self.resize(520, 420)

        root = QtWidgets.QVBoxLayout(self)
        self.chkDetached = QtWidgets.QCheckBox(_tr("Von Master entkoppeln (seite-spezifisch)"))
        self.chkDetached.setChecked(bool(detached))
        root.addWidget(self.chkDetached)

        self.tbl = QtWidgets.QTableWidget(0, 2, self)
        self.tbl.setHorizontalHeaderLabels([_tr("Variable"), _tr("Wert")])
        self.tbl.horizontalHeader().setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeToContents)
        self.tbl.horizontalHeader().setSectionResizeMode(1, QtWidgets.QHeaderView.Stretch)
        root.addWidget(self.tbl, 1)

        btns = QtWidgets.QHBoxLayout()
        btns.addStretch(1)
        self.btnOk = QtWidgets.QPushButton(_tr("Speichern"))
        self.btnCancel = QtWidgets.QPushButton(_tr("Abbrechen"))
        btns.addWidget(self.btnOk)
        btns.addWidget(self.btnCancel)
        root.addLayout(btns)

        self.btnOk.clicked.connect(self.accept)
        self.btnCancel.clicked.connect(self.reject)

        self._set_variables(variables or {})

    def _set_variables(self, values):
        keys = sorted(values.keys())
        self.tbl.setRowCount(len(keys))
        for row, key in enumerate(keys):
            k_item = QtWidgets.QTableWidgetItem(str(key))
            k_item.setFlags((k_item.flags() or QtCore.Qt.ItemIsEnabled) & ~QtCore.Qt.ItemIsEditable)
            self.tbl.setItem(row, 0, k_item)
            self.tbl.setItem(row, 1, QtWidgets.QTableWidgetItem(str(values.get(key, ""))))

    def values(self):
        out = {}
        for row in range(self.tbl.rowCount()):
            k_item = self.tbl.item(row, 0)
            v_item = self.tbl.item(row, 1)
            key = (k_item.text() if k_item else "").strip()
            if not key:
                continue
            out[key] = (v_item.text() if v_item else "")
        return {"detached": bool(self.chkDetached.isChecked()), "values": out}


class CompanySettingsDialog(QtWidgets.QDialog):
    def __init__(self, values, parent=None):
        super().__init__(parent)
        self.setWindowTitle(_tr("Unternehmensdaten"))
        self.resize(640, 420)
        self._rows = []

        root = QtWidgets.QVBoxLayout(self)
        info = QtWidgets.QLabel(
            _tr(
                "Diese Werte werden als Standard-Variablen genutzt, wenn im Schema keine Werte gesetzt sind."
            )
        )
        info.setWordWrap(True)
        root.addWidget(info)

        self.tbl = QtWidgets.QTableWidget(0, 2, self)
        self.tbl.setHorizontalHeaderLabels([_tr("Variable"), _tr("Wert")])
        self.tbl.horizontalHeader().setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeToContents)
        self.tbl.horizontalHeader().setSectionResizeMode(1, QtWidgets.QHeaderView.Stretch)
        self.tbl.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.tbl.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.tbl.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        root.addWidget(self.tbl, 1)

        btn_row = QtWidgets.QHBoxLayout()
        self.btnAdd = QtWidgets.QPushButton(_tr("+ Variable"))
        self.btnEdit = QtWidgets.QPushButton(_tr("Edit"))
        self.btnDel = QtWidgets.QPushButton(_tr("- Variable"))
        btn_row.addWidget(self.btnAdd)
        btn_row.addWidget(self.btnEdit)
        btn_row.addWidget(self.btnDel)
        btn_row.addStretch(1)
        root.addLayout(btn_row)

        btns = QtWidgets.QHBoxLayout()
        btns.addStretch(1)
        self.btnOk = QtWidgets.QPushButton(_tr("Speichern"))
        self.btnCancel = QtWidgets.QPushButton(_tr("Abbrechen"))
        btns.addWidget(self.btnOk)
        btns.addWidget(self.btnCancel)
        root.addLayout(btns)

        for key in sorted((values or {}).keys()):
            self._rows.append({"var_name": str(key), "value": str(values.get(key, "") or "")})
        self._refresh_table()

        self.btnAdd.clicked.connect(self._on_add)
        self.btnEdit.clicked.connect(self._on_edit)
        self.btnDel.clicked.connect(self._on_delete)
        self.btnOk.clicked.connect(self.accept)
        self.btnCancel.clicked.connect(self.reject)
        self.tbl.itemDoubleClicked.connect(lambda _item: self._on_edit())

    def _refresh_table(self, keep_row=None):
        self.tbl.setRowCount(len(self._rows))
        for row, item in enumerate(self._rows):
            self.tbl.setItem(row, 0, QtWidgets.QTableWidgetItem(str(item.get("var_name", "") or "")))
            self.tbl.setItem(row, 1, QtWidgets.QTableWidgetItem(str(item.get("value", "") or "")))
        if not self._rows:
            return
        if keep_row is None:
            keep_row = self.tbl.currentRow()
        keep_row = max(0, min(int(keep_row if keep_row is not None else 0), len(self._rows) - 1))
        self.tbl.selectRow(keep_row)

    def _selected_idx(self):
        row = int(self.tbl.currentRow())
        if row < 0 or row >= len(self._rows):
            return None
        return row

    def _show_edit_dialog(self, row=None):
        base = {}
        if row is not None and 0 <= int(row) < len(self._rows):
            base = dict(self._rows[int(row)] or {})
        dlg = QtWidgets.QDialog(self)
        dlg.setWindowTitle(_tr("Unternehmensvariable"))
        lay = QtWidgets.QVBoxLayout(dlg)
        form = QtWidgets.QFormLayout()
        ed_var = QtWidgets.QLineEdit(str(base.get("var_name", "") or ""))
        ed_val = QtWidgets.QLineEdit(str(base.get("value", "") or ""))
        form.addRow(_tr("Variable"), ed_var)
        form.addRow(_tr("Wert"), ed_val)
        lay.addLayout(form)
        btns = QtWidgets.QHBoxLayout()
        btns.addStretch(1)
        b_ok = QtWidgets.QPushButton(_tr("OK"))
        b_cancel = QtWidgets.QPushButton(_tr("Abbrechen"))
        btns.addWidget(b_ok)
        btns.addWidget(b_cancel)
        lay.addLayout(btns)
        b_ok.clicked.connect(dlg.accept)
        b_cancel.clicked.connect(dlg.reject)
        if not (dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()):
            return None
        var_name = str(ed_var.text() or "").strip()
        if not var_name:
            QtWidgets.QMessageBox.warning(self, _tr("Unternehmensdaten"), _tr("Variablenname fehlt."))
            return None
        for idx, item in enumerate(self._rows):
            if row is not None and idx == int(row):
                continue
            if str(item.get("var_name", "") or "").strip() == var_name:
                QtWidgets.QMessageBox.warning(
                    self,
                    _tr("Unternehmensdaten"),
                    _tr("Variablenname '{name}' ist bereits vorhanden.").format(name=var_name),
                )
                return None
        return {"var_name": var_name, "value": str(ed_val.text() or "")}

    def _on_add(self):
        row = self._show_edit_dialog(row=None)
        if not row:
            return
        self._rows.append(row)
        self._refresh_table(keep_row=len(self._rows) - 1)

    def _on_edit(self):
        idx = self._selected_idx()
        if idx is None:
            QtWidgets.QMessageBox.warning(self, _tr("Unternehmensdaten"), _tr("Bitte zuerst eine Variable markieren."))
            return
        row = self._show_edit_dialog(row=idx)
        if not row:
            return
        self._rows[idx] = row
        self._refresh_table(keep_row=idx)

    def _on_delete(self):
        idx = self._selected_idx()
        if idx is None:
            QtWidgets.QMessageBox.warning(self, _tr("Unternehmensdaten"), _tr("Bitte zuerst eine Variable markieren."))
            return
        del self._rows[idx]
        self._refresh_table(keep_row=max(0, idx - 1))

    def values(self):
        out = {}
        for row in self._rows:
            key = str(row.get("var_name", "") or "").strip()
            if not key:
                continue
            out[key] = str(row.get("value", "") or "")
        return out


class SchemaGlobalSettingsDialog(QtWidgets.QDialog):
    FIELDS = [
        ("projekt_name", "Projekt Name"),
        ("anlage", "Anlage"),
        ("schema_nr", "Schema Nr."),
        ("eigentuemer", "Eigentumer"),
        ("bauherr", "Bauherr"),
        ("strasse", "Strasse"),
        ("plz", "PLZ"),
        ("ort", "Ort"),
        ("standort_anlage", "Standort der Anlage"),
        ("revision_nr", "Revisions Nr."),
        ("revision_datum", "Revisions Datum"),
        ("gezeichnet_von", "Gezeichnet von"),
        ("datum", "Datum"),
    ]

    def __init__(self, values, parent=None):
        super().__init__(parent)
        self.setWindowTitle(_tr("Schema Einstellungen"))
        self.resize(720, 640)
        self._edits = {}
        self._fixed_keys = {key for key, _label in self.FIELDS}
        self._custom_rows = []
        self._var_labels = {}
        src = dict(values or {})
        labels = src.get("__sgk_var_labels", {})
        if isinstance(labels, dict):
            for k, v in labels.items():
                key = str(k or "").strip()
                if key:
                    self._var_labels[key] = str(v or "").strip()

        root = QtWidgets.QVBoxLayout(self)
        form_box = QtWidgets.QGroupBox(_tr("Basisfelder"), self)
        form = QtWidgets.QFormLayout(form_box)
        for key, label in self.FIELDS:
            edit = QtWidgets.QLineEdit(str(src.get(key, "") or ""))
            self._edits[key] = edit
            form.addRow(_tr(label), edit)
        root.addWidget(form_box, 0)

        info = QtWidgets.QLabel(_tr("Diese Werte stehen als globale Template-Variablen zur Verfuegung."))
        info.setWordWrap(True)
        root.addWidget(info)

        custom_box = QtWidgets.QGroupBox(_tr("Erweiterte Felder"), self)
        custom_l = QtWidgets.QVBoxLayout(custom_box)
        self.tblCustom = QtWidgets.QTableWidget(0, 3, custom_box)
        self.tblCustom.setHorizontalHeaderLabels([_tr("Feldname"), _tr("Variablenname"), _tr("Wert")])
        self.tblCustom.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.tblCustom.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.tblCustom.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.tblCustom.horizontalHeader().setStretchLastSection(True)
        custom_l.addWidget(self.tblCustom, 1)
        row_btn = QtWidgets.QHBoxLayout()
        self.btnAddVar = QtWidgets.QPushButton(_tr("+ Feld"))
        self.btnEditVar = QtWidgets.QPushButton(_tr("Edit"))
        self.btnDelVar = QtWidgets.QPushButton(_tr("- Feld"))
        self.btnVarList = QtWidgets.QPushButton(_tr("Variablenliste"))
        row_btn.addWidget(self.btnAddVar)
        row_btn.addWidget(self.btnEditVar)
        row_btn.addWidget(self.btnDelVar)
        row_btn.addStretch(1)
        row_btn.addWidget(self.btnVarList)
        custom_l.addLayout(row_btn)
        root.addWidget(custom_box, 1)

        btns = QtWidgets.QHBoxLayout()
        btns.addStretch(1)
        self.btnOk = QtWidgets.QPushButton(_tr("Speichern"))
        self.btnCancel = QtWidgets.QPushButton(_tr("Abbrechen"))
        btns.addWidget(self.btnOk)
        btns.addWidget(self.btnCancel)
        root.addLayout(btns)

        for key, val in src.items():
            k = str(key or "").strip()
            if not k or k in self._fixed_keys or k.startswith("__"):
                continue
            self._custom_rows.append(
                {
                    "field_name": str(self._var_labels.get(k, k) or k),
                    "var_name": k,
                    "value": str(val or ""),
                }
            )
        self._refresh_custom_table()

        self.btnAddVar.clicked.connect(self._on_add_custom)
        self.btnEditVar.clicked.connect(self._on_edit_custom)
        self.btnDelVar.clicked.connect(self._on_delete_custom)
        self.btnVarList.clicked.connect(self._on_show_variable_list)
        self.tblCustom.itemDoubleClicked.connect(lambda _item: self._on_edit_custom())
        self.btnOk.clicked.connect(self.accept)
        self.btnCancel.clicked.connect(self.reject)

    def _refresh_custom_table(self, keep_row=None):
        row_count = len(self._custom_rows)
        self.tblCustom.setRowCount(row_count)
        for row, item in enumerate(self._custom_rows):
            self.tblCustom.setItem(row, 0, QtWidgets.QTableWidgetItem(str(item.get("field_name", "") or "")))
            self.tblCustom.setItem(row, 1, QtWidgets.QTableWidgetItem(str(item.get("var_name", "") or "")))
            self.tblCustom.setItem(row, 2, QtWidgets.QTableWidgetItem(str(item.get("value", "") or "")))
        if row_count <= 0:
            return
        if keep_row is None:
            keep_row = self.tblCustom.currentRow()
        keep_row = max(0, min(int(keep_row if keep_row is not None else 0), row_count - 1))
        self.tblCustom.selectRow(keep_row)

    def _selected_custom_idx(self):
        row = int(self.tblCustom.currentRow())
        if row < 0 or row >= len(self._custom_rows):
            return None
        return row

    def _normalize_var_name(self, raw):
        s = str(raw or "").strip().lower()
        if not s:
            return ""
        out = []
        last_under = False
        for ch in s:
            if ch.isalnum():
                out.append(ch)
                last_under = False
            else:
                if not last_under:
                    out.append("_")
                    last_under = True
        name = "".join(out).strip("_")
        return name

    def _show_custom_edit_dialog(self, row=None):
        base = {}
        if row is not None and 0 <= int(row) < len(self._custom_rows):
            base = dict(self._custom_rows[int(row)] or {})
        dlg = QtWidgets.QDialog(self)
        dlg.setWindowTitle(_tr("Globales Feld"))
        lay = QtWidgets.QVBoxLayout(dlg)
        form = QtWidgets.QFormLayout()
        ed_field = QtWidgets.QLineEdit(str(base.get("field_name", "") or ""))
        ed_var = QtWidgets.QLineEdit(str(base.get("var_name", "") or ""))
        ed_val = QtWidgets.QLineEdit(str(base.get("value", "") or ""))
        form.addRow(_tr("Feldname"), ed_field)
        form.addRow(_tr("Variablenname"), ed_var)
        form.addRow(_tr("Wert"), ed_val)
        lay.addLayout(form)
        btns = QtWidgets.QHBoxLayout()
        btns.addStretch(1)
        b_ok = QtWidgets.QPushButton(_tr("OK"))
        b_cancel = QtWidgets.QPushButton(_tr("Abbrechen"))
        btns.addWidget(b_ok)
        btns.addWidget(b_cancel)
        lay.addLayout(btns)
        b_ok.clicked.connect(dlg.accept)
        b_cancel.clicked.connect(dlg.reject)
        if not (dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()):
            return None
        field_name = str(ed_field.text() or "").strip()
        var_name = self._normalize_var_name(ed_var.text())
        value = str(ed_val.text() or "")
        if not var_name:
            QtWidgets.QMessageBox.warning(self, _tr("Schema Einstellungen"), _tr("Variablenname fehlt."))
            return None
        if var_name in self._fixed_keys:
            QtWidgets.QMessageBox.warning(
                self,
                _tr("Schema Einstellungen"),
                _tr("Variablenname '{name}' ist bereits als Basisfeld vergeben.").format(name=var_name),
            )
            return None
        for idx, it in enumerate(self._custom_rows):
            if row is not None and idx == int(row):
                continue
            if str(it.get("var_name", "") or "") == var_name:
                QtWidgets.QMessageBox.warning(
                    self,
                    _tr("Schema Einstellungen"),
                    _tr("Variablenname '{name}' ist bereits vorhanden.").format(name=var_name),
                )
                return None
        if not field_name:
            field_name = var_name
        return {"field_name": field_name, "var_name": var_name, "value": value}

    def _on_add_custom(self):
        row = self._show_custom_edit_dialog(row=None)
        if not row:
            return
        self._custom_rows.append(row)
        self._refresh_custom_table(keep_row=len(self._custom_rows) - 1)

    def _on_edit_custom(self):
        idx = self._selected_custom_idx()
        if idx is None:
            QtWidgets.QMessageBox.warning(self, _tr("Schema Einstellungen"), _tr("Bitte zuerst ein Feld markieren."))
            return
        row = self._show_custom_edit_dialog(row=idx)
        if not row:
            return
        self._custom_rows[idx] = row
        self._refresh_custom_table(keep_row=idx)

    def _on_delete_custom(self):
        idx = self._selected_custom_idx()
        if idx is None:
            QtWidgets.QMessageBox.warning(self, _tr("Schema Einstellungen"), _tr("Bitte zuerst ein Feld markieren."))
            return
        del self._custom_rows[idx]
        self._refresh_custom_table(keep_row=max(0, idx - 1))

    def _all_variable_entries(self):
        out = []
        for key, label in self.FIELDS:
            out.append(
                {
                    "field_name": str(_tr(label) or label),
                    "var_name": str(key),
                    "value": str(self._edits[key].text() or ""),
                }
            )
        for row in self._custom_rows:
            out.append(
                {
                    "field_name": str(row.get("field_name", "") or ""),
                    "var_name": str(row.get("var_name", "") or ""),
                    "value": str(row.get("value", "") or ""),
                }
            )
        out.sort(key=lambda x: str(x.get("var_name", "") or ""))
        return out

    def _on_show_variable_list(self):
        rows = self._all_variable_entries()
        dlg = QtWidgets.QDialog(self)
        dlg.setWindowTitle(_tr("Alle Variablen"))
        dlg.resize(620, 420)
        lay = QtWidgets.QVBoxLayout(dlg)
        tbl = QtWidgets.QTableWidget(len(rows), 3, dlg)
        tbl.setHorizontalHeaderLabels([_tr("Feldname"), _tr("Variablenname"), _tr("Wert")])
        tbl.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        tbl.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        tbl.horizontalHeader().setStretchLastSection(True)
        for i, row in enumerate(rows):
            tbl.setItem(i, 0, QtWidgets.QTableWidgetItem(str(row.get("field_name", "") or "")))
            tbl.setItem(i, 1, QtWidgets.QTableWidgetItem(str(row.get("var_name", "") or "")))
            tbl.setItem(i, 2, QtWidgets.QTableWidgetItem(str(row.get("value", "") or "")))
        lay.addWidget(tbl, 1)
        btn = QtWidgets.QPushButton(_tr("Schliessen"))
        btn.clicked.connect(dlg.accept)
        row_btn = QtWidgets.QHBoxLayout()
        row_btn.addStretch(1)
        row_btn.addWidget(btn)
        lay.addLayout(row_btn)
        dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()

    def values(self):
        out = {}
        for key, _label in self.FIELDS:
            out[key] = str(self._edits[key].text() or "").strip()
        labels = {}
        for row in self._custom_rows:
            var_name = str(row.get("var_name", "") or "").strip()
            if not var_name:
                continue
            out[var_name] = str(row.get("value", "") or "")
            field_name = str(row.get("field_name", "") or "").strip()
            if field_name:
                labels[var_name] = field_name
        if labels:
            out["__sgk_var_labels"] = labels
        return out


class SchemaMDIWidget(QtWidgets.QWidget):
    def __init__(self, doc, schema, on_page_changed=None, parent=None):
        super().__init__(parent)
        self.doc = doc
        self.schema = schema
        self._on_page_changed = on_page_changed
        self._current_page = None
        self._updating_list = False
        self._updating_page_settings = False
        self._template_zone_rect = None
        self._template_cache = {}
        self._schema_visual_settings = self._load_schema_visual_settings()
        self._page_rect = None
        self._designer_view_state = None

        self.scene = QtWidgets.QGraphicsScene(self)
        self.view = SchemaGraphicsView(self)
        self.view.setScene(self.scene)
        self.view.on_scene_double_click = self._on_scene_double_click
        self.view.on_scene_context_menu = self._on_scene_context_menu

        # Left page manager
        self.pageList = PageListWidget(self)
        self.pageList.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.pageList.setUniformItemSizes(True)
        self.pageList.setDragEnabled(True)
        self.pageList.setAcceptDrops(True)
        self.pageList.setDropIndicatorShown(True)
        self.pageList.setDefaultDropAction(QtCore.Qt.MoveAction)
        self.pageList.setDragDropMode(QtWidgets.QAbstractItemView.InternalMove)
        self.pageList.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        self.pageList.setStyleSheet(
            "QListWidget::item { border: 1px solid #9aa3af; border-radius: 4px; margin: 2px; padding: 6px; }"
            "QListWidget::item:selected { background: #dbeafe; border: 1px solid #3b82f6; }"
        )

        self.btnPgAdd = QtWidgets.QToolButton(self)
        self.btnPgAdd.setText("+")
        self.btnPgInsert = QtWidgets.QToolButton(self)
        self.btnPgInsert.setText("Einf")
        self.btnPgCopy = QtWidgets.QToolButton(self)
        self.btnPgCopy.setText("Kop")
        self.btnPgDelete = QtWidgets.QToolButton(self)
        self.btnPgDelete.setText("-")
        self.btnPgRename = QtWidgets.QToolButton(self)
        self.btnPgRename.setText("Name")
        self.btnPgUp = QtWidgets.QToolButton(self)
        self.btnPgUp.setText("^")
        self.btnPgDown = QtWidgets.QToolButton(self)
        self.btnPgDown.setText("v")
        self.btnPgMove = QtWidgets.QToolButton(self)
        self.btnPgMove.setText("Move")

        left = QtWidgets.QWidget(self)
        left_l = QtWidgets.QVBoxLayout(left)
        left_l.setContentsMargins(4, 4, 4, 4)
        left_l.setSpacing(4)
        left_l.addWidget(QtWidgets.QLabel(_tr("Seiten")))
        left_l.addWidget(self.pageList, 1)

        row1 = QtWidgets.QHBoxLayout()
        row1.setContentsMargins(0, 0, 0, 0)
        for btn in (self.btnPgAdd, self.btnPgInsert, self.btnPgDelete):
            row1.addWidget(btn)
        left_l.addLayout(row1)

        row2 = QtWidgets.QHBoxLayout()
        row2.setContentsMargins(0, 0, 0, 0)
        for btn in (self.btnPgRename, self.btnPgUp, self.btnPgDown, self.btnPgMove):
            row2.addWidget(btn)
        left_l.addLayout(row2)

        # Right view area
        self.tb = QtWidgets.QToolBar(self)
        self.tb.setIconSize(QtCore.QSize(24, 24))

        self.actFirst = self.tb.addAction("<<")
        self.actPrev = self.tb.addAction("<")
        self.actNext = self.tb.addAction(">")
        self.actLast = self.tb.addAction(">>")
        self.tb.addSeparator()
        self.actAdd = self.tb.addAction(_icon("sgk_page_add.svg"), "+")
        self.actInsert = self.tb.addAction(_icon("sgk_page_insert.svg"), _tr("Einf"))
        self.actDelete = self.tb.addAction(_icon("sgk_page_del.svg"), "-")
        self.actTemplate = self.tb.addAction(_icon("sgk_template_assign.svg"), _tr("Template Auswahl"))
        self.actTemplateEdit = self.tb.addAction(_icon("sgk_template_edit.svg"), _tr("Template Edit"))
        self.actTemplateClear = self.tb.addAction(_icon("sgk_template_remove.svg"), _tr("Template-"))
        self.actSchemaSettings = self.tb.addAction(
            _icon("sgk_schema_settings.svg"),
            _tr("Schema Einstellungen"),
        )
        self.actCompanySettings = self.tb.addAction(_tr("Unternehmen"))
        self.actGridSettings = self.tb.addAction(_tr("Grid"))
        self.tb.addSeparator()

        self.tb.addWidget(QtWidgets.QLabel(_tr("Format")))
        self.cbFormat = QtWidgets.QComboBox(self.tb)
        self.cbFormat.addItems(_FORMAT_KEYS)
        self.tb.addWidget(self.cbFormat)
        self.tb.addWidget(QtWidgets.QLabel(_tr("Orient")))
        self.cbOrientation = QtWidgets.QComboBox(self.tb)
        self.cbOrientation.setIconSize(QtCore.QSize(20, 20))
        self.cbOrientation.setMinimumWidth(64)
        self.cbOrientation.addItem(QtGui.QIcon(_icon_path("sgk_orientation_portrait.svg")), "")
        self.cbOrientation.setItemData(0, "portrait", QtCore.Qt.UserRole)
        self.cbOrientation.setItemData(0, "Portrait", QtCore.Qt.ToolTipRole)
        self.cbOrientation.addItem(QtGui.QIcon(_icon_path("sgk_orientation_landscape.svg")), "")
        self.cbOrientation.setItemData(1, "landscape", QtCore.Qt.UserRole)
        self.cbOrientation.setItemData(1, "Landscape", QtCore.Qt.ToolTipRole)
        self.tb.addWidget(self.cbOrientation)
        self.tb.addSeparator()

        self.lbPage = QtWidgets.QLabel("Page ---")
        self.tb.addWidget(self.lbPage)
        self.lbTemplate = QtWidgets.QLabel(_tr("Template: -"))
        self.tb.addWidget(self.lbTemplate)
        self.tb.addSeparator()
        self.actZoomIn = self.tb.addAction(_tr("Zoom+"))
        self.actZoomOut = self.tb.addAction(_tr("Zoom-"))
        self.actFit = self.tb.addAction(_tr("Fit"))
        self.actOne = self.tb.addAction("1:1")
        self.tb.addSeparator()

        self.chkWheel = QtWidgets.QToolButton(self)
        self.chkWheel.setText(_tr("Wheel"))
        self.chkWheel.setCheckable(True)
        self.chkWheel.setChecked(True)
        self.tb.addWidget(self.chkWheel)

        self.lbContrast = QtWidgets.QLabel(_tr("Kontrast"))
        self.slContrast = QtWidgets.QSlider(QtCore.Qt.Horizontal, self)
        self.slContrast.setRange(50, 500)
        try:
            default_contrast = int(self._schema_visual_settings.get("grid_contrast", 100) or 100)
        except Exception:
            default_contrast = 100
        self.slContrast.setValue(max(50, min(500, default_contrast)))
        self.slContrast.setFixedWidth(140)
        self.tb.addWidget(self.lbContrast)
        self.tb.addWidget(self.slContrast)

        self.tbEdit = QtWidgets.QToolBar(self)
        self.tbEdit.setIconSize(QtCore.QSize(24, 24))
        self.tbEdit.addWidget(QtWidgets.QLabel(_tr("Seite:")))
        self.actEditInsert = self.tbEdit.addAction(_icon("sgk_page_insert.svg"), _tr("Einf"))
        self.actEditCopy = self.tbEdit.addAction(_icon("sgk_page_copy.svg"), _tr("Kop"))
        self.actEditDelete = self.tbEdit.addAction(_icon("sgk_page_del.svg"), "-")
        self.actEditRename = self.tbEdit.addAction(_icon("sgk_page_rename.svg"), _tr("Titel"))
        self.actEditUp = self.tbEdit.addAction("^")
        self.actEditDown = self.tbEdit.addAction("v")
        self.tbEdit.addSeparator()
        self.actEditSample = self.tbEdit.addAction(_icon("sgk_schema_edit_sample.svg"), _tr("Sample"))
        self.tbEdit.setVisible(False)

        right = QtWidgets.QWidget(self)
        right_l = QtWidgets.QVBoxLayout(right)
        right_l.setContentsMargins(0, 0, 0, 0)
        right_l.setSpacing(0)
        right_l.addWidget(self.tb, 0)
        right_l.addWidget(self.tbEdit, 0)
        right_l.addWidget(self.view, 1)

        splitter = QtWidgets.QSplitter(QtCore.Qt.Horizontal, self)
        splitter.addWidget(left)
        splitter.addWidget(right)
        splitter.setStretchFactor(0, 0)
        splitter.setStretchFactor(1, 1)
        left.setMaximumWidth(240)
        splitter.setSizes([210, 980])

        lay = QtWidgets.QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        lay.setSpacing(0)
        lay.addWidget(splitter, 1)

        # Wiring
        self.actFirst.triggered.connect(self.goto_first_page)
        self.actPrev.triggered.connect(self.goto_prev_page)
        self.actNext.triggered.connect(self.goto_next_page)
        self.actLast.triggered.connect(self.goto_last_page)
        self.actAdd.triggered.connect(self.add_page_end)
        self.actInsert.triggered.connect(self.insert_page_after_current)
        self.actDelete.triggered.connect(self.delete_current_page)
        self.actTemplate.triggered.connect(self.open_template_selector)
        self.actTemplateEdit.triggered.connect(self._edit_current_template_design)
        self.actTemplateClear.triggered.connect(self.remove_template_assignment_prompt)
        self.actSchemaSettings.triggered.connect(self.open_schema_settings_dialog)
        self.actCompanySettings.triggered.connect(schema_open_company_settings_dialog)
        self.actGridSettings.triggered.connect(self.open_schema_grid_settings_dialog)
        self.actZoomIn.triggered.connect(lambda: self._zoom(1.15))
        self.actZoomOut.triggered.connect(lambda: self._zoom(1 / 1.15))
        self.actFit.triggered.connect(self.zoom_fit)
        self.actOne.triggered.connect(self.zoom_1_1)
        self.chkWheel.toggled.connect(self.view.setWheelZoomEnabled)
        self.slContrast.valueChanged.connect(self._on_grid_contrast_changed)

        self.btnPgAdd.clicked.connect(self.add_page_end)
        self.btnPgInsert.clicked.connect(self.insert_page_after_current)
        self.btnPgDelete.clicked.connect(self.delete_current_page)
        self.btnPgRename.clicked.connect(self.rename_current_page)
        self.btnPgUp.clicked.connect(self.move_current_up)
        self.btnPgDown.clicked.connect(self.move_current_down)
        self.btnPgMove.clicked.connect(self.move_current_to)
        self.actEditInsert.triggered.connect(self.insert_page_after_current)
        self.actEditCopy.triggered.connect(self.copy_current_page)
        self.actEditDelete.triggered.connect(self.delete_current_page)
        self.actEditRename.triggered.connect(self.rename_current_page)
        self.actEditUp.triggered.connect(self.move_current_up)
        self.actEditDown.triggered.connect(self.move_current_down)
        self.actEditSample.triggered.connect(self._on_edit_sample_clicked)
        self.pageList.itemSelectionChanged.connect(self._on_page_list_selected)
        self.pageList.itemDoubleClicked.connect(lambda _item: self.rename_current_page())
        self.pageList.customContextMenuRequested.connect(self._on_page_context_menu)
        self.pageList.on_reordered = self._on_page_list_reordered

        self.cbFormat.currentTextChanged.connect(self._on_page_settings_changed)
        self.cbOrientation.currentIndexChanged.connect(self._on_page_settings_changed)

    def _load_schema_visual_settings(self):
        base = dict(_SCHEMA_VISUAL_DEFAULTS)
        raw = {}
        try:
            raw = get_schema_visual_settings(self.doc, self.schema) or {}
        except Exception:
            raw = {}
        if isinstance(raw, dict):
            base.update(raw)
        if not raw:
            try:
                set_schema_visual_settings(self.doc, self.schema, base)
            except Exception:
                pass
        return base

    def _save_schema_visual_settings(self):
        try:
            set_schema_visual_settings(self.doc, self.schema, dict(self._schema_visual_settings or {}))
        except Exception:
            pass

    def _apply_grid_contrast(self, color, factor):
        col = QtGui.QColor(color)
        if not col.isValid():
            col = QtGui.QColor("#9fb3c8")
        try:
            f = float(factor)
        except Exception:
            f = 1.0
        f = max(0.1, min(5.0, f))
        if f >= 1.0:
            scale = 1.0 / f
            col.setRed(int(round(max(0, min(255, col.red() * scale)))))
            col.setGreen(int(round(max(0, min(255, col.green() * scale)))))
            col.setBlue(int(round(max(0, min(255, col.blue() * scale)))))
        else:
            lift = 1.0 - f
            col.setRed(int(round(max(0, min(255, col.red() + (255 - col.red()) * lift)))))
            col.setGreen(int(round(max(0, min(255, col.green() + (255 - col.green()) * lift)))))
            col.setBlue(int(round(max(0, min(255, col.blue() + (255 - col.blue()) * lift)))))
        col.setAlpha(255)
        return col

    def _apply_frame_settings(self, vis, editor):
        if not isinstance(editor, dict):
            return

        def _f(key):
            if key not in editor:
                return None
            try:
                return float(editor.get(key))
            except Exception:
                return None

        def _i(key):
            if key not in editor:
                return None
            try:
                return int(editor.get(key))
            except Exception:
                return None

        ml = _f("frame_margin_left")
        mr = _f("frame_margin_right")
        mt = _f("frame_margin_top")
        mb = _f("frame_margin_bottom")
        if ml is not None:
            vis["margin_left"] = max(0.0, min(200.0, ml))
        if mr is not None:
            vis["margin_right"] = max(0.0, min(200.0, mr))
        if mt is not None:
            vis["margin_top"] = max(0.0, min(200.0, mt))
        if mb is not None:
            vis["margin_bottom"] = max(0.0, min(200.0, mb))

        bt = _f("frame_band_top")
        br = _f("frame_band_right")
        bl = _f("frame_band_left")
        bb = _f("frame_band_bottom")
        if bt is not None:
            bt = max(0.0, min(200.0, bt))
            vis["band_top"] = bt
            vis["band_top_on"] = bool(bt > 0.0)
        if br is not None:
            br = max(0.0, min(200.0, br))
            vis["band_right"] = br
            vis["band_right_on"] = bool(br > 0.0)
        if bl is not None:
            bl = max(0.0, min(200.0, bl))
            vis["band_left"] = bl
            vis["band_left_on"] = bool(bl > 0.0)
        if bb is not None:
            bb = max(0.0, min(200.0, bb))
            vis["band_bottom"] = bb
            vis["band_bottom_on"] = bool(bb > 0.0)

        line_px = _f("frame_line_px")
        if line_px is not None:
            vis["frame_width"] = max(0.1, min(12.0, line_px))

        cols = _i("frame_cols")
        rows = _i("frame_rows")
        if cols is not None:
            vis["frame_cols"] = max(0, min(100, cols))
        if rows is not None:
            vis["frame_rows"] = max(0, min(100, rows))

        if "frame_letter_max_x" in editor:
            try:
                vis["frame_letter_max_x"] = bool(int(editor.get("frame_letter_max_x") or 0))
            except Exception:
                vis["frame_letter_max_x"] = False
        if "frame_letter_manual" in editor:
            try:
                vis["frame_letter_manual"] = bool(int(editor.get("frame_letter_manual") or 0))
            except Exception:
                vis["frame_letter_manual"] = False
        if "frame_letter_list" in editor:
            try:
                vis["frame_letter_list"] = str(editor.get("frame_letter_list") or "")
            except Exception:
                vis["frame_letter_list"] = ""
        if "template_inside_frame" in editor:
            try:
                vis["template_inside_frame"] = bool(int(editor.get("template_inside_frame") or 0))
            except Exception:
                vis["template_inside_frame"] = True
        if "sheet_grid_on" in editor:
            try:
                vis["sheet_grid_on"] = bool(int(editor.get("sheet_grid_on") or 0))
            except Exception:
                vis["sheet_grid_on"] = False
        if "sheet_grid_count" in editor:
            try:
                vis["sheet_grid_count"] = max(0, min(20, int(editor.get("sheet_grid_count") or 0)))
            except Exception:
                vis["sheet_grid_count"] = 0
        if "sheet_grid_color" in editor:
            try:
                vis["sheet_grid_color"] = str(editor.get("sheet_grid_color") or "#9fb3c8")
            except Exception:
                vis["sheet_grid_color"] = "#9fb3c8"
        if "sheet_grid_master_color" in editor:
            try:
                vis["sheet_grid_master_color"] = str(editor.get("sheet_grid_master_color") or "#111111")
            except Exception:
                vis["sheet_grid_master_color"] = "#111111"
        if "sheet_grid_sub_color" in editor:
            try:
                vis["sheet_grid_sub_color"] = str(editor.get("sheet_grid_sub_color") or "#9fb3c8")
            except Exception:
                vis["sheet_grid_sub_color"] = "#9fb3c8"
        elif "sheet_grid_color" in editor:
            try:
                vis["sheet_grid_sub_color"] = str(editor.get("sheet_grid_color") or "#9fb3c8")
            except Exception:
                vis["sheet_grid_sub_color"] = "#9fb3c8"
        if "sheet_grid_master_width" in editor:
            try:
                vis["sheet_grid_master_width"] = max(0.1, min(6.0, float(editor.get("sheet_grid_master_width") or 1.25)))
            except Exception:
                vis["sheet_grid_master_width"] = 1.25
        if "sheet_grid_sub_width" in editor:
            try:
                vis["sheet_grid_sub_width"] = max(0.1, min(6.0, float(editor.get("sheet_grid_sub_width") or 1.0)))
            except Exception:
                vis["sheet_grid_sub_width"] = 1.0

    def _page_visual_settings(self, page):
        vis = dict(self._schema_visual_settings or {})
        tid = 0
        try:
            tid = int(self._template_id_for_page(page) or 0)
        except Exception:
            tid = 0
        if tid > 0:
            template_row, _fields = self._template_bundle(tid)
            if template_row:
                try:
                    editor = tb_importer.parse_template_editor_settings((template_row or {}).get("xml_source", ""))
                except Exception:
                    editor = {}
                self._apply_frame_settings(vis, editor)
        payload = None
        try:
            payload = (page or {}).get("designer_payload")
        except Exception:
            payload = None
        if isinstance(payload, dict):
            editor = payload.get("editor_settings")
            if isinstance(editor, dict):
                self._apply_frame_settings(vis, editor)
        return vis

    def _schema_inner_rect(self, page_w, page_h, vis=None):
        vis = dict(vis or self._schema_visual_settings or {})
        m_left = max(0.0, float(vis.get("margin_left", _SCHEMA_VISUAL_DEFAULTS["margin_left"])))
        m_right = max(0.0, float(vis.get("margin_right", _SCHEMA_VISUAL_DEFAULTS["margin_right"])))
        m_bottom = max(0.0, float(vis.get("margin_bottom", _SCHEMA_VISUAL_DEFAULTS["margin_bottom"])))
        m_top = max(0.0, float(vis.get("margin_top", _SCHEMA_VISUAL_DEFAULTS["margin_top"])))
        x0 = float(m_left)
        y0 = float(m_bottom)
        x1 = float(page_w) - float(m_right)
        y1 = float(page_h) - float(m_top)
        return QtCore.QRectF(x0, y0, max(0.0, x1 - x0), max(0.0, y1 - y0))

    def _schema_grid_rect(self, page_w, page_h, template_h=0.0, vis=None):
        vis = dict(vis or self._schema_visual_settings or {})
        inner = self._schema_inner_rect(page_w, page_h, vis=vis)
        band_left = float(vis.get("band_left", _SCHEMA_VISUAL_DEFAULTS["band_left"])) if vis.get("band_left_on", True) else 0.0
        band_right = float(vis.get("band_right", _SCHEMA_VISUAL_DEFAULTS["band_right"])) if vis.get("band_right_on", True) else 0.0
        band_bottom = float(vis.get("band_bottom", _SCHEMA_VISUAL_DEFAULTS["band_bottom"])) if vis.get("band_bottom_on", True) else 0.0
        band_top = float(vis.get("band_top", _SCHEMA_VISUAL_DEFAULTS["band_top"])) if vis.get("band_top_on", True) else 0.0
        x0 = inner.left() + band_left
        x1 = inner.right() - band_right
        y0 = inner.bottom() + band_bottom
        y1 = inner.top() - band_top
        anchor = str(vis.get("template_anchor", "bottom") or "bottom").lower()
        if template_h > 0.0:
            if anchor == "bottom":
                y0 += float(template_h)
            elif anchor == "top":
                y1 -= float(template_h)
        return QtCore.QRectF(x0, y0, max(0.0, x1 - x0), max(0.0, y1 - y0))

    def _draw_band_label(self, text, x, y, color, font_px):
        item = self.scene.addText(str(text))
        font = QtGui.QFont("Arial")
        try:
            font.setPixelSize(max(1, int(round(float(font_px)))))
        except Exception:
            font.setPixelSize(10)
        item.setFont(font)
        item.setDefaultTextColor(QtGui.QColor(color))
        metrics = QtGui.QFontMetricsF(font)
        w = float(metrics.horizontalAdvance(str(text)) or 0.0)
        h = float(metrics.height() or 0.0)
        item.setPos(float(x) - w * 0.5, float(y) + h * 0.5)
        item.setTransform(QtGui.QTransform().scale(1.0, -1.0), True)
        item.setZValue(5.0)

    def _frame_letter_label(self, idx, total=None, max_x=False, manual_list=None):
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        try:
            n = int(idx)
        except Exception:
            n = 0
        if n < 0:
            n = 0
        manual = self._parse_letter_list(manual_list)
        if manual and n < len(manual):
            return str(manual[n])
        try:
            total_n = int(total) if total is not None else None
        except Exception:
            total_n = None
        if bool(max_x) and total_n and total_n > 0:
            if int(n) == int(total_n) - 1:
                return "X"
        label = ""
        while True:
            n, rem = divmod(n, 26)
            label = letters[int(rem)] + label
            if n <= 0:
                break
            n -= 1
        return label

    def _parse_letter_list(self, raw):
        if raw is None:
            return []
        if isinstance(raw, (list, tuple)):
            out = []
            for v in raw:
                s = str(v or "").strip()
                if s:
                    out.append(s)
            return out
        text = str(raw or "").strip()
        if not text:
            return []
        for sep in (";", "\n", "\r"):
            text = text.replace(sep, ",")
        out = []
        for token in text.split(","):
            s = str(token or "").strip()
            if s:
                out.append(s)
        return out

    def _draw_schema_grid_and_bands(self, page, page_w, page_h, vis=None, template_h=None):
        vis = dict(vis or self._schema_visual_settings or {})
        inner = self._schema_inner_rect(page_w, page_h, vis=vis)
        frame_color = str(vis.get("frame_color", _SCHEMA_VISUAL_DEFAULTS["frame_color"]) or "#202020")
        frame_width = float(vis.get("frame_width", _SCHEMA_VISUAL_DEFAULTS["frame_width"]) or 0.6)
        band_left_on = bool(vis.get("band_left_on", True))
        band_right_on = bool(vis.get("band_right_on", True))
        band_bottom_on = bool(vis.get("band_bottom_on", True))
        band_top_on = bool(vis.get("band_top_on", True))
        band_left = float(vis.get("band_left", _SCHEMA_VISUAL_DEFAULTS["band_left"])) if band_left_on else 0.0
        band_right = float(vis.get("band_right", _SCHEMA_VISUAL_DEFAULTS["band_right"])) if band_right_on else 0.0
        band_bottom = float(vis.get("band_bottom", _SCHEMA_VISUAL_DEFAULTS["band_bottom"])) if band_bottom_on else 0.0
        band_top = float(vis.get("band_top", _SCHEMA_VISUAL_DEFAULTS["band_top"])) if band_top_on else 0.0

        if template_h is None:
            template_h = 0.0
            try:
                template_h = float(self._template_height_mm(self._template_id_for_page(page)) or 0.0)
            except Exception:
                template_h = 0.0

        grid_rect = self._schema_grid_rect(page_w, page_h, template_h=template_h, vis=vis)
        if grid_rect.width() <= 0 or grid_rect.height() <= 0:
            return

        pen_frame = QtGui.QPen(QtGui.QColor(frame_color))
        pen_frame.setWidthF(max(0.1, frame_width))
        pen_frame.setCosmetic(True)
        # band boundaries (trim corners to avoid overlaps)
        x0 = float(inner.left())
        x1 = float(inner.right())
        y0 = float(inner.bottom())
        y1 = float(inner.top())
        x_l = x0 + (band_left if band_left_on else 0.0)
        x_r = x1 - (band_right if band_right_on else 0.0)
        y_b = y0 + (band_bottom if band_bottom_on else 0.0)
        y_t = y1 - (band_top if band_top_on else 0.0)
        y_b_line = float(y_b)
        y_t_line = float(y_t)
        anchor = str(vis.get("template_anchor", "bottom") or "bottom").lower()
        trim_frame = not bool(vis.get("template_inside_frame", False))
        if trim_frame and template_h and float(template_h) > 0.0:
            if anchor == "bottom":
                y_b_line = float(y_b) + float(template_h)
            elif anchor == "top":
                y_t_line = float(y_t) - float(template_h)
        if y_b_line > y_t_line:
            y_b_line = float(y_b)
            y_t_line = float(y_t)
        # inner frame (trimmed to template area)
        if y_b_line < y_t_line:
            self.scene.addLine(x0, y_b_line, x0, y_t_line, pen_frame)
            self.scene.addLine(x1, y_b_line, x1, y_t_line, pen_frame)
            self.scene.addLine(x0, y_t_line, x1, y_t_line, pen_frame)
            self.scene.addLine(x0, y_b_line, x1, y_b_line, pen_frame)
        else:
            self.scene.addRect(inner, pen_frame)

        if band_left_on:
            x = x0 + band_left
            self.scene.addLine(x, y_b_line, x, y_t_line, pen_frame)
        if band_right_on:
            x = x1 - band_right
            self.scene.addLine(x, y_b_line, x, y_t_line, pen_frame)
        if band_bottom_on:
            self.scene.addLine(x_l, y_b_line, x_r, y_b_line, pen_frame)
        if band_top_on:
            self.scene.addLine(x_l, y_t_line, x_r, y_t_line, pen_frame)

        if not bool(vis.get("grid_on", True)):
            grid_enabled = False
        else:
            grid_enabled = True

        try:
            cols = max(1, int(vis.get("grid_cols", 10) or 10))
        except Exception:
            cols = 10
        try:
            rows = max(1, int(vis.get("grid_rows", 10) or 10))
        except Exception:
            rows = 10

        if grid_enabled:
            try:
                subdiv = max(1, int(vis.get("grid_subdiv", 5) or 5))
            except Exception:
                subdiv = 5

            contrast = float(vis.get("grid_contrast", 100) or 100) / 100.0
            sub_col = self._apply_grid_contrast(vis.get("grid_sub_color", _SCHEMA_VISUAL_DEFAULTS["grid_sub_color"]), contrast)
            main_col = self._apply_grid_contrast(vis.get("grid_main_color", _SCHEMA_VISUAL_DEFAULTS["grid_main_color"]), contrast)
            try:
                sub_w = float(vis.get("grid_sub_width", _SCHEMA_VISUAL_DEFAULTS["grid_sub_width"]) or 0.4)
            except Exception:
                sub_w = 0.4
            try:
                main_w = float(vis.get("grid_main_width", _SCHEMA_VISUAL_DEFAULTS["grid_main_width"]) or 0.8)
            except Exception:
                main_w = 0.8

            p_sub = QtGui.QPen(QtGui.QColor(sub_col))
            p_sub.setWidthF(max(0.1, sub_w))
            p_sub.setCosmetic(True)
            p_main = QtGui.QPen(QtGui.QColor(main_col))
            p_main.setWidthF(max(0.2, main_w))
            p_main.setCosmetic(True)

            total_cols = cols * subdiv
            total_rows = rows * subdiv
            step_x = grid_rect.width() / float(total_cols)
            step_y = grid_rect.height() / float(total_rows)
            x0 = grid_rect.left()
            y0 = grid_rect.bottom()
            # vertical lines (skip outer border)
            for i in range(1, max(1, total_cols)):
                x = x0 + float(i) * step_x
                pen = p_main if (i % subdiv == 0) else p_sub
                self.scene.addLine(x, grid_rect.bottom(), x, grid_rect.top(), pen)
            # horizontal lines (skip outer border)
            for j in range(1, max(1, total_rows)):
                y = y0 + float(j) * step_y
                pen = p_main if (j % subdiv == 0) else p_sub
                self.scene.addLine(grid_rect.left(), y, grid_rect.right(), y, pen)

        # band labels
        band_color = str(vis.get("band_text_color", _SCHEMA_VISUAL_DEFAULTS["band_text_color"]) or "#1c2b3a")
        try:
            band_font = float(vis.get("band_font_px", _SCHEMA_VISUAL_DEFAULTS["band_font_px"]) or 10)
        except Exception:
            band_font = 10
        label_cols = None
        label_rows = None
        try:
            label_cols = int(vis.get("frame_cols", 0) or 0)
        except Exception:
            label_cols = 0
        try:
            label_rows = int(vis.get("frame_rows", 0) or 0)
        except Exception:
            label_rows = 0
        if label_cols is None or label_cols <= 0:
            label_cols = cols
        manual_list = None
        if bool(vis.get("frame_letter_manual", False)) or str(vis.get("frame_letter_list", "") or "").strip():
            manual_list = self._parse_letter_list(vis.get("frame_letter_list", ""))
        if manual_list:
            label_rows = len(manual_list)
        if label_rows is None or label_rows <= 0:
            label_rows = rows

        # Blatt-Grid (Masterlinien in Zellmitte + Zusatzlinien)
        if bool(vis.get("sheet_grid_on", False)) and grid_rect.width() > 0 and grid_rect.height() > 0:
            try:
                sheet_count = max(0, int(vis.get("sheet_grid_count", 0) or 0))
            except Exception:
                sheet_count = 0
            sheet_sub_color = str(
                vis.get(
                    "sheet_grid_sub_color",
                    vis.get("sheet_grid_color", _SCHEMA_VISUAL_DEFAULTS["sheet_grid_color"]),
                )
                or _SCHEMA_VISUAL_DEFAULTS["sheet_grid_sub_color"]
            )
            sheet_master_color = str(
                vis.get("sheet_grid_master_color", _SCHEMA_VISUAL_DEFAULTS["sheet_grid_master_color"])
                or _SCHEMA_VISUAL_DEFAULTS["sheet_grid_master_color"]
            )
            try:
                base_w = float(vis.get("sheet_grid_sub_width", _SCHEMA_VISUAL_DEFAULTS["sheet_grid_sub_width"]) or 1.0)
            except Exception:
                base_w = float(_SCHEMA_VISUAL_DEFAULTS["sheet_grid_sub_width"])
            base_w = max(0.1, min(6.0, base_w))
            try:
                master_w = float(vis.get("sheet_grid_master_width", _SCHEMA_VISUAL_DEFAULTS["sheet_grid_master_width"]) or 1.25)
            except Exception:
                master_w = float(_SCHEMA_VISUAL_DEFAULTS["sheet_grid_master_width"])
            master_w = max(0.1, min(6.0, master_w))
            pen_sheet = QtGui.QPen(QtGui.QColor(sheet_sub_color))
            pen_sheet.setWidthF(base_w)
            pen_sheet.setCosmetic(True)
            pen_master = QtGui.QPen(QtGui.QColor(sheet_master_color))
            pen_master.setWidthF(master_w)
            pen_master.setCosmetic(True)
            cols_s = max(1, int(label_cols or cols))
            rows_s = max(1, int(label_rows or rows))
            cell_w_s = grid_rect.width() / float(cols_s)
            cell_h_s = grid_rect.height() / float(rows_s)
            if cols_s <= 0 or rows_s <= 0:
                return
            steps = max(1, int(sheet_count) + 1)
            sub_step_x = float(cell_w_s) / float(steps)
            sub_step_y = float(cell_h_s) / float(steps)
            if sub_step_x <= 1e-9 or sub_step_y <= 1e-9:
                return
            x_min = float(grid_rect.left())
            x_max = float(grid_rect.right())
            y_min = float(grid_rect.bottom())
            y_max = float(grid_rect.top())
            total_steps_x = int(cols_s * steps)
            total_steps_y = int(rows_s * steps)
            x_lines = []
            master_x = set()
            for n in range(1, max(1, total_steps_x)):
                x = x_min + float(n) * sub_step_x
                if x_min + 1e-6 < x < x_max - 1e-6:
                    x_lines.append(x)
                    if n % steps == 0:
                        master_x.add(int(round(x * 1000.0)))
            y_lines = []
            master_y = set()
            for n in range(1, max(1, total_steps_y)):
                y = y_min + float(n) * sub_step_y
                if y_min + 1e-6 < y < y_max - 1e-6:
                    y_lines.append(y)
                    if n % steps == 0:
                        master_y.add(int(round(y * 1000.0)))
            x_lines = sorted(set([float(v) for v in x_lines]))
            y_lines = sorted(set([float(v) for v in y_lines]))
            sheet_bottom = float(grid_rect.bottom())
            sheet_top = float(grid_rect.top())
            sheet_left = float(grid_rect.left())
            sheet_right = float(grid_rect.right())
            for x in x_lines:
                pen = pen_master if int(round(float(x) * 1000.0)) in master_x else pen_sheet
                self.scene.addLine(x, sheet_bottom, x, sheet_top, pen)
            for y in y_lines:
                pen = pen_master if int(round(float(y) * 1000.0)) in master_y else pen_sheet
                self.scene.addLine(sheet_left, y, sheet_right, y, pen)

        cell_w = grid_rect.width() / float(max(1, label_cols))
        cell_h = grid_rect.height() / float(max(1, label_rows))
        if band_top_on and label_cols > 0:
            y = inner.top() - (band_top * 0.5)
            for c in range(label_cols):
                self._draw_band_label(str(c + 1), grid_rect.left() + (c + 0.5) * cell_w, y, band_color, band_font)
        if band_bottom_on and label_cols > 0:
            y = inner.bottom() + (band_bottom * 0.5)
            for c in range(label_cols):
                self._draw_band_label(str(c + 1), grid_rect.left() + (c + 0.5) * cell_w, y, band_color, band_font)
        if band_left_on and label_rows > 0:
            x = inner.left() + (band_left * 0.5)
            for r in range(label_rows):
                label = self._frame_letter_label(label_rows - 1 - r, label_rows, bool(vis.get("frame_letter_max_x", False)), manual_list)
                self._draw_band_label(label, x, grid_rect.bottom() + (r + 0.5) * cell_h, band_color, band_font)
        if band_right_on and label_rows > 0:
            x = inner.right() - (band_right * 0.5)
            for r in range(label_rows):
                label = self._frame_letter_label(label_rows - 1 - r, label_rows, bool(vis.get("frame_letter_max_x", False)), manual_list)
                self._draw_band_label(label, x, grid_rect.bottom() + (r + 0.5) * cell_h, band_color, band_font)

    def _page_size_mm(self, page):
        if page:
            try:
                w = float(page.get("w_mm", 210.0) or 210.0)
                h = float(page.get("h_mm", 297.0) or 297.0)
                if w > 0 and h > 0:
                    return w, h
            except Exception:
                pass
        return 210.0, 297.0

    def _setup_scene_base(self, w, h):
        m = float(_PAGE_OUTER_MARGIN_MM)
        top = float(_PAGE_HEADER_BAND_MM)
        self._page_rect = QtCore.QRectF(0.0, 0.0, float(w), float(h))
        extra = max(float(w), float(h)) * 2.5
        self.scene.setSceneRect(-m - extra, -m - extra, w + 2.0 * m + 2.0 * extra, h + m + top + 2.0 * extra)
        tr = QtGui.QTransform()
        tr.translate(0, h)
        tr.scale(1, -1)  # origin bottom-left
        self.view.setTransform(tr)

    def _zoom(self, factor):
        self.view.scale(factor, factor)

    def zoom_fit(self):
        if self._page_rect is not None:
            self.view.fitInView(self._page_rect, QtCore.Qt.KeepAspectRatio)
        else:
            self.view.fitInView(self.scene.sceneRect(), QtCore.Qt.KeepAspectRatio)

    def zoom_1_1(self):
        w, h = self._page_size_mm(self._current_page)
        self._setup_scene_base(w, h)

    def _selected_page_no(self):
        item = self.pageList.currentItem()
        if not item:
            return None
        try:
            return int(item.data(QtCore.Qt.UserRole) or 0) or None
        except Exception:
            return None

    def _refresh_page_list(self, selected_no=None):
        pages = list_pages(self.schema)
        if selected_no is None:
            selected_no = int((get_active_page(self.doc, self.schema) or {}).get("no", 1) or 1)

        self._updating_list = True
        try:
            self.pageList.clear()
            target_row = -1
            for idx, page in enumerate(pages):
                no = int(page.get("no", idx + 1))
                title = (page.get("title", "") or "").strip()
                fmt = page.get("format", "A4")
                ori = "L" if str(page.get("orientation", "portrait")).lower().startswith("land") else "P"
                label = "Page%03d  [%s-%s]" % (no, fmt, ori)
                if title:
                    label += "  " + title
                item = QtWidgets.QListWidgetItem(label)
                item.setData(QtCore.Qt.UserRole, no)
                self.pageList.addItem(item)
                if no == selected_no:
                    target_row = idx
            if target_row < 0 and pages:
                target_row = 0
            if target_row >= 0:
                self.pageList.setCurrentRow(target_row)
        finally:
            self._updating_list = False

    def _sync_page_settings_ui(self, page):
        self._updating_page_settings = True
        try:
            fmt = str((page or {}).get("format", "A4")).upper()
            ori = str((page or {}).get("orientation", "portrait")).lower()
            if fmt in _FORMAT_KEYS:
                self.cbFormat.setCurrentText(fmt)
            self.cbOrientation.setCurrentIndex(1 if ori.startswith("land") else 0)
        finally:
            self._updating_page_settings = False

    def _template_id_for_page(self, page):
        try:
            tid = int((page or {}).get("titleblock_id", 0) or 0)
        except Exception:
            tid = 0
        if tid > 0:
            return tid
        try:
            return int(get_master_titleblock_id(self.schema) or 0)
        except Exception:
            return 0

    def _template_name_by_id(self, template_id):
        if int(template_id or 0) <= 0:
            return "-"
        cached = self._template_cache.get(int(template_id))
        if cached and cached.get("template"):
            return str((cached.get("template") or {}).get("name", "") or ("#%s" % int(template_id)))
        conn = None
        try:
            conn = elec_db.connect()
            tpl = tb_importer.get_template(conn, int(template_id))
            if tpl:
                self._template_cache[int(template_id)] = {
                    "template": dict(tpl),
                    "fields": tb_importer.get_template_fields(conn, int(template_id)),
                }
            return str((tpl or {}).get("name", "") or ("#%s" % int(template_id)))
        except Exception:
            return "#%s" % int(template_id)
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass

    def _template_bundle(self, template_id):
        tid = int(template_id or 0)
        if tid <= 0:
            return None, []
        cached = self._template_cache.get(tid)
        if cached:
            return dict(cached.get("template") or {}), list(cached.get("fields") or [])
        conn = None
        try:
            conn = elec_db.connect()
            tpl = tb_importer.get_template(conn, tid)
            fields = tb_importer.get_template_fields(conn, tid)
            self._template_cache[tid] = {"template": dict(tpl or {}), "fields": list(fields or [])}
            return dict(tpl or {}), list(fields or [])
        except Exception:
            return None, []
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass

    def _template_height_mm(self, template_id):
        if int(template_id or 0) <= 0:
            return 0.0
        conn = None
        try:
            conn = elec_db.connect()
            return float(tb_importer.template_height_mm(conn, int(template_id), default_mm=35.0))
        except Exception:
            return 35.0
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass

    def _template_grid_shape(self, fields):
        max_row = 1
        max_col = 1
        for field in fields or []:
            row = int(field.get("row_idx", 0) or 0)
            col = int(field.get("col_idx", 0) or 0)
            rowspan = max(1, int(field.get("rowspan", 1) or 1))
            colspan = max(1, int(field.get("colspan", 1) or 1))
            max_row = max(max_row, row + rowspan)
            max_col = max(max_col, col + colspan)
        return max_col, max_row

    def _template_field_text(self, field, variables):
        label = tb_importer.resolve_text_with_variables(str(field.get("label_text", "") or ""), variables or {})
        value = tb_importer.resolve_text_with_variables(str(field.get("default_value", "") or ""), variables or {})
        label = str(label or "").strip()
        value = str(value or "").strip()
        if label and value:
            return label + "\n" + value
        return label or value

    def _template_align_h(self, field):
        mode = str(field.get("align_h", "left") or "left").strip().lower()
        if mode in ("center", "centre", "mid"):
            return QtCore.Qt.AlignHCenter
        if mode == "right":
            return QtCore.Qt.AlignRight
        return QtCore.Qt.AlignLeft

    def _template_align_v(self, field):
        mode = str(field.get("align_v", "center") or "center").strip().lower()
        if mode in ("top", "up"):
            return "top"
        if mode in ("bottom", "down"):
            return "bottom"
        return "center"

    def _template_zone_height(self, page, inner_w, inner_h):
        tid = self._template_id_for_page(page)
        if tid <= 0:
            return 0.0
        template_row, fields = self._template_bundle(tid)
        if not template_row:
            return 0.0
        layout = tb_importer.parse_template_layout(
            (template_row or {}).get("xml_source", ""),
            fields=fields,
            preview_width=600.0,
            default_row_unit=10.0,
        )
        natural_w = float(layout.get("natural_width", 600.0) or 600.0)
        natural_h = float(layout.get("natural_height", 40.0) or 40.0)
        try:
            inner_w = float(inner_w)
        except Exception:
            inner_w = float(natural_w)
        scale_x = inner_w / max(1e-6, natural_w)
        scale_y = scale_x
        h_zone = max(0.0, natural_h * scale_y)
        try:
            max_h = float(inner_h) if inner_h is not None else h_zone
        except Exception:
            max_h = h_zone
        if max_h > 0.0:
            h_zone = min(h_zone, max_h)
        return max(0.0, h_zone)

    def _template_fill_brush(self, field):
        color = QtGui.QColor(str(field.get("bg_color", "") or ""))
        if not color.isValid():
            return QtGui.QBrush(QtCore.Qt.NoBrush)
        try:
            alpha = int(field.get("bg_alpha", 0) or 0)
        except Exception:
            alpha = 0
        alpha = max(0, min(100, alpha))
        if alpha <= 0:
            return QtGui.QBrush(QtCore.Qt.NoBrush)
        color.setAlpha(max(0, min(255, int(round(255.0 * (float(alpha) / 100.0))))))
        return QtGui.QBrush(color)

    def _draw_template_shapes(self, shape_rows, x0, y0, zone_w, zone_h, scale_x, scale_y):
        for row in shape_rows or []:
            kind = str((row or {}).get("type", "") or "").strip().lower()
            if kind not in ("line", "rect", "ellipse", "polygon", "text", "table"):
                continue
            stroke = QtGui.QColor(str((row or {}).get("stroke", "#1f3f5f") or "#1f3f5f"))
            if not stroke.isValid():
                stroke = QtGui.QColor(31, 63, 95)
            fill_color = QtGui.QColor(str((row or {}).get("fill", "") or ""))
            brush = QtGui.QBrush(fill_color) if fill_color.isValid() and str((row or {}).get("fill", "") or "").strip() else QtGui.QBrush(QtCore.Qt.NoBrush)
            try:
                line_w = float((row or {}).get("line_w", 0.3) or 0.3)
            except Exception:
                line_w = 0.3
            pen = QtGui.QPen(stroke)
            pen.setWidthF(max(0.2, min(3.2, line_w * max(0.4, min(1.8, min(scale_x, scale_y))))))

            if kind == "line":
                try:
                    x1 = float((row or {}).get("x1_rel", 0.0) or 0.0)
                    y1 = float((row or {}).get("y1_rel", 0.0) or 0.0)
                    x2 = float((row or {}).get("x2_rel", 1.0) or 1.0)
                    y2 = float((row or {}).get("y2_rel", 1.0) or 1.0)
                except Exception:
                    continue
                self.scene.addLine(
                    x0 + x1 * zone_w,
                    y0 + y1 * zone_h,
                    x0 + x2 * zone_w,
                    y0 + y2 * zone_h,
                    pen,
                )
                continue

            try:
                rx = float((row or {}).get("x_rel", 0.0) or 0.0)
                ry = float((row or {}).get("y_rel", 0.0) or 0.0)
                rw = float((row or {}).get("w_rel", 0.0) or 0.0)
                rh = float((row or {}).get("h_rel", 0.0) or 0.0)
            except Exception:
                continue
            rw = max(0.001, abs(rw))
            rh = max(0.001, abs(rh))
            rect = QtCore.QRectF(
                x0 + rx * zone_w,
                y0 + ry * zone_h,
                max(0.6, rw * zone_w),
                max(0.6, rh * zone_h),
            )
            if kind == "ellipse":
                self.scene.addEllipse(rect, pen, brush)
                continue
            if kind == "polygon":
                try:
                    n = max(3, min(24, int((row or {}).get("sides", 5) or 5)))
                except Exception:
                    n = 5
                cx = float(rect.center().x())
                cy = float(rect.center().y())
                rx = max(1e-9, 0.5 * float(rect.width()))
                ry = max(1e-9, 0.5 * float(rect.height()))
                pts = []
                for i in range(n):
                    a = (-0.5 * math.pi) + (2.0 * math.pi * (float(i) / float(n)))
                    pts.append(QtCore.QPointF(cx + rx * math.cos(a), cy + ry * math.sin(a)))
                self.scene.addPolygon(QtGui.QPolygonF(pts), pen, brush)
                continue
            if kind == "table":
                self.scene.addRect(rect, pen, brush)
                try:
                    rows = max(1, int((row or {}).get("rows", 3) or 3))
                except Exception:
                    rows = 3
                try:
                    cols = max(1, int((row or {}).get("cols", 4) or 4))
                except Exception:
                    cols = 4
                grid_cells = list((row or {}).get("grid_cells") or [])
                x_left = float(rect.left())
                y_top = float(rect.top())
                rw2 = max(1e-9, float(rect.width()))
                rh2 = max(1e-9, float(rect.height()))
                cell_w = rw2 / float(cols)
                cell_h = rh2 / float(rows)
                if grid_cells:
                    cell_map = {}
                    for raw_cell in grid_cells:
                        try:
                            rr = int((raw_cell or {}).get("row", 0) or 0)
                            cc = int((raw_cell or {}).get("col", 0) or 0)
                        except Exception:
                            continue
                        cell_map[(rr, cc)] = dict(raw_cell or {})
                    for (rr, cc), cell in sorted(cell_map.items()):
                        if cell.get("merged_into"):
                            continue
                        try:
                            rs = max(1, int(cell.get("rowspan", 1) or 1))
                        except Exception:
                            rs = 1
                        try:
                            cs = max(1, int(cell.get("colspan", 1) or 1))
                        except Exception:
                            cs = 1
                        rx = x_left + (float(cc) * cell_w)
                        ry = y_top + (float(rr) * cell_h)
                        rwc = max(1e-6, float(cs) * cell_w)
                        rhc = max(1e-6, float(rs) * cell_h)
                        cell_rect = QtCore.QRectF(rx, ry, rwc, rhc)
                        bg = str(cell.get("bg_color", "") or "").strip()
                        if bg:
                            bpen = QtGui.QPen(QtCore.Qt.NoPen)
                            bbrush = QtGui.QBrush(QtGui.QColor(bg))
                            self.scene.addRect(cell_rect, bpen, bbrush)
                        border = dict(cell.get("border") or {})
                        for side in ("top", "right", "bottom", "left"):
                            info = dict(border.get(side) or {})
                            try:
                                bw = float(info.get("w", 0.3) or 0.3)
                            except Exception:
                                bw = 0.3
                            if bw <= 0.0:
                                continue
                            col = str(info.get("color", "") or stroke)
                            gpen = QtGui.QPen(QtGui.QColor(col))
                            gpen.setWidthF(max(0.1, bw))
                            if side == "top":
                                self.scene.addLine(cell_rect.left(), cell_rect.top(), cell_rect.right(), cell_rect.top(), gpen)
                            elif side == "bottom":
                                self.scene.addLine(cell_rect.left(), cell_rect.bottom(), cell_rect.right(), cell_rect.bottom(), gpen)
                            elif side == "left":
                                self.scene.addLine(cell_rect.left(), cell_rect.top(), cell_rect.left(), cell_rect.bottom(), gpen)
                            else:
                                self.scene.addLine(cell_rect.right(), cell_rect.top(), cell_rect.right(), cell_rect.bottom(), gpen)
                        text = str(cell.get("text", "") or "")
                        if not text:
                            text = str(cell.get("var", "") or "")
                        if text:
                            item = self.scene.addText(text)
                            font = QtGui.QFont(str(cell.get("font_family", "") or "Arial"))
                            try:
                                fsz = int(cell.get("font_size", 8) or 8)
                            except Exception:
                                fsz = 8
                            font.setPixelSize(max(1, fsz))
                            font.setBold(bool(int(cell.get("bold", 0) or 0)))
                            font.setItalic(bool(int(cell.get("italic", 0) or 0)))
                            item.setFont(font)
                            tcol = str(cell.get("text_color", "") or stroke.name())
                            item.setDefaultTextColor(QtGui.QColor(tcol))
                            pad = max(0.5, min(2.4, 1.2 * max(0.7, min(1.8, scale_x, scale_y))))
                            item.setTextWidth(max(4.0, rwc - 2.0 * pad))
                            try:
                                item.document().setDocumentMargin(0.0)
                            except Exception:
                                pass
                            opt = item.document().defaultTextOption()
                            ah = str(cell.get("align_h", "left") or "left").strip().lower()
                            if ah == "center":
                                opt.setAlignment(QtCore.Qt.AlignHCenter)
                            elif ah == "right":
                                opt.setAlignment(QtCore.Qt.AlignRight)
                            else:
                                opt.setAlignment(QtCore.Qt.AlignLeft)
                            item.document().setDefaultTextOption(opt)
                            item.document().adjustSize()
                            th = float(item.document().size().height() or 0.0)
                            av = str(cell.get("align_v", "center") or "center").strip().lower()
                            if av == "top":
                                ty = ry + pad
                            elif av in ("bottom", "down"):
                                ty = ry + rhc - th - pad
                            else:
                                ty = ry + (rhc - th) * 0.5
                            item.setPos(rx + pad, ty)
                else:
                    gpen = QtGui.QPen(stroke)
                    gpen.setWidthF(max(0.2, pen.widthF() * 0.75))
                    for c in range(1, cols):
                        xg = x_left + (rw2 * float(c) / float(cols))
                        self.scene.addLine(xg, y_top, xg, y_top + rh2, gpen)
                    for r in range(1, rows):
                        yg = y_top + (rh2 * float(r) / float(rows))
                        self.scene.addLine(x_left, yg, x_left + rw2, yg, gpen)
                continue
            rect_item = self.scene.addRect(rect, pen, brush)
            if kind != "text":
                continue
            text = str((row or {}).get("text", "") or "")
            if not text:
                continue
            item = self.scene.addText(text)
            font = QtGui.QFont(str((row or {}).get("font_family", "") or "Arial"))
            scale_font = max(0.22, min(float(scale_x), float(scale_y)))
            try:
                font_size = int((row or {}).get("font_size", 8) or 8)
            except Exception:
                font_size = 8
            font.setPixelSize(max(1, int(round(float(font_size) * scale_font))))
            font.setBold(bool(int((row or {}).get("bold", 0) or 0)))
            font.setItalic(bool(int((row or {}).get("italic", 0) or 0)))
            item.setFont(font)
            item.setDefaultTextColor(stroke)
            pad = max(0.5, min(2.4, 1.2 * max(0.7, min(1.8, scale_font))))
            item.setTextWidth(max(4.0, rect.width() - 2.0 * pad))
            try:
                item.document().setDocumentMargin(0.0)
            except Exception:
                pass
            opt = item.document().defaultTextOption()
            ah = str((row or {}).get("align_h", "left") or "left").strip().lower()
            if ah in ("center", "centre", "mid"):
                opt.setAlignment(QtCore.Qt.AlignHCenter)
            elif ah == "right":
                opt.setAlignment(QtCore.Qt.AlignRight)
            else:
                opt.setAlignment(QtCore.Qt.AlignLeft)
            item.document().setDefaultTextOption(opt)
            item.document().adjustSize()
            text_h = float(item.document().size().height() or 0.0)
            av = str((row or {}).get("align_v", "top") or "top").strip().lower()
            if av in ("bottom", "down"):
                y_pos = rect.y() + pad + text_h
            elif av in ("center", "centre", "mid"):
                y_pos = rect.y() + (rect.height() + text_h) * 0.5
            else:
                y_pos = rect.y() + rect.height() - pad
            x_pos = rect.x() + pad
            item.setPos(x_pos, y_pos)
            item.setTransform(QtGui.QTransform().scale(1.0, -1.0), True)
            item.setParentItem(rect_item)

    def _draw_template_zone(self, page, page_w, page_h, origin=None, inner_w=None, inner_h=None, anchor="bottom"):
        tid = self._template_id_for_page(page)
        self._template_zone_rect = None
        if tid <= 0:
            return

        template_row, fields = self._template_bundle(tid)
        effective_vars = {}
        try:
            state = get_effective_page_variables(self.doc, self.schema, int((page or {}).get("no", 1) or 1))
            effective_vars = dict(state.get("effective", {}) or {})
        except Exception:
            effective_vars = {}
        global_vars_raw = dict(get_schema_global_variables(self.schema) or {})
        global_vars = {}
        for raw_k, raw_v in global_vars_raw.items():
            k = str(raw_k or "").strip()
            if not k or k.startswith("__"):
                continue
            if isinstance(raw_v, (dict, list, tuple, set)):
                continue
            global_vars[k] = str(raw_v or "")
        # Merge program-level company defaults as fallbacks.
        try:
            company_vars = get_company_default_variables()
        except Exception:
            company_vars = {}
        for k, v in (company_vars or {}).items():
            if str(global_vars.get(k, "") or "").strip() == "":
                global_vars[str(k)] = str(v or "")
        # Fill from schema-global values only if page/master value is empty.
        for k, v in global_vars.items():
            if str(effective_vars.get(k, "") or "").strip() == "":
                effective_vars[k] = str(v or "")

        # Alias mapping so common template variable names resolve from schema globals.
        alias = {
            "projekt": "projekt_name",
            "project": "projekt_name",
            "client": "eigentuemer",
            "owner": "eigentuemer",
            "anlage_name": "anlage",
            "schema": "schema_nr",
            "schema_no": "schema_nr",
            "revision": "revision_nr",
            "rev_date": "revision_datum",
            "drawn_by": "gezeichnet_von",
            "date": "datum",
            "street": "strasse",
            "city": "ort",
            "zip": "plz",
            "location": "standort_anlage",
            "site": "standort_anlage",
            "customer": "bauherr",
        }
        for target, src in alias.items():
            if str(effective_vars.get(target, "") or "").strip() == "" and str(global_vars.get(src, "") or "").strip() != "":
                effective_vars[target] = str(global_vars.get(src, "") or "")
        page_no = int((page or {}).get("no", 1) or 1)
        sheet_value = str(page_no)
        effective_vars["blatt_nr"] = sheet_value
        effective_vars["page_no"] = sheet_value
        effective_vars["page_nr"] = sheet_value
        effective_vars["sheet_no"] = sheet_value
        effective_vars["pageno"] = sheet_value

        layout = tb_importer.parse_template_layout(
            (template_row or {}).get("xml_source", ""),
            fields=fields,
            preview_width=600.0,
            default_row_unit=10.0,
        )
        shape_rows = tb_importer.parse_template_shapes((template_row or {}).get("xml_source", ""))
        marker_map = tb_importer.parse_template_field_markers((template_row or {}).get("xml_source", ""))
        marker_cursor = {}
        col_sizes = list(layout.get("col_sizes", []) or [])
        row_sizes = list(layout.get("row_sizes", []) or [])
        natural_w = float(layout.get("natural_width", 600.0) or 600.0)
        natural_h = float(layout.get("natural_height", 40.0) or 40.0)

        margin = float(_TEMPLATE_PRINT_MARGIN_MM)
        inner_w = float(inner_w) if inner_w is not None else max(20.0, float(page_w) - 2.0 * margin)
        scale_x = inner_w / max(1e-6, natural_w)
        scale_y = scale_x
        h_zone = max(8.0, natural_h * scale_y)
        # Keep it inside the printable area.
        max_h = float(inner_h) if inner_h is not None else max(8.0, float(page_h) - 2.0 * margin)
        h_zone = min(h_zone, max_h)

        if origin is not None:
            try:
                x0 = float(origin[0])
                y0 = float(origin[1])
            except Exception:
                x0 = margin
                y0 = margin
        else:
            x0 = margin
            y0 = margin
        if str(anchor or "").lower() == "top":
            y0 = float(y0) + max(0.0, float(max_h) - float(h_zone))
        rect = QtCore.QRectF(x0, y0, float(inner_w), float(h_zone))
        pen = QtGui.QPen(QtGui.QColor(30, 91, 138))
        pen.setWidthF(0.6)
        brush = QtGui.QBrush(QtGui.QColor(30, 144, 255, 16))
        self.scene.addRect(rect, pen, brush)
        self._template_zone_rect = rect

        if not fields:
            return

        if not col_sizes:
            cols, _rows = self._template_grid_shape(fields)
            col_sizes = [natural_w / float(max(1, cols))] * int(max(1, cols))
        if not row_sizes:
            _cols, rows = self._template_grid_shape(fields)
            row_sizes = [natural_h / float(max(1, rows))] * int(max(1, rows))

        # Scale to target width and keep vertical proportion.
        col_mm = [float(c) * scale_x for c in col_sizes]
        row_mm = [float(r) * scale_y for r in row_sizes]

        # Re-anchor vertically if clamped by max_h.
        total_h = sum(row_mm) if row_mm else h_zone
        if total_h > h_zone and total_h > 0:
            shrink = h_zone / total_h
            row_mm = [r * shrink for r in row_mm]
            scale_y *= shrink
            total_h = sum(row_mm)

        col_prefix = [0.0]
        for c in col_mm:
            col_prefix.append(col_prefix[-1] + float(c))
        row_prefix = [0.0]
        for r in row_mm:
            row_prefix.append(row_prefix[-1] + float(r))
        origin_x = x0 + float(_TEMPLATE_ORIGIN_OFFSET_X_MM)
        origin_y = y0 + float(_TEMPLATE_ORIGIN_OFFSET_Y_MM)
        cell_inner = max(0.0, float(_TEMPLATE_CELL_INNER_MARGIN_MM))
        max_col_idx = len(col_prefix) - 1
        max_row_idx = len(row_prefix) - 1
        row_base = 0
        try:
            row_values = [int((f or {}).get("row_idx", 0) or 0) for f in (fields or [])]
            if row_values and min(row_values) >= 1:
                row_base = 1
        except Exception:
            row_base = 0

        for field in fields:
            try:
                col = int(field.get("col_idx", 0) or 0)
                row_raw = int(field.get("row_idx", 0) or 0)
                colspan = max(1, int(field.get("colspan", 1) or 1))
                rowspan = max(1, int(field.get("rowspan", 1) or 1))
            except Exception:
                continue

            row = max(0, row_raw - row_base)
            if col < 0 or row < 0:
                continue
            if col >= max_col_idx or row >= max_row_idx:
                continue

            col_end = min(col + colspan, max_col_idx)
            row_end = min(row + rowspan, max_row_idx)
            left_x = origin_x + col_prefix[col] + cell_inner
            right_x = origin_x + col_prefix[col_end] - cell_inner
            bottom_y = origin_y + row_prefix[row] + cell_inner
            top_y = origin_y + row_prefix[row_end] - cell_inner
            rw = max(0.5, right_x - left_x)
            rh = max(0.5, top_y - bottom_y)
            rx = left_x
            ry = bottom_y
            f_pen = QtGui.QPen(QtGui.QColor(45, 80, 110))
            f_pen.setWidthF(0.35)
            rect_item = QtWidgets.QGraphicsRectItem(QtCore.QRectF(0.0, 0.0, rw, rh))
            rect_item.setPen(f_pen)
            rect_item.setBrush(self._template_fill_brush(field))
            rect_item.setPos(rx, ry)
            self.scene.addItem(rect_item)

            text = self._template_field_text(field, effective_vars)
            if not text:
                continue

            m_key = tb_importer.field_marker_key(field)
            m_list = marker_map.get(m_key) or []
            m_idx = int(marker_cursor.get(m_key, 0) or 0)
            marker_cursor[m_key] = m_idx + 1
            marker = m_list[m_idx] if m_idx < len(m_list) else {}
            try:
                text_dx = float(marker.get("text_dx_mm", 0.0) or 0.0)
            except Exception:
                text_dx = 0.0
            try:
                text_dy = float(marker.get("text_dy_mm", 0.0) or 0.0)
            except Exception:
                text_dy = 0.0
            marker_h = str(marker.get("text_halign", "") or "").strip().lower()
            marker_v = str(marker.get("text_valign", "") or "").strip().lower()
            try:
                marker_margin = float(marker.get("text_margin_mm", 0.0) or 0.0)
            except Exception:
                marker_margin = 0.0

            item = self.scene.addText(text)
            font = QtGui.QFont(str(field.get("font_family", "") or "Arial"))
            scale_font = max(0.22, min(float(scale_x), float(scale_y)))
            font_px = max(1, int(round(float(field.get("fontsize", 8) or 8) * scale_font)))
            font.setPixelSize(font_px)
            font.setBold(bool(int(field.get("bold", 0) or 0)))
            font.setItalic(bool(int(field.get("italic", 0) or 0)))
            item.setFont(font)
            txt_color = str(field.get("text_color", "") or "").strip()
            if txt_color:
                item.setDefaultTextColor(QtGui.QColor(txt_color))
            else:
                item.setDefaultTextColor(QtGui.QColor(25, 35, 45))
            text_scale = 1.0
            if marker_margin > 0.0:
                pad = max(0.0, marker_margin)
            else:
                pad = max(0.5, min(2.4, 1.2 * max(0.7, min(1.8, scale_font))))
            local_text_width = max(4.0, rw - 2.0 * pad)
            item.setTextWidth(local_text_width)
            try:
                item.document().setDocumentMargin(0.0)
            except Exception:
                pass
            opt = item.document().defaultTextOption()
            opt.setWrapMode(QtGui.QTextOption.WrapAtWordBoundaryOrAnywhere)
            if marker_h in ("left", "center", "centre", "right"):
                opt.setAlignment(self._template_align_h({"align_h": marker_h}))
            else:
                opt.setAlignment(self._template_align_h(field))
            item.document().setDefaultTextOption(opt)
            item.document().adjustSize()
            local_height = float(item.document().size().height() or 0.0)
            scene_text_h = local_height * text_scale
            if marker_v in ("top", "up", "center", "centre", "mid", "bottom", "down"):
                align_v = self._template_align_v({"align_v": marker_v})
            else:
                align_v = self._template_align_v(field)
            local_top = float(rh)
            local_bottom = 0.0
            if align_v == "top":
                y_pos = local_top - pad
            elif align_v == "bottom":
                y_pos = local_bottom + pad + scene_text_h
            else:
                y_pos = local_bottom + (float(rh) + scene_text_h) * 0.5
            y_pos += text_dy
            y_pos = max(local_bottom + pad + scene_text_h, min(local_top - pad, y_pos))
            x_pos = pad + text_dx
            x_min = pad
            x_max = max(x_min, float(rw) - pad - 2.0)
            x_pos = max(x_min, min(x_max, x_pos))
            item.setParentItem(rect_item)
            item.setPos(QtCore.QPointF(x_pos, y_pos))
            item.setTransform(QtGui.QTransform().scale(text_scale, -text_scale), True)

        self._draw_template_shapes(shape_rows, x0, y0, inner_w, h_zone, scale_x, scale_y)

    def _emit_page_changed(self, page):
        self._current_page = page
        pages = list_pages(self.schema)
        no = int((page or {}).get("no", 0) or 0)
        count = len(pages)
        title = (page or {}).get("title", "").strip()
        tid = self._template_id_for_page(page)
        tname = self._template_name_by_id(tid) if tid > 0 else "-"
        self.lbPage.setText("%s / %s%s" % (no, count, (" - " + title) if title else ""))
        self.lbTemplate.setText(_tr("Template: {txt}").format(txt=(("%s (#%s)" % (tname, tid)) if tid > 0 else "-")))
        # Keep edit toolbar hidden by default to avoid duplicate top menus.
        self.tbEdit.setVisible(False)
        self._sync_page_settings_ui(page)
        self._refresh_page_list(selected_no=no)
        _refresh_panel(select_page_no=no)
        if callable(self._on_page_changed):
            self._on_page_changed(page)

    def _render_page(self, page, keep_view=False):
        if not page:
            return
        w, h = self._page_size_mm(page)
        view_transform = None
        h_scroll = None
        v_scroll = None
        if keep_view:
            try:
                view_transform = QtGui.QTransform(self.view.transform())
                h_scroll = int(self.view.horizontalScrollBar().value())
                v_scroll = int(self.view.verticalScrollBar().value())
            except Exception:
                view_transform = None
        self.scene.clear()
        self._setup_scene_base(w, h)
        pen = QtGui.QPen(QtCore.Qt.black)
        pen.setWidthF(0.4)
        self.scene.addRect(0, 0, w, h, pen)

        vis = self._page_visual_settings(page)
        inner = self._schema_inner_rect(w, h, vis=vis)
        band_left = float(vis.get("band_left", _SCHEMA_VISUAL_DEFAULTS["band_left"])) if vis.get("band_left_on", True) else 0.0
        band_right = float(vis.get("band_right", _SCHEMA_VISUAL_DEFAULTS["band_right"])) if vis.get("band_right_on", True) else 0.0
        band_bottom = float(vis.get("band_bottom", _SCHEMA_VISUAL_DEFAULTS["band_bottom"])) if vis.get("band_bottom_on", True) else 0.0
        band_top = float(vis.get("band_top", _SCHEMA_VISUAL_DEFAULTS["band_top"])) if vis.get("band_top_on", True) else 0.0
        template_anchor = str(vis.get("template_anchor", "bottom") or "bottom")
        template_inside = bool(vis.get("template_inside_frame", False))
        # Template width: either full inner width or inside band boundaries.
        if template_inside:
            template_origin = (inner.left() + band_left, inner.bottom() + band_bottom)
            template_inner_w = max(1.0, inner.width() - band_left - band_right)
        else:
            template_origin = (inner.left(), inner.bottom() + band_bottom)
            template_inner_w = max(1.0, inner.width())
        template_inner_h = max(1.0, inner.height() - band_bottom - band_top)

        template_h = 0.0
        try:
            template_h = self._template_zone_height(page, template_inner_w, template_inner_h)
        except Exception:
            template_h = 0.0
        self._draw_schema_grid_and_bands(page, w, h, vis=vis, template_h=template_h)
        self._draw_template_zone(page, w, h, origin=template_origin, inner_w=template_inner_w, inner_h=template_inner_h, anchor=template_anchor)

        if keep_view and view_transform is not None:
            try:
                self.view.setTransform(view_transform)
                if h_scroll is not None:
                    self.view.horizontalScrollBar().setValue(h_scroll)
                if v_scroll is not None:
                    self.view.verticalScrollBar().setValue(v_scroll)
            except Exception:
                pass
        else:
            self.zoom_fit()

    def load_page(self, page_ref=None):
        if page_ref is None:
            page = get_active_page(self.doc, self.schema)
        else:
            page = set_active_page(self.doc, self.schema, page_ref)
        if not page:
            return
        self._render_page(page, keep_view=False)
        self._emit_page_changed(page)

    def _reload_after_mutation(self, target_page_no=None):
        try:
            self.doc.recompute()
        except Exception:
            pass
        self.load_page(target_page_no)

    def _on_page_list_selected(self):
        if self._updating_list:
            return
        page_no = self._selected_page_no()
        if page_no:
            self.load_page(page_no)

    def _on_page_settings_changed(self, _value):
        if self._updating_page_settings:
            return
        current = get_active_page(self.doc, self.schema)
        if not current:
            return
        fmt = self.cbFormat.currentText()
        ori = str(self.cbOrientation.currentData(QtCore.Qt.UserRole) or "portrait")
        page = set_page_size(self.doc, self.schema, current["no"], fmt, ori)
        self._reload_after_mutation((page or {}).get("no"))


class SchemaDesignerHost(QtWidgets.QWidget):
    def __init__(self, doc, schema, parent=None):
        super().__init__(parent)
        self.doc = doc
        self.schema = schema
        self._pages = []
        self._page_map = []
        self._designer = None
        self._context_mode = "start"
        self._active_page_no = None
        self._view_state_autosave_timer = QtCore.QTimer(self)
        self._view_state_autosave_timer.setSingleShot(True)
        self._view_state_autosave_timer.timeout.connect(self._persist_designer_payload)
        self._backup_timer = QtCore.QTimer(self)
        self._backup_timer.setInterval(int(_BACKUP_INTERVAL_MS))
        self._backup_timer.timeout.connect(self._on_backup_timer)
        self._backup_last_sig = ""
        self._backup_change_count = 0
        self._backup_last_write_ts = 0.0
        self._backup_restore_prompted_seq = 0
        self._saved_project_sig = ""

        root = QtWidgets.QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        top = QtWidgets.QWidget(self)
        top_layout = QtWidgets.QVBoxLayout(top)
        top_layout.setContentsMargins(6, 4, 6, 2)
        top_layout.setSpacing(2)

        self._info_wrap = QtWidgets.QWidget(top)
        info_layout = QtWidgets.QHBoxLayout(self._info_wrap)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(12)
        self.lbProjectInfo = QtWidgets.QLabel("", self._info_wrap)
        self.lbSchemaInfo = QtWidgets.QLabel("", self._info_wrap)
        info_layout.addWidget(self.lbProjectInfo, 0)
        info_layout.addWidget(self.lbSchemaInfo, 0)
        info_layout.addStretch(1)
        top_layout.addWidget(self._info_wrap)

        self.tbMaster = QtWidgets.QToolBar(top)
        self.tbMaster.setToolButtonStyle(QtCore.Qt.ToolButtonTextOnly)
        self.tbMaster.setMovable(False)
        self.tbMaster.setFloatable(False)
        self.tbMaster.setIconSize(QtCore.QSize(0, 0))
        top_layout.addWidget(self.tbMaster)

        self.tbContext = QtWidgets.QToolBar(top)
        self.tbContext.setToolButtonStyle(QtCore.Qt.ToolButtonTextOnly)
        self.tbContext.setMovable(False)
        self.tbContext.setFloatable(False)
        self.tbContext.setIconSize(QtCore.QSize(0, 0))
        top_layout.addWidget(self.tbContext)

        root.addWidget(top, 0)

        left = QtWidgets.QWidget(self)
        left.setObjectName("SchemaDesignerPagesPanel")
        left.setMinimumWidth(220)
        left.setMaximumWidth(320)
        left_layout = QtWidgets.QVBoxLayout(left)
        left_layout.setContentsMargins(8, 8, 8, 8)
        left_layout.setSpacing(6)

        self.lbPages = QtWidgets.QLabel(_tr("Seiten"), left)
        left_layout.addWidget(self.lbPages, 0)
        self._updating_list = False
        self.listPages = PageListWidget(left)
        self.listPages.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.listPages.setMinimumWidth(200)
        self.listPages.setUniformItemSizes(True)
        self.listPages.setDragEnabled(True)
        self.listPages.setAcceptDrops(True)
        self.listPages.setDropIndicatorShown(True)
        self.listPages.setDefaultDropAction(QtCore.Qt.MoveAction)
        self.listPages.setDragDropMode(QtWidgets.QAbstractItemView.InternalMove)
        self.listPages.setDragDropOverwriteMode(False)
        self.listPages.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        left_layout.addWidget(self.listPages, 1)

        self.designerWrap = QtWidgets.QWidget(self)
        self.designerLayout = QtWidgets.QVBoxLayout(self.designerWrap)
        self.designerLayout.setContentsMargins(0, 0, 0, 0)
        self.designerLayout.setSpacing(0)

        body = QtWidgets.QWidget(self)
        body_layout = QtWidgets.QHBoxLayout(body)
        body_layout.setContentsMargins(0, 0, 0, 0)
        body_layout.setSpacing(0)
        body_layout.addWidget(left, 0)
        body_layout.addWidget(self.designerWrap, 1)
        root.addWidget(body, 1)

        self.listPages.currentRowChanged.connect(self._on_page_selected)
        self.listPages.itemDoubleClicked.connect(lambda _item: self._open_selected_page())
        self.listPages.customContextMenuRequested.connect(self._on_page_list_context_menu)
        self.listPages.on_reordered = self._on_page_list_reordered

        self._build_master_toolbar()
        self._build_context_toolbar()

        self.refresh_pages()
        try:
            self._backup_timer.start()
        except Exception:
            pass
        self._check_local_backup_restore()
        self._saved_project_sig = self._current_project_signature(persist=False)

    def _build_master_toolbar(self):
        self.tbMaster.clear()
        self.actSaveProject = self.tbMaster.addAction(_icon("save_db.svg"), _tr("Projekt speichern"))
        self.actSaveProject.triggered.connect(self._on_save_project)
        self.tbMaster.addSeparator()
        self.actSavePage = self.tbMaster.addAction(_icon("save_db.svg"), _tr("Seite speichern"))
        self.actSavePage.triggered.connect(self.save_current_page)
        self.tbMaster.setVisible(True)

    def _build_context_toolbar(self):
        self.tbContext.clear()
        if self._context_mode == "start":
            self.tbContext.setVisible(False)
            return
        self.tbContext.setVisible(True)

    def _set_context_mode(self, mode):
        self._context_mode = str(mode or "start")
        self._build_context_toolbar()

    def _on_new_project(self):
        QtWidgets.QMessageBox.information(self, _tr("Projekt"), _tr("Neues Projekt ist noch nicht implementiert."))

    def _on_open_project(self):
        QtWidgets.QMessageBox.information(self, _tr("Projekt"), _tr("Projekt oeffnen ist noch nicht implementiert."))

    def _on_save_project(self):
        self._persist_designer_payload()
        self._save_schema_to_db()

    def _current_project_signature(self, persist=True):
        if not (self.doc and self.schema):
            return ""
        if persist:
            try:
                self._persist_designer_payload()
            except Exception:
                pass
        try:
            snap = self._build_backup_snapshot()
            return str(self._backup_signature(snap) or "")
        except Exception:
            return ""

    def confirm_close_if_dirty(self):
        current_sig = self._current_project_signature(persist=True)
        saved_sig = str(getattr(self, "_saved_project_sig", "") or "")
        if not current_sig or (saved_sig and current_sig == saved_sig):
            return True
        msg = QtWidgets.QMessageBox(self)
        msg.setIcon(QtWidgets.QMessageBox.Warning)
        msg.setWindowTitle(_tr("Ungespeicherte Aenderungen"))
        msg.setText(_tr("Es gibt ungespeicherte Aenderungen im aktiven Projekt."))
        msg.setInformativeText(_tr("Vor dem Schliessen speichern?"))
        bt_save = msg.addButton(_tr("Speichern"), QtWidgets.QMessageBox.AcceptRole)
        bt_discard = msg.addButton(_tr("Nicht speichern"), QtWidgets.QMessageBox.DestructiveRole)
        bt_cancel = msg.addButton(_tr("Abbrechen"), QtWidgets.QMessageBox.RejectRole)
        msg.setDefaultButton(bt_save)
        msg.exec_()
        clicked = msg.clickedButton()
        if clicked == bt_cancel or clicked is None:
            return False
        if clicked == bt_discard:
            return True
        ok = bool(self._save_schema_to_db())
        if ok:
            self._saved_project_sig = self._current_project_signature(persist=False)
        return ok

    def _on_new_schema(self):
        try:
            from sgk_library.elektro.commands.schema_init import create_next_schema_and_activate
        except Exception:
            QtWidgets.QMessageBox.warning(self, _tr("Schema"), _tr("Schema-Erstellung nicht verfuegbar."))
            return
        ok, msg = create_next_schema_and_activate(self.doc)
        if not ok:
            QtWidgets.QMessageBox.warning(self, _tr("Schema"), _tr("Fehler: {msg}").format(msg=str(msg)))
            return
        try:
            schema = get_active_schema(self.doc, prefer_selection=True)
            if schema:
                self.schema = schema
        except Exception:
            pass
        self.refresh_pages()
        self._update_title_labels()

    def _on_new_plan(self):
        try:
            from sgk_library.elektro.commands.schema_init import create_next_schema_and_activate
        except Exception:
            QtWidgets.QMessageBox.warning(self, _tr("Plan"), _tr("Plan-Erstellung nicht verfuegbar."))
            return
        ok, msg = create_next_schema_and_activate(self.doc)
        if not ok:
            QtWidgets.QMessageBox.warning(self, _tr("Plan"), _tr("Fehler: {msg}").format(msg=str(msg)))
            return
        try:
            schema = get_active_schema(self.doc, prefer_selection=True)
            if schema:
                try:
                    schema.SGK_schema_type = "plan"
                except Exception:
                    pass
                self.schema = schema
        except Exception:
            pass
        self.refresh_pages()
        self._update_title_labels()

    def _on_new_disposition(self):
        QtWidgets.QMessageBox.information(self, _tr("Disposition"), _tr("Neue Disposition ist noch nicht implementiert."))

    def refresh_pages(self, select_page_no=None):
        self._persist_designer_payload()
        self._updating_list = True
        self.listPages.blockSignals(True)
        self.listPages.clear()
        self._pages = list_pages(self.schema) if self.schema else []
        self._page_map = []
        for page in self._pages:
            no = int(page.get("no", 0) or 0)
            item = QtWidgets.QListWidgetItem()
            item.setData(QtCore.Qt.UserRole, no)
            widget = self._make_page_row_widget(page, no)
            item.setSizeHint(widget.sizeHint())
            self.listPages.addItem(item)
            self.listPages.setItemWidget(item, widget)
            self._page_map.append(no)
        self.listPages.blockSignals(False)
        self._updating_list = False
        if select_page_no is None:
            active = get_active_page(self.doc, self.schema) if self.schema else None
            select_page_no = int((active or {}).get("no", 0) or 0)
        if select_page_no:
            try:
                idx = self._page_map.index(int(select_page_no))
                self.listPages.setCurrentRow(idx)
            except Exception:
                pass
        self._update_title_labels()

    def load_page(self, page_no=None):
        self._persist_designer_payload()
        if page_no is not None:
            set_active_page(self.doc, self.schema, page_no)
        self.refresh_pages(select_page_no=page_no)
        self._open_selected_page()
        self._update_title_labels()

    def _current_page_no(self):
        item = self.listPages.currentItem()
        if not item:
            return None
        try:
            page_no = int(item.data(QtCore.Qt.UserRole) or 0)
        except Exception:
            page_no = 0
        return page_no if page_no > 0 else None

    def _ordered_page_nos(self):
        out = []
        for i in range(self.listPages.count()):
            item = self.listPages.item(i)
            if not item:
                continue
            try:
                page_no = int(item.data(QtCore.Qt.UserRole) or 0)
            except Exception:
                page_no = 0
            if page_no > 0:
                out.append(page_no)
        return out

    def _item_for_widget(self, widget):
        if widget is None:
            return None
        for i in range(self.listPages.count()):
            item = self.listPages.item(i)
            if item and self.listPages.itemWidget(item) is widget:
                return item
        return None

    def _page_no_for_widget(self, widget):
        item = self._item_for_widget(widget)
        if item is None:
            return None
        try:
            self.listPages.setCurrentItem(item)
        except Exception:
            pass
        try:
            page_no = int(item.data(QtCore.Qt.UserRole) or 0)
        except Exception:
            page_no = 0
        return page_no if page_no > 0 else None

    def _select_page_by_no(self, page_no):
        try:
            idx = self._page_map.index(int(page_no))
            self.listPages.setCurrentRow(idx)
        except Exception:
            pass

    def _make_page_row_widget(self, page, page_no):
        wrap = QtWidgets.QWidget(self.listPages)
        lay = QtWidgets.QHBoxLayout(wrap)
        lay.setContentsMargins(4, 0, 4, 0)
        lay.setSpacing(6)

        page_label = str(page.get("name", "") or ("Page%03d" % int(page_no)))
        title_label = str(page.get("title", "") or "")
        if not title_label:
            title_label = _tr("Titel")

        lb_page = QtWidgets.QLabel(page_label, wrap)
        lb_title = QtWidgets.QLabel(title_label, wrap)
        lb_title.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Preferred)
        for lb in (lb_page, lb_title):
            try:
                lb.setAttribute(QtCore.Qt.WA_TransparentForMouseEvents, True)
            except Exception:
                pass

        btn_add = QtWidgets.QToolButton(wrap)
        btn_add.setIcon(_icon("sgk_page_add.svg"))
        btn_add.setToolButtonStyle(QtCore.Qt.ToolButtonIconOnly)
        btn_del = QtWidgets.QToolButton(wrap)
        btn_del.setIcon(_icon("sgk_page_del.svg"))
        btn_del.setToolButtonStyle(QtCore.Qt.ToolButtonIconOnly)
        btn_copy = QtWidgets.QToolButton(wrap)
        btn_copy.setIcon(_icon("sgk_page_copy.svg"))
        btn_copy.setToolButtonStyle(QtCore.Qt.ToolButtonIconOnly)

        for btn in (btn_add, btn_del, btn_copy):
            try:
                btn.setIconSize(QtCore.QSize(16, 16))
            except Exception:
                pass
        btn_add.setToolTip(_tr("Seite einfuegen"))
        btn_del.setToolTip(_tr("Seite loeschen"))
        btn_copy.setToolTip(_tr("Seite kopieren"))

        btn_add.clicked.connect(lambda _=False, w=wrap: self._insert_page_after(self._page_no_for_widget(w)))
        btn_del.clicked.connect(lambda _=False, w=wrap: self._delete_page_no(self._page_no_for_widget(w)))
        btn_copy.clicked.connect(lambda _=False, w=wrap: self._copy_page_no(self._page_no_for_widget(w)))

        lay.addWidget(lb_page, 0)
        lay.addWidget(lb_title, 1)
        lay.addWidget(btn_add, 0)
        lay.addWidget(btn_del, 0)
        lay.addWidget(btn_copy, 0)
        return wrap

    def _persist_designer_payload(self):
        if not (self.doc and self.schema):
            return
        if not self._designer:
            return
        if not self._active_page_no:
            try:
                self._active_page_no = self._current_page_no()
            except Exception:
                pass
        if not self._active_page_no:
            return
        self._designer_view_state = self._capture_designer_view_state()
        try:
            payload = self._designer.result_payload()
            if not isinstance(payload, dict):
                return
            payload.pop("save_mode", None)
        except Exception:
            return
        try:
            view_state_enabled = bool(getattr(self._designer, "_view_state_enabled", True))
            if view_state_enabled and isinstance(self._designer_view_state, dict):
                payload["view_state"] = dict(self._designer_view_state)
            else:
                payload.pop("view_state", None)
        except Exception:
            pass
        payload = self._json_safe_payload(payload)
        try:
            from sgk_library.elektro.commands.schema_pages import update_page_payload
            update_page_payload(self.doc, self.schema, int(self._active_page_no), {"designer_payload": payload})
            for page in (self._pages or []):
                try:
                    if int(page.get("no", 0) or 0) == int(self._active_page_no):
                        page["designer_payload"] = payload
                        break
                except Exception:
                    continue
            try:
                self._pages = list_pages(self.schema) if self.schema else self._pages
            except Exception:
                pass
        except Exception:
            pass
        self._backup_note_change_and_maybe_write(force=False)

    def _json_safe_payload(self, payload):
        def _default(o):
            try:
                if isinstance(o, QtCore.QPointF):
                    return {"x": float(o.x()), "y": float(o.y())}
            except Exception:
                pass
            try:
                if isinstance(o, QtCore.QRectF):
                    return {"x": float(o.x()), "y": float(o.y()), "w": float(o.width()), "h": float(o.height())}
            except Exception:
                pass
            try:
                if isinstance(o, (set, tuple)):
                    return list(o)
            except Exception:
                pass
            return str(o)

        try:
            txt = json.dumps(payload, ensure_ascii=True, separators=(",", ":"), default=_default)
            data = json.loads(txt)
            if isinstance(data, dict):
                return data
        except Exception:
            pass
        return dict(payload or {})

    def _backup_dir_for_schema(self):
        try:
            base = QtCore.QStandardPaths.writableLocation(QtCore.QStandardPaths.AppDataLocation)
        except Exception:
            base = ""
        if not str(base or "").strip():
            base = os.path.join(os.path.expanduser("~"), ".sgk_library")
        safe = lambda s: re.sub(r"[^A-Za-z0-9_.-]+", "_", str(s or "").strip())[:80] or "x"
        doc_name = safe(getattr(self.doc, "Name", "doc"))
        schema_guid = safe(getattr(self.schema, "SGK_schema_guid", "schema"))
        path = os.path.join(str(base), "schema_backups", "{}__{}".format(doc_name, schema_guid))
        return path

    def _backup_latest_seq(self, backup_dir):
        try:
            names = os.listdir(backup_dir)
        except Exception:
            return 0
        best = 0
        for n in names:
            m = re.match(r"^backup_(\d+)\.json$", str(n or ""))
            if not m:
                continue
            try:
                seq = int(m.group(1) or 0)
            except Exception:
                seq = 0
            if seq > best:
                best = seq
        return int(best)

    def _build_backup_snapshot(self):
        pages = list_pages(self.schema) if self.schema else []
        schema_doc = ensure_schema_document(self.doc, self.schema) if (self.doc and self.schema) else None
        out = {
            "version": 1,
            "created_ts": float(time.time()),
            "doc_name": str(getattr(self.doc, "Name", "") or ""),
            "schema_guid": str(getattr(self.schema, "SGK_schema_guid", "") or ""),
            "active_page_no": int(getattr(self, "_active_page_no", 0) or 0),
            "pages": list(pages or []),
            "pages_json": str(getattr(schema_doc, "SGK_pages_json", "") or "") if schema_doc is not None else "",
            "schema_visual_json": str(getattr(schema_doc, "SGK_schema_visual_json", "{}") or "{}") if schema_doc is not None else "{}",
            "schema_global_vars_json": str(getattr(schema_doc, "SGK_schema_global_vars_json", "{}") or "{}") if schema_doc is not None else "{}",
            "tb_master_vars_json": str(getattr(schema_doc, "SGK_tb_master_vars_json", "{}") or "{}") if schema_doc is not None else "{}",
            "tb_master_template_id": int(getattr(schema_doc, "SGK_tb_master_template_id", 0) or 0) if schema_doc is not None else 0,
        }
        return out

    def _backup_signature(self, snapshot):
        try:
            payload = json.dumps(snapshot, ensure_ascii=True, separators=(",", ":"), sort_keys=True)
        except Exception:
            payload = str(snapshot)
        return hashlib.sha1(payload.encode("utf-8", errors="replace")).hexdigest()

    def _write_local_backup(self):
        if not (self.doc and self.schema):
            return False
        backup_dir = self._backup_dir_for_schema()
        try:
            os.makedirs(backup_dir, exist_ok=True)
        except Exception:
            return False
        seq = self._backup_latest_seq(backup_dir) + 1
        snapshot = self._build_backup_snapshot()
        snapshot["seq"] = int(seq)
        path = os.path.join(backup_dir, "backup_{:06d}.json".format(int(seq)))
        tmp = path + ".tmp"
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(snapshot, f, ensure_ascii=True, separators=(",", ":"), indent=2)
            os.replace(tmp, path)
        except Exception:
            try:
                if os.path.isfile(tmp):
                    os.remove(tmp)
            except Exception:
                pass
            return False
        # Keep only last 120 backups per schema.
        try:
            names = sorted(
                [n for n in os.listdir(backup_dir) if re.match(r"^backup_(\d+)\.json$", str(n or ""))],
                key=lambda n: int(re.match(r"^backup_(\d+)\.json$", str(n)).group(1)),
            )
            if len(names) > 120:
                for n in names[: len(names) - 120]:
                    try:
                        os.remove(os.path.join(backup_dir, n))
                    except Exception:
                        pass
        except Exception:
            pass
        self._backup_last_write_ts = float(time.time())
        return True

    def _backup_note_change_and_maybe_write(self, force=False):
        if not (self.doc and self.schema):
            return
        try:
            snapshot = self._build_backup_snapshot()
            sig = self._backup_signature(snapshot)
        except Exception:
            return
        if sig != str(getattr(self, "_backup_last_sig", "") or ""):
            self._backup_last_sig = str(sig)
            self._backup_change_count = int(getattr(self, "_backup_change_count", 0) or 0) + 1
        now_ts = float(time.time())
        min_dt = float(_BACKUP_MIN_WRITE_DT_SEC)
        due_changes = int(getattr(self, "_backup_change_count", 0) or 0) >= int(_BACKUP_CHANGE_THRESHOLD)
        due_time = (now_ts - float(getattr(self, "_backup_last_write_ts", 0.0) or 0.0)) >= min_dt
        if bool(force) or (due_changes and due_time):
            if self._write_local_backup():
                self._backup_change_count = 0

    def _on_backup_timer(self):
        self._persist_designer_payload()
        self._backup_note_change_and_maybe_write(force=True)

    def _load_backup_snapshot(self, seq):
        backup_dir = self._backup_dir_for_schema()
        path = os.path.join(backup_dir, "backup_{:06d}.json".format(int(seq)))
        if not os.path.isfile(path):
            return None
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else None
        except Exception:
            return None

    def _check_local_backup_restore(self):
        if not (self.doc and self.schema):
            return
        schema_doc = ensure_schema_document(self.doc, self.schema)
        if schema_doc is None:
            return
        backup_dir = self._backup_dir_for_schema()
        latest = self._backup_latest_seq(backup_dir)
        if latest <= 0:
            return
        try:
            applied_no = int(getattr(schema_doc, "SGK_backup_applied_no", 0) or 0)
        except Exception:
            applied_no = 0
        if int(latest) <= int(applied_no):
            return
        if int(getattr(self, "_backup_restore_prompted_seq", 0) or 0) >= int(latest):
            return
        self._backup_restore_prompted_seq = int(latest)
        ans = QtWidgets.QMessageBox.question(
            self,
            _tr("Backup gefunden"),
            _tr("Lokales Backup #{no} ist neuer als der aktuelle Stand. Wiederherstellen?").format(no=int(latest)),
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.Yes,
        )
        if ans != QtWidgets.QMessageBox.Yes:
            return
        snap = self._load_backup_snapshot(int(latest))
        if not isinstance(snap, dict):
            return
        try:
            pages_json = str(snap.get("pages_json", "") or "")
            if pages_json.strip():
                schema_doc.SGK_pages_json = pages_json
            elif isinstance(snap.get("pages"), list):
                schema_doc.SGK_pages_json = json.dumps(list(snap.get("pages") or []), ensure_ascii=True, separators=(",", ":"))
            schema_doc.SGK_schema_visual_json = str(snap.get("schema_visual_json", "{}") or "{}")
            schema_doc.SGK_schema_global_vars_json = str(snap.get("schema_global_vars_json", "{}") or "{}")
            schema_doc.SGK_tb_master_vars_json = str(snap.get("tb_master_vars_json", "{}") or "{}")
            try:
                schema_doc.SGK_tb_master_template_id = int(snap.get("tb_master_template_id", 0) or 0)
            except Exception:
                pass
            schema_doc.SGK_backup_applied_no = int(latest)
            try:
                self.doc.recompute()
            except Exception:
                pass
            self.refresh_pages(select_page_no=int(snap.get("active_page_no", 1) or 1))
            self._open_selected_page()
        except Exception:
            pass

    def _capture_designer_view_state(self):
        dlg = self._designer
        if dlg is None:
            return None
        if not bool(getattr(dlg, "_view_state_enabled", True)):
            return None
        state = {}
        try:
            state["show_grid"] = bool(getattr(dlg, "_show_grid", True))
            state["show_axes"] = bool(getattr(dlg, "_show_axes", True))
            state["show_constraints"] = bool(getattr(dlg, "_show_constraints_overlay", True))
            state["snap_enabled"] = bool(getattr(dlg, "_shape_snap_enabled", True))
            state["snap_hud_enabled"] = bool(getattr(dlg, "_snap_hud_enabled", True))
            state["snap_hud_pos"] = str(getattr(dlg, "_snap_hud_pos", "tr") or "tr")
            state["snap_tol"] = int(getattr(dlg, "_shape_snap_px_threshold", 5) or 5)
            state["mouse_hud"] = bool(getattr(dlg, "_mouse_hud_enabled", True))
            state["minimap_enabled"] = bool(getattr(dlg, "_minimap_enabled", False))
            state["minimap_size"] = str(getattr(dlg, "_minimap_size_key", "M") or "M")
            state["show_vars"] = bool(getattr(dlg, "_show_vars", False))
        except Exception:
            pass
        try:
            preview = getattr(dlg, "preview", None)
            if preview is not None:
                tr = preview.transform()
                state["zoom"] = float(tr.m11())
                try:
                    center = preview.mapToScene(preview.viewport().rect().center())
                    state["center"] = (float(center.x()), float(center.y()))
                except Exception:
                    pass
        except Exception:
            pass
        return state if state else None

    def _queue_view_state_autosave(self):
        if not self._designer or not self._active_page_no:
            return
        if not bool(getattr(self._designer, "_view_state_enabled", True)):
            return
        try:
            self._view_state_autosave_timer.stop()
        except Exception:
            pass
        try:
            self._view_state_autosave_timer.start(250)
        except Exception:
            self._persist_designer_payload()

    def _apply_designer_view_state(self, dlg, state):
        if dlg is None or not isinstance(state, dict):
            return
        if not bool(getattr(dlg, "_view_state_enabled", True)):
            return

        def _set_checked(widget, value):
            if widget is None:
                return
            try:
                widget.blockSignals(True)
                widget.setChecked(bool(value))
            except Exception:
                pass
            finally:
                try:
                    widget.blockSignals(False)
                except Exception:
                    pass

        if "show_grid" in state:
            try:
                dlg._show_grid = bool(state.get("show_grid"))
            except Exception:
                pass
            _set_checked(getattr(dlg, "btnShowGrid", None), state.get("show_grid"))
            _set_checked(getattr(dlg, "btnRibbonGridToggle", None), state.get("show_grid"))
        if "show_axes" in state:
            try:
                dlg._show_axes = bool(state.get("show_axes"))
            except Exception:
                pass
            _set_checked(getattr(dlg, "btnShowAxes", None), state.get("show_axes"))
            _set_checked(getattr(dlg, "btnRibbonAxisToggle", None), state.get("show_axes"))
        if "show_constraints" in state:
            try:
                dlg._show_constraints_overlay = bool(state.get("show_constraints"))
            except Exception:
                pass
            _set_checked(getattr(dlg, "btnShowConstr", None), state.get("show_constraints"))
            _set_checked(getattr(dlg, "btnRibbonConstrToggle", None), state.get("show_constraints"))
        if "snap_enabled" in state:
            try:
                dlg._shape_snap_enabled = bool(state.get("snap_enabled"))
            except Exception:
                pass
            _set_checked(getattr(dlg, "btnShapeSnap", None), state.get("snap_enabled"))
            _set_checked(getattr(dlg, "btnRibbonSnapToggle", None), state.get("snap_enabled"))
            _set_checked(getattr(dlg, "btnRibbonDrawSnapToggle", None), state.get("snap_enabled"))
        if "snap_hud_enabled" in state:
            try:
                dlg._snap_hud_enabled = bool(state.get("snap_hud_enabled"))
            except Exception:
                pass
            _set_checked(getattr(dlg, "btnSnapHud", None), state.get("snap_hud_enabled"))
            _set_checked(getattr(dlg, "btnRibbonHudToggle", None), state.get("snap_hud_enabled"))
            _set_checked(getattr(dlg, "btnRibbonDrawHudToggle", None), state.get("snap_hud_enabled"))
        if "snap_tol" in state:
            try:
                if getattr(dlg, "spSnapTol", None) is not None:
                    dlg.spSnapTol.setValue(int(state.get("snap_tol", 5)))
            except Exception:
                pass
        if "mouse_hud" in state:
            try:
                dlg._mouse_hud_enabled = bool(state.get("mouse_hud"))
            except Exception:
                pass
            _set_checked(getattr(dlg, "aMouseHudToggle", None), state.get("mouse_hud"))
        if "minimap_enabled" in state:
            try:
                dlg._minimap_enabled = bool(state.get("minimap_enabled"))
            except Exception:
                pass
            _set_checked(getattr(dlg, "aMiniMapToggle", None), state.get("minimap_enabled"))
            try:
                if getattr(dlg, "_mini_wrap", None) is not None:
                    dlg._mini_wrap.setVisible(bool(dlg._minimap_enabled))
                if bool(dlg._minimap_enabled):
                    dlg._redraw_minimap()
                else:
                    if getattr(dlg, "_mini_scene", None) is not None:
                        dlg._mini_scene.clear()
            except Exception:
                pass
        if "minimap_size" in state:
            try:
                key = str(state.get("minimap_size") or "M")
                if getattr(dlg, "cbMiniSize", None) is not None:
                    for i in range(dlg.cbMiniSize.count()):
                        if str(dlg.cbMiniSize.itemData(i, QtCore.Qt.UserRole) or "") == key:
                            dlg.cbMiniSize.setCurrentIndex(i)
                            break
            except Exception:
                pass
        if "snap_hud_pos" in state:
            try:
                dlg._snap_hud_pos = str(state.get("snap_hud_pos") or "tr").strip().lower()
                dlg._sync_hud_pos_buttons(dlg._snap_hud_pos)
            except Exception:
                pass
        if "show_vars" in state:
            try:
                dlg._show_vars = bool(state.get("show_vars"))
            except Exception:
                pass
            _set_checked(getattr(dlg, "chkShowVars", None), state.get("show_vars"))

        try:
            dlg._redraw_preview()
        except Exception:
            pass

        try:
            preview = getattr(dlg, "preview", None)
            if preview is not None and "zoom" in state:
                zoom = float(state.get("zoom") or 1.0)
                if zoom > 0:
                    preview.resetTransform()
                    preview.scale(zoom, zoom)
                if "center" in state:
                    cx, cy = state.get("center", (None, None))
                    if cx is not None and cy is not None:
                        preview.centerOn(QtCore.QPointF(float(cx), float(cy)))
        except Exception:
            pass
        try:
            dlg._on_preview_view_changed()
        except Exception:
            pass

    def _on_designer_settings_changed(self):
        if not (self.doc and self.schema):
            return
        self._persist_designer_payload()
        try:
            current = get_active_page(self.doc, self.schema)
        except Exception:
            current = None
        if not current:
            return
        self._render_page(current, keep_view=True)

    def save_current_page(self):
        self._persist_designer_payload()
        self._save_schema_to_db()

    def save_all_pages(self):
        self._persist_designer_payload()
        self._save_schema_to_db()

    def _save_schema_to_db(self):
        try:
            from sgk_library.ui import project_db_save
            project_db_save.save_doc_to_db(self.doc)
            try:
                if self.doc and getattr(self.doc, "FileName", ""):
                    self.doc.save()
            except Exception:
                pass
            self._saved_project_sig = self._current_project_signature(persist=False)
            return True
        except Exception as exc:
            try:
                if self.doc and getattr(self.doc, "FileName", ""):
                    self.doc.save()
                    self._saved_project_sig = self._current_project_signature(persist=False)
                    return True
            except Exception:
                pass
            try:
                QtWidgets.QMessageBox.critical(self, _tr("DB Speichern fehlgeschlagen"), str(exc))
            except Exception:
                pass
            return False

    def _display_name(self, obj, fallback):
        if obj is None:
            return fallback
        for attr in ("Label", "Name"):
            try:
                val = getattr(obj, attr, None)
                if val:
                    return str(val)
            except Exception:
                continue
        return fallback

    def _update_title_labels(self):
        try:
            project_name = self._display_name(self.doc, _tr("Projekt"))
            schema_name = self._display_name(self.schema, _tr("Schema"))
            self.lbProjectInfo.setText(_tr("Projekt: {name}").format(name=project_name))
            self.lbSchemaInfo.setText(_tr("Schema: {name}").format(name=schema_name))
        except Exception:
            pass

    def _open_selected_page(self):
        self._designer_view_state = self._capture_designer_view_state()
        self._persist_designer_payload()
        page_no = self._current_page_no()
        if not page_no:
            return
        set_active_page(self.doc, self.schema, page_no)
        self._load_designer_for_page(page_no)
        self._active_page_no = int(page_no)

    def _load_designer_for_page(self, page_no):
        page_payload = None
        self._designer_view_state = None
        has_payload = False
        try:
            for p in (self._pages or []):
                if int(p.get("no", 0) or 0) == int(page_no):
                    page_payload = dict(p)
                    break
        except Exception:
            page_payload = None
        page_fmt = "A4"
        page_ori = "portrait"
        page_w_mm = 0.0
        page_h_mm = 0.0
        scale_override = None
        try:
            if isinstance(page_payload, dict):
                page_fmt = str(page_payload.get("format", page_payload.get("template", "A4")) or "A4").strip().upper()
                ori_raw = str(page_payload.get("orientation", "portrait") or "portrait").strip().lower()
                page_ori = "landscape" if ori_raw.startswith("land") else "portrait"
                page_w_mm = float(page_payload.get("w_mm", 0.0) or 0.0)
                page_h_mm = float(page_payload.get("h_mm", 0.0) or 0.0)
        except Exception:
            page_fmt = "A4"
            page_ori = "portrait"
            page_w_mm = 0.0
            page_h_mm = 0.0
        template_row = None
        fields = []
        if page_payload and isinstance(page_payload.get("designer_payload"), dict):
            try:
                has_payload = True
                payload = dict(page_payload.get("designer_payload") or {})
                view_state = payload.get("view_state")
                if isinstance(view_state, dict):
                    self._designer_view_state = dict(view_state)
                fields = list(payload.get("fields", []) or [])
                cols_spec = payload.get("cols_spec", "")
                rows_spec = payload.get("rows_spec", "")
                shapes = payload.get("shapes", [])
                constraints = payload.get("constraints", [])
                editor_settings = payload.get("editor_settings", {})
                if isinstance(editor_settings, dict):
                    editor_settings = dict(editor_settings)
                else:
                    editor_settings = {}
                editor_settings["workspace_page_format"] = page_fmt
                editor_settings["workspace_orientation"] = page_ori
                if str(editor_settings.get("workspace_scale_ratio", "") or "").strip():
                    scale_override = str(editor_settings.get("workspace_scale_ratio") or "").strip()
                else:
                    scale_override = "1:1"
                    editor_settings["workspace_scale_ratio"] = scale_override
                if not str(editor_settings.get("workspace_scale_ratio", "") or "").strip():
                    editor_settings["workspace_scale_ratio"] = "1:1"
                from sgk_library.elektro.importer import titleblock_importer as tb_importer
                xml_source = tb_importer._build_simple_xml(
                    payload.get("name", "Page") or "Page",
                    fields,
                    cols_spec=cols_spec,
                    rows_spec=rows_spec,
                    shapes=shapes,
                    constraints=constraints,
                    editor_settings=editor_settings,
                )
                template_row = {"id": 0, "name": payload.get("name", "Page"), "xml_source": xml_source, "source_file": ""}
            except Exception:
                template_row = None
                fields = []
        try:
            if template_row is None:
                tid = int(get_page_template_id(self.doc, self.schema, page_no) or 0)
            else:
                tid = 0
            if tid > 0:
                conn = None
                try:
                    conn = elec_db.connect()
                    template_row = tb_importer.get_template(conn, tid)
                    fields = tb_importer.get_template_fields(conn, tid) or []
                finally:
                    try:
                        if conn:
                            conn.close()
                    except Exception:
                        pass
        except Exception:
            template_row = None
        if not template_row:
            template_row = {"id": 0, "name": "Schema Designer", "xml_source": "", "source_file": ""}
        if scale_override is None:
            scale_override = "1:1"

        if self._designer is not None:
            self._designer.setParent(None)
            self._designer.deleteLater()
            self._designer = None

        designer_mode = "schema"
        try:
            schema_type = str(getattr(self.schema, "SGK_schema_type", "") or "").strip().lower()
            if schema_type == "plan":
                designer_mode = "plan"
        except Exception:
            pass
        dlg = TemplateEditorDialog(template_row, fields, parent=self.designerWrap, designer_mode=designer_mode)
        try:
            dlg._workspace_page_format = page_fmt
            dlg._workspace_orientation = page_ori
            if scale_override:
                dlg._workspace_scale_ratio = str(scale_override)
            if page_w_mm > 1e-6 and page_h_mm > 1e-6:
                dlg._parent_page_mm_override = (float(page_w_mm), float(page_h_mm))
            dlg._ignore_template_rel = True
            dlg._store_workspace_for_current_mode()
        except Exception:
            pass
        try:
            dlg._on_editor_settings_changed = self._on_designer_settings_changed
        except Exception:
            pass
        try:
            dlg._on_view_state_changed = self._queue_view_state_autosave
        except Exception:
            pass
        try:
            dlg._on_view_state_clear = self._clear_designer_view_state
        except Exception:
            pass
        try:
            dlg._redraw_preview()
            dlg._fit_preview_scene()
        except Exception:
            pass
        if (not has_payload) or not (isinstance(self._designer_view_state, dict) and "show_grid" in self._designer_view_state):
            try:
                dlg._on_show_grid_toggled(False)
            except Exception:
                pass
        self._apply_designer_view_state(dlg, self._designer_view_state)
        try:
            dlg._set_right_panel_visible(False)
        except Exception:
            pass
        try:
            dlg._set_left_panel_visible(False, mode="shape")
        except Exception:
            pass
        try:
            dlg.setWindowFlags(QtCore.Qt.Widget)
            dlg.setModal(False)
        except Exception:
            pass
        try:
            dlg.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        except Exception:
            pass
        self.designerLayout.addWidget(dlg, 1)
        try:
            dlg.show()
        except Exception:
            pass
        self._designer = dlg

    def _clear_designer_view_state(self):
        if not (self.doc and self.schema and self._active_page_no):
            return
        try:
            page_payload = {}
            target_page = None
            for p in (self._pages or []):
                try:
                    if int(p.get("no", 0) or 0) == int(self._active_page_no):
                        target_page = p
                        page_payload = dict(p.get("designer_payload") or {})
                        break
                except Exception:
                    continue
            if not isinstance(page_payload, dict):
                page_payload = {}
            page_payload.pop("view_state", None)
            from sgk_library.elektro.commands.schema_pages import update_page_payload
            update_page_payload(self.doc, self.schema, int(self._active_page_no), {"designer_payload": page_payload})
            if target_page is not None:
                target_page["designer_payload"] = page_payload
            self._designer_view_state = None
        except Exception:
            pass

    def _on_page_selected(self, _row):
        self._open_selected_page()

    def _on_add_page(self):
        if not (self.doc and self.schema):
            return
        page = append_page(self.doc, self.schema, title="")
        self.refresh_pages(select_page_no=(page or {}).get("no"))
        if page:
            self._load_designer_for_page(int(page.get("no", 0) or 0))

    def _insert_page_after(self, page_no):
        self._persist_designer_payload()
        if not (self.doc and self.schema and page_no):
            return
        page = insert_page(self.doc, self.schema, after_page_no=int(page_no), title="")
        self.refresh_pages(select_page_no=(page or {}).get("no"))
        if page:
            self._load_designer_for_page(int(page.get("no", 0) or 0))

    def _delete_page_no(self, page_no):
        self._persist_designer_payload()
        if not (self.doc and self.schema and page_no):
            return
        page = delete_page(self.doc, self.schema, page_no=int(page_no))
        self.refresh_pages(select_page_no=(page or {}).get("no"))
        if page:
            self._load_designer_for_page(int(page.get("no", 0) or 0))

    def _copy_page_no(self, page_no):
        self._persist_designer_payload()
        if not (self.doc and self.schema and page_no):
            return
        pages = list_pages(self.schema)
        page = copy_page(self.doc, self.schema, page_no=int(page_no), insert_after_no=len(pages))
        self.refresh_pages(select_page_no=(page or {}).get("no"))
        if page:
            self._load_designer_for_page(int(page.get("no", 0) or 0))

    def _edit_page_title(self, page_no):
        if not (self.doc and self.schema):
            return
        current = None
        try:
            current = list_pages(self.schema)
        except Exception:
            current = None
        title = ""
        if current:
            try:
                title = str(current[int(page_no) - 1].get("title", "") or "")
            except Exception:
                title = ""
        try:
            new_title, ok = QtWidgets.QInputDialog.getText(
                self,
                _tr("Seitentitel"),
                _tr("Titel:"),
                text=title,
            )
        except Exception:
            return
        if not ok:
            return
        page = set_page_title(self.doc, self.schema, int(page_no), new_title)
        self.refresh_pages(select_page_no=(page or {}).get("no"))
        if page:
            self._load_designer_for_page(int(page.get("no", 0) or 0))

    def _on_page_list_context_menu(self, pos):
        item = self.listPages.itemAt(pos)
        if item is not None:
            self.listPages.setCurrentItem(item)
        page_no = self._current_page_no()
        if not page_no:
            return
        menu = QtWidgets.QMenu(self.listPages)
        act_add = menu.addAction(_icon("sgk_page_add.svg"), _tr("Seite einfuegen"))
        act_del = menu.addAction(_icon("sgk_page_del.svg"), _tr("Seite loeschen"))
        act_copy = menu.addAction(_icon("sgk_page_copy.svg"), _tr("Seite kopieren"))
        menu.addSeparator()
        act_title = menu.addAction(_tr("Titel bearbeiten"))
        global_pos = self.listPages.mapToGlobal(pos)
        chosen = menu.exec_(global_pos) if hasattr(menu, "exec_") else menu.exec(global_pos)
        if chosen == act_add:
            self._insert_page_after(page_no)
        elif chosen == act_del:
            self._delete_page_no(page_no)
        elif chosen == act_copy:
            self._copy_page_no(page_no)
        elif chosen == act_title:
            self._edit_page_title(page_no)

    def _on_copy_page(self):
        if not (self.doc and self.schema):
            return
        pages = list_pages(self.schema)
        current = get_active_page(self.doc, self.schema)
        if not current:
            return
        try:
            new_page = copy_page(
                self.doc,
                self.schema,
                page_no=int(current.get("no", 1) or 1),
                insert_after_no=len(pages),
            )
        except Exception:
            new_page = None
        self.refresh_pages(select_page_no=(new_page or {}).get("no"))
        if new_page:
            self._load_designer_for_page(int(new_page.get("no", 0) or 0))

    def _on_delete_page(self):
        if not (self.doc and self.schema):
            return
        current_no = self._current_page_no()
        if not current_no:
            return
        page = delete_page(self.doc, self.schema, page_no=current_no)
        self.refresh_pages(select_page_no=(page or {}).get("no"))
        if page:
            self._load_designer_for_page(int(page.get("no", 0) or 0))

    def _on_prev_page(self):
        current_no = self._current_page_no()
        if not current_no:
            return
        ordered = self._ordered_page_nos()
        try:
            idx = ordered.index(int(current_no))
        except Exception:
            return
        if idx <= 0:
            return
        target_no = ordered[idx - 1]
        self.listPages.setCurrentRow(idx - 1)
        self._load_designer_for_page(int(target_no))

    def _on_next_page(self):
        current_no = self._current_page_no()
        if not current_no:
            return
        ordered = self._ordered_page_nos()
        try:
            idx = ordered.index(int(current_no))
        except Exception:
            return
        if idx >= len(ordered) - 1:
            return
        target_no = ordered[idx + 1]
        self.listPages.setCurrentRow(idx + 1)
        self._load_designer_for_page(int(target_no))

    def _on_page_list_reordered(self, ordered_nos):
        self._persist_designer_payload()
        if self._updating_list:
            return
        if not ordered_nos:
            return
        current = get_active_page(self.doc, self.schema)
        active_old_no = int((current or {}).get("no", 1) or 1)
        page = reorder_pages(self.doc, self.schema, ordered_nos, active_page_no=active_old_no)
        self.refresh_pages(select_page_no=(page or {}).get("no"))
        if page:
            self._load_designer_for_page(int(page.get("no", 0) or 0))

    def _on_page_context_menu(self, pos):
        item = self.pageList.itemAt(pos)
        if item is not None:
            self.pageList.setCurrentItem(item)
        page_no = self._selected_page_no()
        if not page_no:
            return

        menu = QtWidgets.QMenu(self.pageList)
        act_before = menu.addAction(_tr("Seite davor einfuegen"))
        act_after = menu.addAction(_tr("Seite danach einfuegen"))
        act_copy = menu.addAction(_tr("Seite kopieren"))
        act_rename = menu.addAction(_tr("Titel umbenennen"))
        menu.addSeparator()
        act_delete = menu.addAction(_tr("Seite loeschen"))
        global_pos = self.pageList.mapToGlobal(pos)
        chosen = menu.exec_(global_pos) if hasattr(menu, "exec_") else menu.exec(global_pos)
        if chosen == act_before:
            self.insert_page_before_current()
        elif chosen == act_after:
            self.insert_page_after_current()
        elif chosen == act_copy:
            self.copy_current_page()
        elif chosen == act_rename:
            self.rename_current_page()
        elif chosen == act_delete:
            self.delete_current_page()

    def _on_edit_sample_clicked(self):
        try:
            QtWidgets.QMessageBox.information(None, _tr("Schema Edit Toolbar"), _tr("Sample-Action ist aktiv."))
        except Exception:
            pass

    def _scene_in_template_zone(self, scene_pt):
        if self._template_zone_rect is None:
            return False
        try:
            return bool(self._template_zone_rect.contains(scene_pt))
        except Exception:
            return False

    def _on_scene_double_click(self, scene_pt):
        if not self._scene_in_template_zone(scene_pt):
            return False
        self._edit_current_template_variables()
        return True

    def _on_scene_context_menu(self, scene_pt, global_pos):
        if not self._scene_in_template_zone(scene_pt):
            return False
        menu = QtWidgets.QMenu(self.view)
        act_edit = menu.addAction(_tr("Template Variablen bearbeiten"))
        act_design = menu.addAction(_tr("Edit Template design"))
        act_remove = menu.addAction(_tr("Template entfernen"))
        chosen = menu.exec_(global_pos) if hasattr(menu, "exec_") else menu.exec(global_pos)
        if chosen == act_edit:
            self._edit_current_template_variables()
        elif chosen == act_design:
            self._edit_current_template_design()
        elif chosen == act_remove:
            self.remove_template_assignment_prompt()
        return True

    def _edit_current_template_variables(self):
        current = get_active_page(self.doc, self.schema)
        if not current:
            return
        tid = self._template_id_for_page(current)
        if tid <= 0:
            QtWidgets.QMessageBox.information(self, _tr("Template"), _tr("Der Seite ist noch kein Template zugewiesen."))
            return

        vars_from_template = []
        conn = None
        try:
            conn = elec_db.connect()
            vars_from_template = tb_importer.list_template_variables(conn, tid)
        except Exception:
            vars_from_template = []
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass

        state = get_effective_page_variables(self.doc, self.schema, current["no"])
        effective = dict(state.get("effective", {}) or {})
        for key in vars_from_template:
            effective.setdefault(str(key), "")

        dlg = TemplateVariablesDialog(effective, detached=bool(state.get("detached", False)), parent=self)
        if not (dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()):
            return

        result = dlg.values()
        page = set_page_template_variables(
            self.doc,
            self.schema,
            current["no"],
            result.get("values", {}),
            detached=bool(result.get("detached", False)),
        )
        self._reload_after_mutation((page or {}).get("no", current["no"]))

    def _edit_current_template_design(self):
        current = get_active_page(self.doc, self.schema)
        if not current:
            return
        tid = self._template_id_for_page(current)
        if tid <= 0:
            QtWidgets.QMessageBox.information(self, _tr("Template"), _tr("Der Seite ist noch kein Template zugewiesen."))
            return
        conn = None
        try:
            conn = elec_db.connect()
            tb_importer.ensure_field_style_columns(conn)
            template_row = tb_importer.get_template(conn, int(tid))
            fields = tb_importer.get_template_fields(conn, int(tid))
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, _tr("Template"), _tr("Template laden fehlgeschlagen:\n{err}").format(err=str(e)))
            return
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass
        if not template_row:
            QtWidgets.QMessageBox.warning(self, _tr("Template"), _tr("Template nicht gefunden."))
            return

        dlg = TemplateEditorDialog(template_row, fields, parent=self)
        if not (dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()):
            return
        payload = dlg.result_payload()
        mode = str(payload.get("save_mode", "revision") or "revision")
        conn = None
        try:
            conn = elec_db.connect()
            if mode == "overwrite":
                res = tb_importer.save_template_original(
                    conn,
                    template_id=int(tid),
                    name=payload.get("name", template_row.get("name", "Template")),
                    fields=payload.get("fields", []),
                    shapes=payload.get("shapes", []),
                    imported_from="SchemaMDIContext",
                    cols_spec=payload.get("cols_spec", ""),
                    rows_spec=payload.get("rows_spec", ""),
                    editor_settings=payload.get("editor_settings", {}),
                )
                target_tid = int(tid)
            else:
                res = tb_importer.save_template_revision(
                    conn,
                    base_template_id=int(tid),
                    new_name=payload.get("name", template_row.get("name", "Template")),
                    fields=payload.get("fields", []),
                    shapes=payload.get("shapes", []),
                    imported_from="SchemaMDIContext",
                    cols_spec=payload.get("cols_spec", ""),
                    rows_spec=payload.get("rows_spec", ""),
                    editor_settings=payload.get("editor_settings", {}),
                )
                target_tid = int(res.get("template_id", 0) or 0)
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, _tr("Template"), _tr("Speichern der Template-Revision fehlgeschlagen:\n{err}").format(err=str(e)))
            return
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass

        self._template_cache.pop(int(tid), None)
        if target_tid > 0:
            self._template_cache.pop(int(target_tid), None)
            if mode != "overwrite":
                conn = None
                try:
                    conn = elec_db.connect()
                    keys = tb_importer.list_template_variables(conn, int(target_tid))
                except Exception:
                    keys = []
                finally:
                    try:
                        if conn:
                            conn.close()
                    except Exception:
                        pass
                master = dict(get_master_template_variables(self.schema) or {})
                changed = False
                for key in keys:
                    if key not in master:
                        master[key] = ""
                        changed = True
                if changed:
                    set_master_template_variables(self.doc, self.schema, master)
                page = assign_titleblock(self.doc, self.schema, int(target_tid), mode="current", page_no=int(current.get("no", 1) or 1))
                self._reload_after_mutation((page or {}).get("no", current.get("no", 1)))
                return
        self._reload_after_mutation(int(current.get("no", 1) or 1))

    def open_template_selector(self):
        dlg = TemplateSelectDialog(elec_db.connect, parent=self)
        if not (dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()):
            return
        template_id = int(getattr(dlg, "selected_template_id", 0) or 0)
        if template_id <= 0:
            return
        self._assign_template_to_schema(template_id)

    def remove_template_assignment_prompt(self):
        current = get_active_page(self.doc, self.schema)
        if not current:
            return
        choice = QtWidgets.QMessageBox.question(
            self,
            _tr("Template entfernen"),
            _tr("Template-Zuweisung entfernen?\nJa = aktuelle Seite\nNein = alle Seiten\nAbbrechen = keine Aenderung"),
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No | QtWidgets.QMessageBox.Cancel,
            QtWidgets.QMessageBox.Yes,
        )
        if choice == QtWidgets.QMessageBox.Cancel:
            return
        mode = "current" if choice == QtWidgets.QMessageBox.Yes else "all"
        page = clear_titleblock(self.doc, self.schema, mode=mode, page_no=int(current.get("no", 1) or 1))
        if mode == "all":
            self._template_cache.clear()
        self._reload_after_mutation((page or {}).get("no", current.get("no", 1)))

    def open_schema_settings_dialog(self):
        values = dict(get_schema_global_variables(self.schema) or {})
        dlg = SchemaGlobalSettingsDialog(values, parent=self)
        if not (dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()):
            return
        set_schema_global_variables(self.doc, self.schema, dlg.values())
        self._reload_after_mutation(int((get_active_page(self.doc, self.schema) or {}).get("no", 1) or 1))

    def open_schema_grid_settings_dialog(self):
        vis = dict(self._schema_visual_settings or {})
        dlg = QtWidgets.QDialog(self)
        dlg.setWindowTitle(_tr("Schema Grid Einstellungen"))
        dlg.resize(520, 360)
        lay = QtWidgets.QVBoxLayout(dlg)
        form = QtWidgets.QFormLayout()
        cb_on = QtWidgets.QCheckBox(_tr("Grid anzeigen"))
        cb_on.setChecked(bool(vis.get("grid_on", True)))
        form.addRow(cb_on)

        sp_cols = QtWidgets.QSpinBox()
        sp_cols.setRange(1, 50)
        sp_cols.setValue(int(vis.get("grid_cols", 10) or 10))
        form.addRow(_tr("Spalten"), sp_cols)
        sp_rows = QtWidgets.QSpinBox()
        sp_rows.setRange(1, 50)
        sp_rows.setValue(int(vis.get("grid_rows", 10) or 10))
        form.addRow(_tr("Zeilen"), sp_rows)
        sp_sub = QtWidgets.QSpinBox()
        sp_sub.setRange(1, 20)
        sp_sub.setValue(int(vis.get("grid_subdiv", 5) or 5))
        form.addRow(_tr("Unterteilung pro Zelle"), sp_sub)

        def _color_row(label_txt, current):
            row = QtWidgets.QHBoxLayout()
            ed = QtWidgets.QLineEdit(str(current or ""))
            btn = QtWidgets.QToolButton()
            btn.setText(_tr("Farbe..."))

            def _pick():
                col = QtWidgets.QColorDialog.getColor(QtGui.QColor(ed.text() or "#9fb3c8"), dlg)
                if col.isValid():
                    ed.setText(col.name())

            btn.clicked.connect(_pick)
            row.addWidget(ed, 1)
            row.addWidget(btn, 0)
            wrap = QtWidgets.QWidget()
            wrap.setLayout(row)
            form.addRow(_tr(label_txt), wrap)
            return ed

        ed_main_col = _color_row(_tr("Master Grid Farbe"), vis.get("grid_main_color", _SCHEMA_VISUAL_DEFAULTS["grid_main_color"]))
        ed_sub_col = _color_row(_tr("Subgrid Farbe"), vis.get("grid_sub_color", _SCHEMA_VISUAL_DEFAULTS["grid_sub_color"]))

        sp_main_w = QtWidgets.QDoubleSpinBox()
        sp_main_w.setRange(0.1, 5.0)
        sp_main_w.setDecimals(2)
        sp_main_w.setValue(float(vis.get("grid_main_width", _SCHEMA_VISUAL_DEFAULTS["grid_main_width"]) or 1.0))
        form.addRow(_tr("Master Grid Dicke (px)"), sp_main_w)
        sp_sub_w = QtWidgets.QDoubleSpinBox()
        sp_sub_w.setRange(0.05, 3.0)
        sp_sub_w.setDecimals(2)
        sp_sub_w.setValue(float(vis.get("grid_sub_width", _SCHEMA_VISUAL_DEFAULTS["grid_sub_width"]) or 0.5))
        form.addRow(_tr("Subgrid Dicke (px)"), sp_sub_w)

        lay.addLayout(form)
        btns = QtWidgets.QHBoxLayout()
        btns.addStretch(1)
        b_ok = QtWidgets.QPushButton(_tr("OK"))
        b_cancel = QtWidgets.QPushButton(_tr("Abbrechen"))
        btns.addWidget(b_ok)
        btns.addWidget(b_cancel)
        lay.addLayout(btns)
        b_ok.clicked.connect(dlg.accept)
        b_cancel.clicked.connect(dlg.reject)
        if not (dlg.exec_() if hasattr(dlg, "exec_") else dlg.exec()):
            return
        vis["grid_on"] = bool(cb_on.isChecked())
        vis["grid_cols"] = int(sp_cols.value())
        vis["grid_rows"] = int(sp_rows.value())
        vis["grid_subdiv"] = int(sp_sub.value())
        vis["grid_main_color"] = str(ed_main_col.text() or _SCHEMA_VISUAL_DEFAULTS["grid_main_color"])
        vis["grid_sub_color"] = str(ed_sub_col.text() or _SCHEMA_VISUAL_DEFAULTS["grid_sub_color"])
        vis["grid_main_width"] = float(sp_main_w.value())
        vis["grid_sub_width"] = float(sp_sub_w.value())
        self._schema_visual_settings = vis
        self._save_schema_visual_settings()
        self._render_page(get_active_page(self.doc, self.schema), keep_view=True)

    def _on_grid_contrast_changed(self, value):
        try:
            self._schema_visual_settings["grid_contrast"] = int(value)
        except Exception:
            self._schema_visual_settings["grid_contrast"] = 100
        self._save_schema_visual_settings()
        self._render_page(get_active_page(self.doc, self.schema), keep_view=True)

    def _assign_template_to_schema(self, template_id):
        pages = list_pages(self.schema)
        if not pages:
            return
        current = get_active_page(self.doc, self.schema) or {"no": 1}
        target_no = int(current.get("no", 1) or 1)

        if len(pages) > 1:
            box = QtWidgets.QMessageBox(self)
            box.setIcon(QtWidgets.QMessageBox.Question)
            box.setWindowTitle(_tr("Template zuweisen"))
            box.setText(
                _tr(
                    "Mehrere Seiten vorhanden.\nJa alle = Template auf ALLE Seiten\nAktuelle Seite ({no}) = nur markierte Seite\nNur 1 Seite = nur Seite 1\nAbbrechen = keine Aenderung"
                ).format(no=target_no)
            )
            btn_all = box.addButton(_tr("Ja alle"), QtWidgets.QMessageBox.YesRole)
            btn_current = box.addButton(_tr("Aktuelle Seite ({no})").format(no=target_no), QtWidgets.QMessageBox.ActionRole)
            btn_first = box.addButton(_tr("Nur 1 Seite"), QtWidgets.QMessageBox.NoRole)
            btn_cancel = box.addButton(_tr("Abbrechen"), QtWidgets.QMessageBox.RejectRole)
            box.setDefaultButton(btn_all)
            box.exec_() if hasattr(box, "exec_") else box.exec()
            clicked = box.clickedButton()
            if clicked == btn_cancel or clicked is None:
                return
            if clicked == btn_all:
                mode = "all"
            elif clicked == btn_current:
                mode = "current"
            else:
                mode = "first"
        else:
            btn = QtWidgets.QMessageBox.question(
                self,
                _tr("Template zuweisen"),
                _tr("Template auf Seite 1 anwenden?"),
                QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
                QtWidgets.QMessageBox.Yes,
            )
            if btn != QtWidgets.QMessageBox.Yes:
                return
            mode = "first"
        page = assign_titleblock(self.doc, self.schema, int(template_id), mode=mode, page_no=target_no)

        # Initialize missing master variables for this template.
        conn = None
        try:
            conn = elec_db.connect()
            keys = tb_importer.list_template_variables(conn, int(template_id))
        except Exception:
            keys = []
        finally:
            try:
                if conn:
                    conn.close()
            except Exception:
                pass

        master = dict(get_master_template_variables(self.schema) or {})
        changed = False
        for key in keys:
            if key not in master:
                master[key] = ""
                changed = True
        if changed:
            set_master_template_variables(self.doc, self.schema, master)

        self._reload_after_mutation((page or {}).get("no", target_no))

    def goto_first_page(self):
        self.load_page(1)

    def goto_last_page(self):
        pages = list_pages(self.schema)
        if pages:
            self.load_page(len(pages))

    def goto_prev_page(self):
        current = get_active_page(self.doc, self.schema)
        if current:
            self.load_page(max(1, int(current["no"]) - 1))

    def goto_next_page(self):
        current = get_active_page(self.doc, self.schema)
        pages = list_pages(self.schema)
        if current and pages:
            self.load_page(min(len(pages), int(current["no"]) + 1))

    def add_page_end(self):
        page = append_page(self.doc, self.schema, title="")
        self._reload_after_mutation((page or {}).get("no"))

    def insert_page_after_current(self):
        current = get_active_page(self.doc, self.schema)
        after_no = int((current or {}).get("no", 0) or 0)
        page = insert_page(self.doc, self.schema, after_page_no=after_no, title="")
        self._reload_after_mutation((page or {}).get("no"))

    def insert_page_before_current(self):
        current = get_active_page(self.doc, self.schema)
        current_no = int((current or {}).get("no", 1) or 1)
        page = insert_page(self.doc, self.schema, after_page_no=max(0, current_no - 1), title="")
        self._reload_after_mutation((page or {}).get("no"))

    def copy_current_page(self):
        current = get_active_page(self.doc, self.schema)
        if not current:
            return
        page = copy_page(self.doc, self.schema, page_no=current["no"], insert_after_no=current["no"])
        self._reload_after_mutation((page or {}).get("no"))

    def delete_current_page(self):
        current = get_active_page(self.doc, self.schema)
        if not current:
            return
        page = delete_page(self.doc, self.schema, page_no=current["no"])
        self._reload_after_mutation((page or {}).get("no"))

    def rename_current_page(self):
        current = get_active_page(self.doc, self.schema)
        if not current:
            return
        try:
            title, ok = QtWidgets.QInputDialog.getText(
                None,
                _tr("Seitentitel"),
                _tr("Name / Titel:"),
                text=current.get("title", ""),
            )
        except Exception:
            return
        if not ok:
            return
        page = set_page_title(self.doc, self.schema, current["no"], title)
        self._reload_after_mutation((page or {}).get("no"))

    def move_current_up(self):
        current = get_active_page(self.doc, self.schema)
        if not current:
            return
        new_no = max(1, int(current["no"]) - 1)
        page = move_page(self.doc, self.schema, current["no"], new_no)
        self._reload_after_mutation((page or {}).get("no"))

    def move_current_down(self):
        current = get_active_page(self.doc, self.schema)
        pages = list_pages(self.schema)
        if not (current and pages):
            return
        new_no = min(len(pages), int(current["no"]) + 1)
        page = move_page(self.doc, self.schema, current["no"], new_no)
        self._reload_after_mutation((page or {}).get("no"))

    def move_current_to(self):
        current = get_active_page(self.doc, self.schema)
        pages = list_pages(self.schema)
        if not (current and pages):
            return
        try:
            target, ok = QtWidgets.QInputDialog.getInt(
                None,
                _tr("Seite verschieben"),
                _tr("Zielposition (1..{n}):").format(n=len(pages)),
                int(current["no"]),
                1,
                len(pages),
                1,
            )
        except Exception:
            return
        if not ok:
            return
        page = move_page(self.doc, self.schema, current["no"], target)
        self._reload_after_mutation((page or {}).get("no"))


def _window_title(schema, page=None):
    schema_name = getattr(schema, "Name", "Schema")
    if not page:
        return _tr("SGK Schema - {schema}").format(schema=schema_name)
    return _tr("SGK Schema - {schema} - {page}").format(schema=schema_name, page=page.get("name", "Page001"))


def open_or_focus_schema_view(schema=None, page_no=None, doc=None):
    if doc is None:
        doc = get_active_doc()
    if not doc:
        return

    try:
        import FreeCADGui as Gui
        if Gui and getattr(doc, "Name", None):
            Gui.activateDocument(doc.Name)
    except Exception:
        pass

    if schema is None:
        schema = get_active_schema(doc, prefer_selection=True)
    if schema is None:
        return

    set_active_schema(doc, schema)
    if page_no is not None:
        set_active_page(doc, schema, page_no)

    page = get_active_page(doc, schema)
    key = _view_key(doc, schema)
    mw = _main_window()
    mdi = _mdi_area(mw)
    if not mdi and not (_SCHEMA_STANDALONE_WINDOW and _SCHEMA_VIEW_MODE == "designer"):
        return

    sub = _SCHEMA_VIEWS.get(key)
    if sub is not None:
        try:
            if isinstance(sub, (SchemaMDIWidget, SchemaDesignerHost)):
                if hasattr(sub, "load_page"):
                    sub.load_page((page or {}).get("no"))
                sub.setWindowTitle(_window_title(schema, get_active_page(doc, schema)))
                sub.show()
                try:
                    sub.raise_()
                    sub.activateWindow()
                except Exception:
                    pass
            else:
                sub.show()
                mdi.setActiveSubWindow(sub)
                widget = sub.widget()
                if hasattr(widget, "load_page"):
                    widget.load_page((page or {}).get("no"))
                sub.setWindowTitle(_window_title(schema, get_active_page(doc, schema)))
                try:
                    sub.showMaximized()
                except Exception:
                    pass
            return
        except Exception:
            _SCHEMA_VIEWS.pop(key, None)

    sub_ref = {"sub": None}

    def _on_page_changed(new_page):
        try:
            if sub_ref["sub"] is not None:
                sub_ref["sub"].setWindowTitle(_window_title(schema, new_page))
        except Exception:
            pass

    if _SCHEMA_STANDALONE_WINDOW and _SCHEMA_VIEW_MODE == "designer":
        widget = SchemaDesignerHost(doc, schema, parent=None)
        flags = QtCore.Qt.Window | QtCore.Qt.WindowMinimizeButtonHint | QtCore.Qt.WindowMaximizeButtonHint | QtCore.Qt.WindowCloseButtonHint
        try:
            widget.setWindowFlags(flags)
        except Exception:
            pass
        widget.setAttribute(QtCore.Qt.WA_DeleteOnClose, True)
        widget.setWindowTitle(_window_title(schema, get_active_page(doc, schema)))
        _SCHEMA_VIEWS[key] = widget
        _TopLevelCloser(key, widget)
        if hasattr(widget, "load_page"):
            widget.load_page((page or {}).get("no"))
        widget.show()
        try:
            widget.showMaximized()
        except Exception:
            pass
        try:
            widget.raise_()
            widget.activateWindow()
        except Exception:
            pass
    else:
        if _SCHEMA_VIEW_MODE == "designer":
            widget = SchemaDesignerHost(doc, schema, parent=mdi)
        else:
            widget = SchemaMDIWidget(doc, schema, on_page_changed=_on_page_changed)
        sub = mdi.addSubWindow(widget)
        sub_ref["sub"] = sub
        sub.setAttribute(QtCore.Qt.WA_DeleteOnClose, True)
        sub.setWindowTitle(_window_title(schema, get_active_page(doc, schema)))
        _SCHEMA_VIEWS[key] = sub
        _SubWindowCloser(key, sub)

        if hasattr(widget, "load_page"):
            widget.load_page((page or {}).get("no"))
        sub.show()
        try:
            sub.showMaximized()
        except Exception:
            pass
        mdi.setActiveSubWindow(sub)
    _notify_elplaner_rules()
