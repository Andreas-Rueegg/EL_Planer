# -*- coding: utf-8 -*-
"""Symbol designer dialog for SGK ELEKTRO."""

from __future__ import annotations

import os
import re
import tempfile
import math

from sgk_library.elektro import db as elec_db
from sgk_library.i18n import tr as _tr

try:
    from PySide2 import QtCore, QtGui, QtWidgets, QtSvg
except Exception:
    from PySide6 import QtCore, QtGui, QtWidgets, QtSvg  # type: ignore

try:
    from PySide6 import QtPdf  # type: ignore
except Exception:
    QtPdf = None


_Signal = getattr(QtCore, "Signal", None)
if _Signal is None:
    _Signal = getattr(QtCore, "pyqtSignal")  # type: ignore[attr-defined]


ROLE_TRACE_META = int(QtCore.Qt.UserRole) + 700


def _row_get(row, key, idx):
    if isinstance(row, dict):
        return row.get(key)
    return row[idx] if row and len(row) > idx else None


def _safe_float(value, default=0.0):
    try:
        return float(value)
    except Exception:
        return float(default)


class _GridView(QtWidgets.QGraphicsView):
    sceneClicked = _Signal(QtCore.QPointF)
    scenePressed = _Signal(QtCore.QPointF, int, int, bool)
    sceneMoved = _Signal(QtCore.QPointF, int, int)
    sceneReleased = _Signal(QtCore.QPointF, int, int)
    sceneDoubleClicked = _Signal(QtCore.QPointF, int, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setRenderHints(
            QtGui.QPainter.Antialiasing
            | QtGui.QPainter.TextAntialiasing
            | QtGui.QPainter.SmoothPixmapTransform
        )
        self.setDragMode(QtWidgets.QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QtWidgets.QGraphicsView.AnchorUnderMouse)
        self.setResizeAnchor(QtWidgets.QGraphicsView.AnchorUnderMouse)
        self._grid_step = 10.0

    def drawBackground(self, painter, rect):
        super().drawBackground(painter, rect)
        step = max(2.0, float(self._grid_step))
        left = int(rect.left() // step) - 1
        right = int(rect.right() // step) + 1
        top = int(rect.top() // step) - 1
        bottom = int(rect.bottom() // step) + 1

        pen_minor = QtGui.QPen(QtGui.QColor("#eceff1"))
        pen_minor.setWidthF(0.0)
        pen_major = QtGui.QPen(QtGui.QColor("#cfd8dc"))
        pen_major.setWidthF(0.0)

        for gx in range(left, right + 1):
            x = gx * step
            major = (gx % 5) == 0
            painter.setPen(pen_major if major else pen_minor)
            painter.drawLine(QtCore.QPointF(x, rect.top()), QtCore.QPointF(x, rect.bottom()))
        for gy in range(top, bottom + 1):
            y = gy * step
            major = (gy % 5) == 0
            painter.setPen(pen_major if major else pen_minor)
            painter.drawLine(QtCore.QPointF(rect.left(), y), QtCore.QPointF(rect.right(), y))

        pen_axis_x = QtGui.QPen(QtGui.QColor("#e53935"))
        pen_axis_x.setWidthF(0.0)
        pen_axis_y = QtGui.QPen(QtGui.QColor("#1e88e5"))
        pen_axis_y.setWidthF(0.0)
        painter.setPen(pen_axis_x)
        painter.drawLine(QtCore.QPointF(rect.left(), 0.0), QtCore.QPointF(rect.right(), 0.0))
        painter.setPen(pen_axis_y)
        painter.drawLine(QtCore.QPointF(0.0, rect.top()), QtCore.QPointF(0.0, rect.bottom()))

    def wheelEvent(self, event):
        step = event.angleDelta().y()
        if step == 0:
            return super().wheelEvent(event)
        factor = 1.15 if step > 0 else (1.0 / 1.15)
        self.scale(factor, factor)
        event.accept()

    def mousePressEvent(self, event):
        pt = self.mapToScene(event.pos())
        if event.button() == QtCore.Qt.LeftButton:
            self.sceneClicked.emit(QtCore.QPointF(pt))
        on_item = self.itemAt(event.pos()) is not None
        self.scenePressed.emit(
            QtCore.QPointF(pt),
            int(event.button()),
            int(event.modifiers()),
            bool(on_item),
        )
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        pt = self.mapToScene(event.pos())
        self.sceneMoved.emit(QtCore.QPointF(pt), int(event.buttons()), int(event.modifiers()))
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        pt = self.mapToScene(event.pos())
        self.sceneReleased.emit(QtCore.QPointF(pt), int(event.button()), int(event.modifiers()))
        super().mouseReleaseEvent(event)

    def mouseDoubleClickEvent(self, event):
        pt = self.mapToScene(event.pos())
        self.sceneDoubleClicked.emit(QtCore.QPointF(pt), int(event.button()), int(event.modifiers()))
        super().mouseDoubleClickEvent(event)


class _SvgItem(QtWidgets.QGraphicsItem):
    def __init__(self, svg_text="", parent=None):
        super().__init__(parent)
        self._renderer = None
        self._raw_svg = ""
        self._view_box = QtCore.QRectF(0.0, 0.0, 120.0, 80.0)
        if svg_text:
            self.set_svg(svg_text)

    def set_svg(self, svg_text):
        self.prepareGeometryChange()
        self._raw_svg = str(svg_text or "")
        self._renderer = None
        self._view_box = QtCore.QRectF(0.0, 0.0, 120.0, 80.0)
        if not self._raw_svg.strip():
            return
        renderer = QtSvg.QSvgRenderer(QtCore.QByteArray(self._raw_svg.encode("utf-8")))
        if not renderer.isValid():
            return
        self._renderer = renderer
        vb = renderer.viewBoxF()
        if vb.isValid() and vb.width() > 1e-6 and vb.height() > 1e-6:
            self._view_box = QtCore.QRectF(vb)
        else:
            size = renderer.defaultSize()
            w = float(size.width() or 120.0)
            h = float(size.height() or 80.0)
            self._view_box = QtCore.QRectF(0.0, 0.0, w, h)

    def boundingRect(self):
        return QtCore.QRectF(self._view_box)

    def paint(self, painter, option, widget=None):
        if self._renderer and self._renderer.isValid():
            self._renderer.render(painter, self._view_box)
            return
        painter.setPen(QtGui.QPen(QtGui.QColor("#9e9e9e"), 0.0, QtCore.Qt.DashLine))
        painter.setBrush(QtGui.QBrush(QtGui.QColor("#fafafa")))
        painter.drawRect(self._view_box)
        painter.setPen(QtGui.QPen(QtGui.QColor("#607d8b")))
        painter.drawText(self._view_box, QtCore.Qt.AlignCenter, _tr("Kein SVG"))

    def raw_svg(self):
        return str(self._raw_svg or "")

    def view_box(self):
        return QtCore.QRectF(self._view_box)


class _PinItem(QtWidgets.QGraphicsEllipseItem):
    def __init__(self, name, pin_type, angle_deg, x, y, changed_cb=None, parent=None):
        super().__init__(-1.6, -1.6, 3.2, 3.2, parent)
        self.setPos(float(x), float(y))
        self.changed_cb = changed_cb
        self.pin_name = str(name or "")
        self.pin_type = str(pin_type or "Generic")
        self.angle_deg = _safe_float(angle_deg, 0.0)
        self.setBrush(QtGui.QBrush(QtGui.QColor("#ff7043")))
        self.setPen(QtGui.QPen(QtGui.QColor("#bf360c"), 0.0))
        self.setZValue(900.0)
        self.setFlags(
            QtWidgets.QGraphicsItem.ItemIsMovable
            | QtWidgets.QGraphicsItem.ItemIsSelectable
            | QtWidgets.QGraphicsItem.ItemSendsGeometryChanges
        )
        self.lb = QtWidgets.QGraphicsSimpleTextItem(self.pin_name, self)
        self.lb.setBrush(QtGui.QBrush(QtGui.QColor("#263238")))
        self.lb.setFlag(QtWidgets.QGraphicsItem.ItemIgnoresTransformations, True)
        self._update_label_pos()
        self.setToolTip(self._tooltip_text())

    def _tooltip_text(self):
        return "{name}\n{ptype}\n{x:.2f}, {y:.2f} @ {a:.1f} deg".format(
            name=self.pin_name or "-",
            ptype=self.pin_type or "-",
            x=float(self.pos().x()),
            y=float(self.pos().y()),
            a=float(self.angle_deg),
        )

    def _update_label_pos(self):
        rect = self.lb.boundingRect()
        self.lb.setPos(2.4, -rect.height() * 0.5)

    def set_meta(self, name=None, pin_type=None, angle_deg=None):
        if name is not None:
            self.pin_name = str(name or "")
            self.lb.setText(self.pin_name)
        if pin_type is not None:
            self.pin_type = str(pin_type or "Generic")
        if angle_deg is not None:
            self.angle_deg = _safe_float(angle_deg, 0.0)
        self._update_label_pos()
        self.setToolTip(self._tooltip_text())

    def itemChange(self, change, value):
        out = super().itemChange(change, value)
        if change in (
            QtWidgets.QGraphicsItem.ItemPositionHasChanged,
            QtWidgets.QGraphicsItem.ItemSelectedHasChanged,
        ):
            self.setToolTip(self._tooltip_text())
            if callable(self.changed_cb):
                self.changed_cb(self)
        return out


class SymbolDesignerDialog(QtWidgets.QDialog):
    def __init__(self, symbol_row=None, preset_category_id=None, parent=None, pin_only=False):
        super().__init__(parent)
        self.setWindowTitle(_tr("Symbol Designer"))
        self.resize(1280, 820)

        self._symbol = dict(symbol_row or {})
        self._symbol_id = int(self._symbol.get("id", 0) or 0)
        self._preset_category_id = preset_category_id
        self._result = None
        self._syncing_pin_table = False
        self._bg_item = None
        self._pdf_doc = None
        self._active_pin = None
        self._tool_mode = "select"
        self._draw_item = None
        self._draw_start = None
        self._poly_item = None
        self._poly_points = []
        self._panel_open_name = None
        self._drawer_target_width = 420
        self._drawer_anim = None
        self._pin_only_mode = bool(pin_only)

        root = QtWidgets.QVBoxLayout(self)
        root.setContentsMargins(8, 8, 8, 8)
        root.setSpacing(6)

        form = QtWidgets.QGridLayout()
        row = 0
        form.addWidget(QtWidgets.QLabel("ID", self), row, 0)
        self.lbId = QtWidgets.QLabel("-", self)
        form.addWidget(self.lbId, row, 1)
        form.addWidget(QtWidgets.QLabel(_tr("Name"), self), row, 2)
        self.edName = QtWidgets.QLineEdit(self)
        form.addWidget(self.edName, row, 3)
        form.addWidget(QtWidgets.QLabel(_tr("Code"), self), row, 4)
        self.edCode = QtWidgets.QLineEdit(self)
        form.addWidget(self.edCode, row, 5)
        row += 1
        form.addWidget(QtWidgets.QLabel(_tr("Kategorie"), self), row, 0)
        cat_wrap = QtWidgets.QWidget(self)
        cat_l = QtWidgets.QHBoxLayout(cat_wrap)
        cat_l.setContentsMargins(0, 0, 0, 0)
        cat_l.setSpacing(4)
        self.cbCategory = QtWidgets.QComboBox(self)
        self.btnEditCategory = QtWidgets.QToolButton(self)
        self.btnEditCategory.setText(_tr("Kategorie bearbeiten"))
        self.btnEditCategory.setToolTip(_tr("Kategorien im Library Manager bearbeiten"))
        cat_l.addWidget(self.cbCategory, 1)
        cat_l.addWidget(self.btnEditCategory, 0)
        form.addWidget(cat_wrap, row, 1, 1, 2)
        form.addWidget(QtWidgets.QLabel(_tr("Beschreibung"), self), row, 3)
        self.edDescription = QtWidgets.QLineEdit(self)
        form.addWidget(self.edDescription, row, 4, 1, 2)
        root.addLayout(form, 0)

        tool_row = QtWidgets.QHBoxLayout()
        self.btnNew = QtWidgets.QPushButton(_tr("Neu"), self)
        self.btnLoadSvg = QtWidgets.QPushButton(_tr("SVG laden..."), self)
        self.btnApplySvg = QtWidgets.QPushButton(_tr("SVG anwenden"), self)
        self.btnBgImage = QtWidgets.QPushButton(_tr("Hintergrund Bild..."), self)
        self.btnBgPdf = QtWidgets.QPushButton(_tr("Hintergrund PDF..."), self)
        self.btnToolSelect = QtWidgets.QToolButton(self)
        self.btnToolSelect.setText(_tr("Auswahl"))
        self.btnToolSelect.setCheckable(True)
        self.btnToolLine = QtWidgets.QToolButton(self)
        self.btnToolLine.setText(_tr("Linie"))
        self.btnToolLine.setCheckable(True)
        self.btnToolRect = QtWidgets.QToolButton(self)
        self.btnToolRect.setText(_tr("Rechteck"))
        self.btnToolRect.setCheckable(True)
        self.btnToolRect.setChecked(False)
        self.btnToolEllipse = QtWidgets.QToolButton(self)
        self.btnToolEllipse.setText(_tr("Ellipse"))
        self.btnToolEllipse.setCheckable(True)
        self.btnToolPolyline = QtWidgets.QToolButton(self)
        self.btnToolPolyline.setText(_tr("Polyline"))
        self.btnToolPolyline.setCheckable(True)
        self.btnToolPolyFinish = QtWidgets.QToolButton(self)
        self.btnToolPolyFinish.setText(_tr("Polyline Ende"))
        self.btnToolDeleteShape = QtWidgets.QToolButton(self)
        self.btnToolDeleteShape.setText(_tr("Shape loeschen"))
        self.btnAddPin = QtWidgets.QPushButton(_tr("Pin hinzufuegen"), self)
        self.btnDelPin = QtWidgets.QPushButton(_tr("Pin loeschen"), self)
        self.btnFit = QtWidgets.QPushButton(_tr("Fit"), self)
        for b in (
            self.btnNew,
            self.btnLoadSvg,
            self.btnApplySvg,
            self.btnBgImage,
            self.btnBgPdf,
            self.btnToolSelect,
            self.btnToolLine,
            self.btnToolRect,
            self.btnToolEllipse,
            self.btnToolPolyline,
            self.btnToolPolyFinish,
            self.btnToolDeleteShape,
            self.btnAddPin,
            self.btnDelPin,
            self.btnFit,
        ):
            tool_row.addWidget(b, 0)
        tool_row.addStretch(1)
        root.addLayout(tool_row, 0)

        body = QtWidgets.QWidget(self)
        body_l = QtWidgets.QHBoxLayout(body)
        body_l.setContentsMargins(0, 0, 0, 0)
        body_l.setSpacing(0)
        root.addWidget(body, 1)

        self.view = _GridView(body)
        self.scene = QtWidgets.QGraphicsScene(self.view)
        self.view.setScene(self.scene)
        self.view.setBackgroundBrush(QtGui.QBrush(QtGui.QColor("#ffffff")))
        self.view.setDragMode(QtWidgets.QGraphicsView.RubberBandDrag)
        self.svg_item = _SvgItem("", None)
        self.svg_item.setZValue(100.0)
        self.scene.addItem(self.svg_item)
        body_l.addWidget(self.view, 1)

        rail = QtWidgets.QFrame(body)
        rail.setFrameShape(QtWidgets.QFrame.NoFrame)
        rail_l = QtWidgets.QVBoxLayout(rail)
        rail_l.setContentsMargins(2, 6, 2, 6)
        rail_l.setSpacing(4)
        self.btnPanelSvg = QtWidgets.QToolButton(rail)
        self.btnPanelSvg.setText("SVG")
        self.btnPanelSvg.setCheckable(True)
        self.btnPanelPins = QtWidgets.QToolButton(rail)
        self.btnPanelPins.setText(_tr("Pins"))
        self.btnPanelPins.setCheckable(True)
        for b in (self.btnPanelSvg, self.btnPanelPins):
            b.setToolButtonStyle(QtCore.Qt.ToolButtonTextOnly)
            b.setMinimumWidth(34)
            b.setMaximumWidth(42)
            b.setMinimumHeight(92)
            rail_l.addWidget(b, 0)
        rail_l.addStretch(1)
        body_l.addWidget(rail, 0)

        self.drawer = QtWidgets.QFrame(body)
        self.drawer.setFrameShape(QtWidgets.QFrame.StyledPanel)
        self.drawer.setMinimumWidth(0)
        self.drawer.setMaximumWidth(0)
        right_l = QtWidgets.QVBoxLayout(self.drawer)
        right_l.setContentsMargins(0, 0, 0, 0)
        right_l.setSpacing(6)
        self.drawerStack = QtWidgets.QStackedWidget(self.drawer)
        right_l.addWidget(self.drawerStack, 1)

        page_svg = QtWidgets.QWidget(self.drawerStack)
        page_svg_l = QtWidgets.QVBoxLayout(page_svg)
        page_svg_l.setContentsMargins(6, 6, 6, 6)
        page_svg_l.setSpacing(4)
        page_svg_l.addWidget(QtWidgets.QLabel("SVG", page_svg), 0)
        self.teSvg = QtWidgets.QPlainTextEdit(page_svg)
        self.teSvg.setPlaceholderText("<svg ...>")
        try:
            font = QtGui.QFontDatabase.systemFont(QtGui.QFontDatabase.FixedFont)
            self.teSvg.setFont(font)
        except Exception:
            pass
        page_svg_l.addWidget(self.teSvg, 1)
        svg_btn_row = QtWidgets.QHBoxLayout()
        svg_btn_row.setContentsMargins(0, 0, 0, 0)
        svg_btn_row.setSpacing(4)
        self.btnSvgPanelApply = QtWidgets.QPushButton(_tr("Aktualisieren"), page_svg)
        self.btnSvgPanelApply.setToolTip(_tr("SVG aus dem Editor neu rendern"))
        svg_btn_row.addWidget(self.btnSvgPanelApply, 0)
        svg_btn_row.addStretch(1)
        page_svg_l.addLayout(svg_btn_row, 0)
        self.drawerStack.addWidget(page_svg)

        page_pins = QtWidgets.QWidget(self.drawerStack)
        page_pins_l = QtWidgets.QVBoxLayout(page_pins)
        page_pins_l.setContentsMargins(6, 6, 6, 6)
        page_pins_l.setSpacing(4)
        page_pins_l.addWidget(QtWidgets.QLabel(_tr("Pins"), page_pins), 0)
        self.tblPins = QtWidgets.QTableWidget(0, 5, page_pins)
        self.tblPins.setHorizontalHeaderLabels(
            [_tr("Name"), _tr("Typ"), "X", "Y", _tr("Winkel")]
        )
        self.tblPins.horizontalHeader().setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)
        self.tblPins.horizontalHeader().setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeToContents)
        self.tblPins.horizontalHeader().setSectionResizeMode(2, QtWidgets.QHeaderView.ResizeToContents)
        self.tblPins.horizontalHeader().setSectionResizeMode(3, QtWidgets.QHeaderView.ResizeToContents)
        self.tblPins.horizontalHeader().setSectionResizeMode(4, QtWidgets.QHeaderView.ResizeToContents)
        try:
            self.tblPins.setEditTriggers(
                QtWidgets.QAbstractItemView.DoubleClicked
                | QtWidgets.QAbstractItemView.SelectedClicked
                | QtWidgets.QAbstractItemView.EditKeyPressed
            )
        except Exception:
            pass
        page_pins_l.addWidget(self.tblPins, 1)
        pin_btn_row = QtWidgets.QHBoxLayout()
        pin_btn_row.setContentsMargins(0, 0, 0, 0)
        pin_btn_row.setSpacing(4)
        self.btnPinsPanelAdd = QtWidgets.QToolButton(page_pins)
        self.btnPinsPanelAdd.setText("+")
        self.btnPinsPanelAdd.setToolTip(_tr("Pin hinzufuegen"))
        self.btnPinsPanelDel = QtWidgets.QToolButton(page_pins)
        self.btnPinsPanelDel.setText("-")
        self.btnPinsPanelDel.setToolTip(_tr("Pin loeschen"))
        pin_btn_row.addWidget(self.btnPinsPanelAdd, 0)
        pin_btn_row.addWidget(self.btnPinsPanelDel, 0)
        pin_btn_row.addStretch(1)
        page_pins_l.addLayout(pin_btn_row, 0)
        self.drawerStack.addWidget(page_pins)
        body_l.addWidget(self.drawer, 0)

        btn_row = QtWidgets.QHBoxLayout()
        btn_row.addStretch(1)
        self.btnCancel = QtWidgets.QPushButton(_tr("Abbrechen"), self)
        self.btnSave = QtWidgets.QPushButton(_tr("Speichern"), self)
        btn_row.addWidget(self.btnCancel, 0)
        btn_row.addWidget(self.btnSave, 0)
        root.addLayout(btn_row, 0)

        self.btnCancel.clicked.connect(self.reject)
        self.btnSave.clicked.connect(self._on_save)
        self.btnNew.clicked.connect(self._on_new)
        self.btnLoadSvg.clicked.connect(self._on_load_svg_file)
        self.btnApplySvg.clicked.connect(self._apply_svg_from_editor)
        self.btnSvgPanelApply.clicked.connect(self._apply_svg_from_editor)
        self.btnEditCategory.clicked.connect(self._on_edit_categories)
        self.btnBgImage.clicked.connect(self._on_import_background_image)
        self.btnBgPdf.clicked.connect(self._on_import_background_pdf)
        self.btnAddPin.clicked.connect(self._on_add_pin)
        self.btnDelPin.clicked.connect(self._on_delete_pin)
        self.btnPinsPanelAdd.clicked.connect(self._on_add_pin)
        self.btnPinsPanelDel.clicked.connect(self._on_delete_pin)
        self.btnFit.clicked.connect(self._fit_scene)
        self.btnPanelSvg.clicked.connect(lambda: self._toggle_drawer("svg"))
        self.btnPanelPins.clicked.connect(lambda: self._toggle_drawer("pins"))
        self.btnToolSelect.clicked.connect(lambda: self._set_tool_mode("select"))
        self.btnToolLine.clicked.connect(lambda: self._set_tool_mode("line"))
        self.btnToolRect.clicked.connect(lambda: self._set_tool_mode("rect"))
        self.btnToolEllipse.clicked.connect(lambda: self._set_tool_mode("ellipse"))
        self.btnToolPolyline.clicked.connect(lambda: self._set_tool_mode("polyline"))
        self.btnToolPolyFinish.clicked.connect(self._finish_polyline)
        self.btnToolDeleteShape.clicked.connect(self._delete_selected_trace_items)
        self.tblPins.itemSelectionChanged.connect(self._on_pin_table_selection_changed)
        self.tblPins.cellChanged.connect(self._on_pin_table_cell_changed)
        self.view.scenePressed.connect(self._on_scene_pressed)
        self.view.sceneMoved.connect(self._on_scene_moved)
        self.view.sceneReleased.connect(self._on_scene_released)
        self.view.sceneDoubleClicked.connect(self._on_scene_double_clicked)

        self._tool_buttons = [
            self.btnToolSelect,
            self.btnToolLine,
            self.btnToolRect,
            self.btnToolEllipse,
            self.btnToolPolyline,
        ]
        for b in self._tool_buttons:
            b.setAutoRaise(True)
        self.btnToolSelect.setChecked(True)

        if bool(self._pin_only_mode):
            try:
                self.btnToolLine.setVisible(False)
                self.btnToolRect.setVisible(False)
                self.btnToolEllipse.setVisible(False)
                self.btnToolPolyline.setVisible(False)
                self.btnToolPolyFinish.setVisible(False)
                self.btnToolDeleteShape.setVisible(False)
                self.btnBgImage.setVisible(False)
                self.btnBgPdf.setVisible(False)
                self.btnAddPin.setVisible(False)
                self.btnDelPin.setVisible(False)
            except Exception:
                pass
            try:
                self._set_tool_mode("select")
            except Exception:
                pass
            try:
                self._toggle_drawer("pins")
            except Exception:
                pass

        self._load_categories()
        self._load_symbol()

    def _toggle_drawer(self, panel_name):
        panel_index = 0 if str(panel_name) == "svg" else 1
        opening = True
        if self._panel_open_name == panel_name and int(self.drawer.maximumWidth()) > 0:
            opening = False

        if opening:
            self._panel_open_name = str(panel_name)
            self.drawerStack.setCurrentIndex(panel_index)

        self.btnPanelSvg.blockSignals(True)
        self.btnPanelPins.blockSignals(True)
        try:
            self.btnPanelSvg.setChecked(opening and panel_name == "svg")
            self.btnPanelPins.setChecked(opening and panel_name == "pins")
        finally:
            self.btnPanelSvg.blockSignals(False)
            self.btnPanelPins.blockSignals(False)

        start_w = int(self.drawer.maximumWidth())
        end_w = int(self._drawer_target_width if opening else 0)
        if self._drawer_anim is not None:
            try:
                self._drawer_anim.stop()
            except Exception:
                pass
        self._drawer_anim = QtCore.QPropertyAnimation(self.drawer, b"maximumWidth", self)
        self._drawer_anim.setDuration(140)
        self._drawer_anim.setStartValue(start_w)
        self._drawer_anim.setEndValue(end_w)
        self._drawer_anim.start()

        if not opening:
            self._panel_open_name = None

    def _set_tool_mode(self, mode):
        new_mode = str(mode or "select")
        if new_mode not in ("select", "line", "rect", "ellipse", "polyline"):
            new_mode = "select"
        if self._tool_mode == "polyline" and new_mode != "polyline":
            self._finish_polyline()
        self._tool_mode = new_mode

        for b in self._tool_buttons:
            b.blockSignals(True)
        try:
            self.btnToolSelect.setChecked(new_mode == "select")
            self.btnToolLine.setChecked(new_mode == "line")
            self.btnToolRect.setChecked(new_mode == "rect")
            self.btnToolEllipse.setChecked(new_mode == "ellipse")
            self.btnToolPolyline.setChecked(new_mode == "polyline")
        finally:
            for b in self._tool_buttons:
                b.blockSignals(False)

        if new_mode == "select":
            self.view.setDragMode(QtWidgets.QGraphicsView.RubberBandDrag)
        else:
            self.view.setDragMode(QtWidgets.QGraphicsView.NoDrag)

    def _trace_pen(self):
        pen = QtGui.QPen(QtGui.QColor("#1565c0"))
        pen.setWidthF(0.0)
        return pen

    def _register_trace_item(self, item, trace_type):
        item.setPen(self._trace_pen())
        if hasattr(item, "setBrush"):
            item.setBrush(QtGui.QBrush(QtCore.Qt.NoBrush))
        item.setZValue(650.0)
        item.setFlags(
            QtWidgets.QGraphicsItem.ItemIsSelectable
            | QtWidgets.QGraphicsItem.ItemIsMovable
        )
        item.setData(ROLE_TRACE_META, {"type": str(trace_type)})
        self.scene.addItem(item)
        return item

    def _trace_items(self):
        out = []
        for item in self.scene.items():
            meta = item.data(ROLE_TRACE_META)
            if isinstance(meta, dict) and meta.get("type"):
                out.append(item)
        return out

    def _delete_selected_trace_items(self):
        removed = False
        for item in list(self._trace_items()):
            if item.isSelected():
                try:
                    self.scene.removeItem(item)
                    removed = True
                except Exception:
                    pass
        if removed:
            self._update_scene_rect()

    def _on_scene_pressed(self, scene_pt, button, mods, on_item):
        del mods
        if int(button) == int(QtCore.Qt.RightButton):
            if self._tool_mode == "polyline":
                self._finish_polyline()
            return
        if int(button) != int(QtCore.Qt.LeftButton):
            return
        if self._tool_mode == "select":
            return
        if self._tool_mode in ("line", "rect", "ellipse"):
            if on_item:
                return
            self._draw_start = QtCore.QPointF(scene_pt)
            self._draw_item = None
            if self._tool_mode == "line":
                item = QtWidgets.QGraphicsLineItem(QtCore.QLineF(scene_pt, scene_pt))
                self._draw_item = self._register_trace_item(item, "line")
            elif self._tool_mode == "rect":
                item = QtWidgets.QGraphicsRectItem(QtCore.QRectF(scene_pt, scene_pt))
                self._draw_item = self._register_trace_item(item, "rect")
            elif self._tool_mode == "ellipse":
                item = QtWidgets.QGraphicsEllipseItem(QtCore.QRectF(scene_pt, scene_pt))
                self._draw_item = self._register_trace_item(item, "ellipse")
            return
        if self._tool_mode == "polyline":
            if not self._poly_points:
                self._poly_points = [QtCore.QPointF(scene_pt), QtCore.QPointF(scene_pt)]
                path = QtGui.QPainterPath(self._poly_points[0])
                path.lineTo(self._poly_points[1])
                item = QtWidgets.QGraphicsPathItem(path)
                self._poly_item = self._register_trace_item(item, "polyline")
            else:
                self._poly_points[-1] = QtCore.QPointF(scene_pt)
                self._poly_points.append(QtCore.QPointF(scene_pt))
            self._update_polyline_item()

    def _on_scene_moved(self, scene_pt, buttons, mods):
        del mods
        if int(buttons) & int(QtCore.Qt.LeftButton):
            if self._tool_mode == "line" and self._draw_item is not None and self._draw_start is not None:
                self._draw_item.setLine(QtCore.QLineF(self._draw_start, scene_pt))
            elif self._tool_mode == "rect" and self._draw_item is not None and self._draw_start is not None:
                self._draw_item.setRect(QtCore.QRectF(self._draw_start, scene_pt).normalized())
            elif self._tool_mode == "ellipse" and self._draw_item is not None and self._draw_start is not None:
                self._draw_item.setRect(QtCore.QRectF(self._draw_start, scene_pt).normalized())
        if self._tool_mode == "polyline" and self._poly_points:
            self._poly_points[-1] = QtCore.QPointF(scene_pt)
            self._update_polyline_item()

    def _on_scene_released(self, scene_pt, button, mods):
        del scene_pt, mods
        if int(button) != int(QtCore.Qt.LeftButton):
            return
        if self._tool_mode in ("line", "rect", "ellipse"):
            item = self._draw_item
            self._draw_item = None
            self._draw_start = None
            if item is None:
                return
            keep = True
            if isinstance(item, QtWidgets.QGraphicsLineItem):
                ln = item.line()
                keep = ln.length() >= 0.3
            elif isinstance(item, (QtWidgets.QGraphicsRectItem, QtWidgets.QGraphicsEllipseItem)):
                r = item.rect()
                keep = (r.width() >= 0.3 and r.height() >= 0.3)
            if not keep:
                try:
                    self.scene.removeItem(item)
                except Exception:
                    pass
            self._update_scene_rect()

    def _on_scene_double_clicked(self, scene_pt, button, mods):
        del scene_pt, mods
        if int(button) == int(QtCore.Qt.LeftButton) and self._tool_mode == "polyline":
            self._finish_polyline()

    def _update_polyline_item(self):
        if self._poly_item is None or not self._poly_points:
            return
        path = QtGui.QPainterPath(self._poly_points[0])
        for pt in self._poly_points[1:]:
            path.lineTo(pt)
        self._poly_item.setPath(path)

    def _finish_polyline(self):
        item = self._poly_item
        points = list(self._poly_points or [])
        self._poly_item = None
        self._poly_points = []
        if item is None:
            return
        if len(points) < 3:
            try:
                self.scene.removeItem(item)
            except Exception:
                pass
            return
        path = QtGui.QPainterPath(points[0])
        for pt in points[1:-1]:
            path.lineTo(pt)
        item.setPath(path)
        self._update_scene_rect()

    def _db_rows(self, query, params=None):
        conn = elec_db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(query, params or ())
                rows = cur.fetchall()
            return rows or []
        finally:
            try:
                conn.close()
            except Exception:
                pass

    def _db_exec(self, query, params=None, fetch_last_id=False):
        conn = elec_db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(query, params or ())
                last_id = int(getattr(cur, "lastrowid", 0) or 0)
            if fetch_last_id:
                return last_id
            return True
        finally:
            try:
                conn.close()
            except Exception:
                pass

    def _load_categories(self):
        self.cbCategory.clear()
        self.cbCategory.addItem(_tr("Keine"), None)
        rows = self._db_rows(
            "SELECT id, name FROM sgk_elec_symbol_category ORDER BY COALESCE(parent_id,0), name"
        )
        for r in rows:
            cid = int(_row_get(r, "id", 0) or 0)
            if cid <= 0:
                continue
            name = str(_row_get(r, "name", 1) or str(cid))
            self.cbCategory.addItem(name, cid)

    def _on_edit_categories(self):
        cur_cat = self.cbCategory.currentData(QtCore.Qt.UserRole)
        try:
            from sgk_library.elektro.ui.library_manager_dialog import LibraryManagerDialog

            dlg = LibraryManagerDialog(self)
            dlg.exec_()
        except Exception as exc:
            QtWidgets.QMessageBox.warning(self, _tr("Fehler"), str(exc))
            return
        self._load_categories()
        try:
            if cur_cat is not None:
                idx = self.cbCategory.findData(cur_cat, QtCore.Qt.UserRole)
                if idx >= 0:
                    self.cbCategory.setCurrentIndex(idx)
        except Exception:
            pass

    def _load_symbol(self):
        row = {}
        pins = []
        sid = int(self._symbol_id or 0)
        if sid > 0:
            rows = self._db_rows(
                "SELECT id, category_id, name, code, description, svg_source "
                "FROM sgk_elec_symbol WHERE id=%s LIMIT 1",
                (sid,),
            )
            if rows:
                row = dict(rows[0] or {})
            pins = self._db_rows(
                "SELECT id, name, pin_type, x, y, angle_deg, sort_order "
                "FROM sgk_elec_symbol_pin WHERE symbol_id=%s ORDER BY sort_order, id",
                (sid,),
            )

        self.lbId.setText(str(sid if sid > 0 else "-"))
        self.edName.setText(str(row.get("name", self._symbol.get("name", "")) or ""))
        self.edCode.setText(str(row.get("code", self._symbol.get("code", "")) or ""))
        self.edDescription.setText(str(row.get("description", self._symbol.get("description", "")) or ""))

        category_id = row.get("category_id", self._symbol.get("category_id", self._preset_category_id))
        try:
            category_id = int(category_id) if category_id is not None else None
        except Exception:
            category_id = None
        idx = self.cbCategory.findData(category_id, QtCore.Qt.UserRole)
        self.cbCategory.setCurrentIndex(idx if idx >= 0 else 0)

        svg = str(row.get("svg_source", self._symbol.get("svg", "")) or "")
        self.teSvg.setPlainText(svg)
        self.svg_item.set_svg(svg)
        self._poly_item = None
        self._poly_points = []

        for item in list(self.scene.items()):
            if isinstance(item, _PinItem):
                self.scene.removeItem(item)
        for item in list(self._trace_items()):
            try:
                self.scene.removeItem(item)
            except Exception:
                pass
        for p in pins:
            self._create_pin(
                name=str(_row_get(p, "name", 1) or ""),
                pin_type=str(_row_get(p, "pin_type", 2) or "Generic"),
                angle_deg=_safe_float(_row_get(p, "angle_deg", 5), 0.0),
                x=_safe_float(_row_get(p, "x", 3), 0.0),
                y=_safe_float(_row_get(p, "y", 4), 0.0),
            )

        self._refresh_pin_table()
        self._update_scene_rect()
        self._fit_scene()

    def _on_new(self):
        self._symbol_id = 0
        self.lbId.setText("-")
        self.edName.clear()
        self.edCode.clear()
        self.edDescription.clear()
        self.cbCategory.setCurrentIndex(0)
        self.teSvg.clear()
        self.svg_item.set_svg("")
        self._poly_item = None
        self._poly_points = []
        for item in list(self.scene.items()):
            if isinstance(item, _PinItem):
                self.scene.removeItem(item)
        for item in list(self._trace_items()):
            try:
                self.scene.removeItem(item)
            except Exception:
                pass
        self._refresh_pin_table()
        self._update_scene_rect()
        self._fit_scene()

    def _on_load_svg_file(self):
        path, _flt = QtWidgets.QFileDialog.getOpenFileName(
            self,
            _tr("SVG waehlen"),
            "",
            "SVG (*.svg);;All files (*.*)",
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                self.teSvg.setPlainText(f.read())
            self._apply_svg_from_editor()
        except Exception as exc:
            QtWidgets.QMessageBox.warning(self, _tr("Fehler"), str(exc))

    def _apply_svg_from_editor(self):
        svg = str(self.teSvg.toPlainText() or "")
        self.svg_item.set_svg(svg)
        self._update_scene_rect()
        self._fit_scene()

    def _on_import_background_image(self):
        path, _flt = QtWidgets.QFileDialog.getOpenFileName(
            self,
            _tr("Bild waehlen"),
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif *.tif *.tiff *.webp);;All files (*.*)",
        )
        if not path:
            return
        pm = QtGui.QPixmap(path)
        if pm.isNull():
            QtWidgets.QMessageBox.warning(self, _tr("Fehler"), _tr("Bild konnte nicht geladen werden."))
            return
        self._set_background_pixmap(pm)

    def _on_import_background_pdf(self):
        if QtPdf is None:
            QtWidgets.QMessageBox.information(
                self,
                _tr("PDF"),
                _tr("PDF Hintergrund ist mit dieser Qt-Version nicht verfuegbar."),
            )
            return
        path, _flt = QtWidgets.QFileDialog.getOpenFileName(
            self,
            _tr("PDF waehlen"),
            "",
            "PDF (*.pdf);;All files (*.*)",
        )
        if not path:
            return
        try:
            doc = QtPdf.QPdfDocument(self)
            status = doc.load(path)
            if status != QtPdf.QPdfDocument.Status.Ready:
                QtWidgets.QMessageBox.warning(self, _tr("Fehler"), _tr("PDF konnte nicht geladen werden."))
                return
            if int(doc.pageCount()) <= 0:
                QtWidgets.QMessageBox.warning(self, _tr("Fehler"), _tr("PDF hat keine Seiten."))
                return
            size_pt = doc.pagePointSize(0)
            width = max(300, int(float(size_pt.width()) * 4.0))
            height = max(200, int(float(size_pt.height()) * 4.0))
            img = doc.render(0, QtCore.QSize(width, height))
            pm = QtGui.QPixmap.fromImage(img) if isinstance(img, QtGui.QImage) else QtGui.QPixmap()
            if pm.isNull():
                QtWidgets.QMessageBox.warning(self, _tr("Fehler"), _tr("PDF Rendering fehlgeschlagen."))
                return
            self._pdf_doc = doc
            self._set_background_pixmap(pm)
        except Exception as exc:
            QtWidgets.QMessageBox.warning(self, _tr("Fehler"), str(exc))

    def _set_background_pixmap(self, pixmap):
        if self._bg_item is None:
            self._bg_item = QtWidgets.QGraphicsPixmapItem()
            self._bg_item.setZValue(-1000.0)
            self._bg_item.setOpacity(0.45)
            self.scene.addItem(self._bg_item)
        self._bg_item.setPixmap(pixmap)
        self._bg_item.setPos(0.0, 0.0)
        self._update_scene_rect()
        self._fit_scene()

    def _create_pin(self, name, pin_type, angle_deg, x, y):
        pin = _PinItem(name, pin_type, angle_deg, x, y, changed_cb=self._on_pin_item_changed)
        self.scene.addItem(pin)
        return pin

    def _iter_pins(self):
        out = []
        for item in self.scene.items():
            if isinstance(item, _PinItem):
                out.append(item)
        out.sort(key=lambda p: (float(p.pos().y()), float(p.pos().x())))
        return out

    def _on_add_pin(self):
        n = len(self._iter_pins()) + 1
        center = self.view.mapToScene(self.view.viewport().rect().center())
        pin = self._create_pin(
            name="P{n}".format(n=n),
            pin_type="Generic",
            angle_deg=0.0,
            x=float(center.x()),
            y=float(center.y()),
        )
        self._refresh_pin_table(select_pin=pin)
        self._update_scene_rect()

    def _on_delete_pin(self):
        pin = self._active_pin
        if pin is None:
            for p in self._iter_pins():
                if p.isSelected():
                    pin = p
                    break
        if pin is None:
            return
        try:
            self.scene.removeItem(pin)
        except Exception:
            pass
        self._active_pin = None
        self._refresh_pin_table()
        self._update_scene_rect()

    def _on_pin_item_changed(self, pin):
        self._active_pin = pin
        self._refresh_pin_table(select_pin=pin)
        self._update_scene_rect()

    def _refresh_pin_table(self, select_pin=None):
        pins = self._iter_pins()
        self._syncing_pin_table = True
        try:
            self.tblPins.blockSignals(True)
            self.tblPins.setRowCount(len(pins))
            for r, pin in enumerate(pins):
                vals = [
                    str(pin.pin_name or ""),
                    str(pin.pin_type or ""),
                    "{:.2f}".format(float(pin.pos().x())),
                    "{:.2f}".format(float(pin.pos().y())),
                    "{:.1f}".format(float(pin.angle_deg)),
                ]
                for c, val in enumerate(vals):
                    item = QtWidgets.QTableWidgetItem(val)
                    item.setData(QtCore.Qt.UserRole, pin)
                    self.tblPins.setItem(r, c, item)
                if select_pin is not None and pin is select_pin:
                    self.tblPins.selectRow(r)
            if select_pin is None and self._active_pin is not None:
                for r, pin in enumerate(pins):
                    if pin is self._active_pin:
                        self.tblPins.selectRow(r)
                        break
        finally:
            self.tblPins.blockSignals(False)
            self._syncing_pin_table = False

    def _on_pin_table_selection_changed(self):
        if self._syncing_pin_table:
            return
        row = self.tblPins.currentRow()
        if row < 0:
            return
        item = self.tblPins.item(row, 0)
        if item is None:
            return
        pin = item.data(QtCore.Qt.UserRole)
        if not isinstance(pin, _PinItem):
            return
        self._active_pin = pin
        for p in self._iter_pins():
            p.setSelected(p is pin)

    def _on_pin_table_cell_changed(self, row, col):
        if self._syncing_pin_table:
            return
        item = self.tblPins.item(row, col)
        base_item = self.tblPins.item(row, 0)
        if item is None or base_item is None:
            return
        pin = base_item.data(QtCore.Qt.UserRole)
        if not isinstance(pin, _PinItem):
            return
        txt = str(item.text() or "").strip()
        if col == 0:
            pin.set_meta(name=txt)
        elif col == 1:
            pin.set_meta(pin_type=txt or "Generic")
        elif col == 2:
            pin.setPos(_safe_float(txt, pin.pos().x()), float(pin.pos().y()))
        elif col == 3:
            pin.setPos(float(pin.pos().x()), _safe_float(txt, pin.pos().y()))
        elif col == 4:
            pin.set_meta(angle_deg=_safe_float(txt, pin.angle_deg))
        self._on_pin_item_changed(pin)

    def _update_scene_rect(self):
        rect = QtCore.QRectF(self.svg_item.sceneBoundingRect())
        if self._bg_item is not None:
            rect = rect.united(QtCore.QRectF(self._bg_item.sceneBoundingRect()))
        for pin in self._iter_pins():
            rect = rect.united(QtCore.QRectF(pin.sceneBoundingRect()).adjusted(-12.0, -12.0, 24.0, 12.0))
        for item in self._trace_items():
            rect = rect.united(QtCore.QRectF(item.sceneBoundingRect()).adjusted(-8.0, -8.0, 8.0, 8.0))
        if not rect.isValid() or rect.width() < 1e-6 or rect.height() < 1e-6:
            rect = QtCore.QRectF(-50.0, -50.0, 100.0, 100.0)
        self.scene.setSceneRect(rect.adjusted(-40.0, -40.0, 40.0, 40.0))

    def _fit_scene(self):
        self._update_scene_rect()
        rect = self.scene.sceneRect()
        if rect.isValid() and rect.width() > 1e-6 and rect.height() > 1e-6:
            self.view.fitInView(rect, QtCore.Qt.KeepAspectRatio)

    def _collect_pins_payload(self):
        pins = []
        for idx, pin in enumerate(self._iter_pins()):
            name = str(pin.pin_name or "").strip() or "P{n}".format(n=idx + 1)
            pins.append(
                {
                    "name": name,
                    "pin_type": str(pin.pin_type or "Generic"),
                    "x": float(pin.pos().x()),
                    "y": float(pin.pos().y()),
                    "angle_deg": float(pin.angle_deg),
                    "sort_order": int(idx),
                }
            )
        return pins

    def _trace_items_to_svg_elements(self):
        elements = []
        for item in self._trace_items():
            meta = item.data(ROLE_TRACE_META) or {}
            kind = str(meta.get("type") or "")
            if kind == "line" and isinstance(item, QtWidgets.QGraphicsLineItem):
                ln = item.line()
                p1 = item.mapToScene(ln.p1())
                p2 = item.mapToScene(ln.p2())
                elements.append(
                    '<line x1="{:.3f}" y1="{:.3f}" x2="{:.3f}" y2="{:.3f}" />'.format(
                        float(p1.x()),
                        float(p1.y()),
                        float(p2.x()),
                        float(p2.y()),
                    )
                )
            elif kind == "rect" and isinstance(item, QtWidgets.QGraphicsRectItem):
                r = item.mapRectToScene(item.rect()).boundingRect()
                elements.append(
                    '<rect x="{:.3f}" y="{:.3f}" width="{:.3f}" height="{:.3f}" />'.format(
                        float(r.x()),
                        float(r.y()),
                        float(r.width()),
                        float(r.height()),
                    )
                )
            elif kind == "ellipse" and isinstance(item, QtWidgets.QGraphicsEllipseItem):
                r = item.mapRectToScene(item.rect()).boundingRect()
                elements.append(
                    '<ellipse cx="{:.3f}" cy="{:.3f}" rx="{:.3f}" ry="{:.3f}" />'.format(
                        float(r.center().x()),
                        float(r.center().y()),
                        float(r.width() * 0.5),
                        float(r.height() * 0.5),
                    )
                )
            elif kind == "polyline" and isinstance(item, QtWidgets.QGraphicsPathItem):
                path = item.path()
                pts = []
                for i in range(int(path.elementCount())):
                    el = path.elementAt(i)
                    spt = item.mapToScene(QtCore.QPointF(float(el.x), float(el.y)))
                    pts.append("{:.3f},{:.3f}".format(float(spt.x()), float(spt.y())))
                if len(pts) >= 2:
                    elements.append('<polyline points="{pts}" />'.format(pts=" ".join(pts)))
        return elements

    def _merge_svg_with_trace_overlay(self, base_svg, view_box):
        svg = str(base_svg or "")
        trace_elements = self._trace_items_to_svg_elements()
        if not trace_elements:
            return svg
        overlay = (
            '<g id="sgk_trace_overlay" stroke="#1565c0" stroke-width="1" '
            'stroke-linecap="round" stroke-linejoin="round" fill="none">\n'
            + "\n".join(trace_elements)
            + "\n</g>"
        )
        if svg.strip() and "<svg" in svg and "</svg>" in svg:
            cleaned = re.sub(
                r"<g[^>]*id=[\"']sgk_trace_overlay[\"'][\s\S]*?</g>",
                "",
                svg,
                flags=re.IGNORECASE,
            )
            idx = cleaned.lower().rfind("</svg>")
            if idx >= 0:
                return cleaned[:idx] + "\n" + overlay + "\n" + cleaned[idx:]
            return cleaned + "\n" + overlay

        vb = QtCore.QRectF(view_box)
        if not vb.isValid() or vb.width() <= 1e-6 or vb.height() <= 1e-6:
            vb = QtCore.QRectF(self.scene.sceneRect())
        return (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x:.3f} {y:.3f} {w:.3f} {h:.3f}">\n'
            "{overlay}\n"
            "</svg>"
        ).format(
            x=float(vb.x()),
            y=float(vb.y()),
            w=float(vb.width()),
            h=float(vb.height()),
            overlay=overlay,
        )

    def _save_symbol(self):
        name = str(self.edName.text() or "").strip()
        if not name:
            QtWidgets.QMessageBox.warning(self, _tr("Fehler"), _tr("Name darf nicht leer sein."))
            return None
        svg_input = str(self.teSvg.toPlainText() or "")
        code = str(self.edCode.text() or "").strip()
        desc = str(self.edDescription.text() or "")
        cat = self.cbCategory.currentData(QtCore.Qt.UserRole)
        try:
            cat = int(cat) if cat is not None else None
        except Exception:
            cat = None

        vb = self.svg_item.view_box()
        vb_x = float(vb.x())
        vb_y = float(vb.y())
        vb_w = float(vb.width())
        vb_h = float(vb.height())
        svg = self._merge_svg_with_trace_overlay(svg_input, vb)
        if svg != svg_input:
            self.teSvg.setPlainText(svg)
            self.svg_item.set_svg(svg)
            vb = self.svg_item.view_box()
            vb_x = float(vb.x())
            vb_y = float(vb.y())
            vb_w = float(vb.width())
            vb_h = float(vb.height())

        sid = int(self._symbol_id or 0)
        if sid <= 0:
            sid = int(
                self._db_exec(
                    "INSERT INTO sgk_elec_symbol("
                    "category_id, name, code, description, svg_source, viewbox_x, viewbox_y, viewbox_w, viewbox_h, version, is_active"
                    ") VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,1,1)",
                    (cat, name, code if code else None, desc, svg, vb_x, vb_y, vb_w, vb_h),
                    fetch_last_id=True,
                )
                or 0
            )
        else:
            self._db_exec(
                "UPDATE sgk_elec_symbol SET category_id=%s, name=%s, code=%s, description=%s, "
                "svg_source=%s, viewbox_x=%s, viewbox_y=%s, viewbox_w=%s, viewbox_h=%s WHERE id=%s",
                (cat, name, code if code else None, desc, svg, vb_x, vb_y, vb_w, vb_h, sid),
            )

        if sid <= 0:
            return None

        self._db_exec("DELETE FROM sgk_elec_symbol_pin WHERE symbol_id=%s", (sid,))
        for p in self._collect_pins_payload():
            self._db_exec(
                "INSERT INTO sgk_elec_symbol_pin(symbol_id, name, pin_type, x, y, angle_deg, is_bus, sort_order) "
                "VALUES (%s,%s,%s,%s,%s,%s,0,%s)",
                (
                    sid,
                    p["name"],
                    p["pin_type"],
                    float(p["x"]),
                    float(p["y"]),
                    float(p["angle_deg"]),
                    int(p["sort_order"]),
                ),
            )
        self._symbol_id = sid
        self.lbId.setText(str(sid))
        return sid

    def _load_symbol_row(self, sid):
        rows = self._db_rows(
            "SELECT id, name, code, svg_source, category_id, description FROM sgk_elec_symbol WHERE id=%s LIMIT 1",
            (int(sid),),
        )
        if not rows:
            return {
                "id": int(sid),
                "name": str(self.edName.text() or ""),
                "code": str(self.edCode.text() or ""),
                "svg": str(self.teSvg.toPlainText() or ""),
                "category_id": self.cbCategory.currentData(QtCore.Qt.UserRole),
                "description": str(self.edDescription.text() or ""),
            }
        r = rows[0]
        return {
            "id": int(_row_get(r, "id", 0) or sid),
            "name": str(_row_get(r, "name", 1) or ""),
            "code": str(_row_get(r, "code", 2) or ""),
            "svg": str(_row_get(r, "svg_source", 3) or ""),
            "category_id": _row_get(r, "category_id", 4),
            "description": str(_row_get(r, "description", 5) or ""),
        }

    def _on_save(self):
        try:
            self._finish_polyline()
            sid = self._save_symbol()
            if not sid:
                return
            self._result = self._load_symbol_row(sid)
            self.accept()
        except Exception as exc:
            QtWidgets.QMessageBox.warning(self, _tr("Fehler"), str(exc))

    def result_symbol(self):
        return dict(self._result or {})


def open_symbol_designer_dialog(parent=None, symbol_row=None, preset_category_id=None, pin_only=False):
    try:
        row = dict(symbol_row or {})
        if preset_category_id is None:
            preset_category_id = row.get("category_id")
        dlg = SymbolDesignerDialog(row, preset_category_id=preset_category_id, parent=parent, pin_only=bool(pin_only))
        if dlg.exec_() != QtWidgets.QDialog.Accepted:
            return None
        return dlg.result_symbol()
    except Exception as exc:
        QtWidgets.QMessageBox.warning(parent, _tr("Fehler"), str(exc))
        return None


def _db_rows_global(query, params=None):
    conn = elec_db.connect()
    try:
        with conn.cursor() as cur:
            cur.execute(query, params or ())
            rows = cur.fetchall()
        return rows or []
    finally:
        try:
            conn.close()
        except Exception:
            pass


def _db_exec_global(query, params=None):
    conn = elec_db.connect()
    try:
        with conn.cursor() as cur:
            cur.execute(query, params or ())
        return True
    finally:
        try:
            conn.close()
        except Exception:
            pass


def _shape_to_svg_elements(shape_rows, vb):
    vb = QtCore.QRectF(vb)
    if not vb.isValid() or vb.width() <= 1e-6 or vb.height() <= 1e-6:
        vb = QtCore.QRectF(0.0, 0.0, 100.0, 100.0)
    vx = float(vb.x())
    vy = float(vb.y())
    vw = float(vb.width())
    vh = float(vb.height())

    def rf(v, d=0.0):
        try:
            return float(v)
        except Exception:
            return float(d)

    out = []
    for row in list(shape_rows or []):
        kind = str((row or {}).get("type", "") or "").strip().lower()
        if kind == "line":
            x1 = vx + rf((row or {}).get("x1_rel", 0.0), 0.0) * vw
            y1 = vy + (1.0 - rf((row or {}).get("y1_rel", 0.0), 0.0)) * vh
            x2 = vx + rf((row or {}).get("x2_rel", 0.0), 0.0) * vw
            y2 = vy + (1.0 - rf((row or {}).get("y2_rel", 0.0), 0.0)) * vh
            out.append('<line x1="{:.3f}" y1="{:.3f}" x2="{:.3f}" y2="{:.3f}" />'.format(x1, y1, x2, y2))
            continue

        x_rel = rf((row or {}).get("x_rel", 0.0), 0.0)
        y_rel = rf((row or {}).get("y_rel", 0.0), 0.0)
        w_rel = abs(rf((row or {}).get("w_rel", 0.0), 0.0))
        h_rel = abs(rf((row or {}).get("h_rel", 0.0), 0.0))
        x = vx + x_rel * vw
        y = vy + (1.0 - (y_rel + h_rel)) * vh
        w = max(0.0, w_rel * vw)
        h = max(0.0, h_rel * vh)

        if kind == "rect":
            out.append('<rect x="{:.3f}" y="{:.3f}" width="{:.3f}" height="{:.3f}" />'.format(x, y, w, h))
        elif kind == "ellipse":
            cx = x + (0.5 * w)
            cy = y + (0.5 * h)
            out.append('<ellipse cx="{:.3f}" cy="{:.3f}" rx="{:.3f}" ry="{:.3f}" />'.format(cx, cy, 0.5 * w, 0.5 * h))
        elif kind == "polygon":
            n = max(3, min(24, int((row or {}).get("sides", 5) or 5)))
            cx = x + (0.5 * w)
            cy = y + (0.5 * h)
            rx = max(1e-6, 0.5 * w)
            ry = max(1e-6, 0.5 * h)
            pts = []
            for i in range(n):
                a = (-0.5 * 3.141592653589793) + (2.0 * 3.141592653589793 * (float(i) / float(n)))
                px = cx + rx * math.cos(a)
                py = cy + ry * math.sin(a)
                pts.append("{:.3f},{:.3f}".format(px, py))
            out.append('<polygon points="{pts}" />'.format(pts=" ".join(pts)))
        elif kind == "text":
            txt = str((row or {}).get("text", "") or "").strip()
            if txt:
                out.append(
                    '<text x="{:.3f}" y="{:.3f}" font-size="{:.3f}">{}</text>'.format(
                        x + 2.0,
                        y + max(10.0, min(h, 14.0)),
                        max(1.0, min(64.0, rf((row or {}).get("font_size", 8), 8))),
                        txt.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"),
                    )
                )
    return out


def _merge_overlay_svg(base_svg, overlay_elements):
    svg = str(base_svg or "")
    if not overlay_elements:
        return svg
    overlay = (
        '<g id="sgk_master_overlay" stroke="#1565c0" stroke-width="1" '
        'stroke-linecap="round" stroke-linejoin="round" fill="none">\n'
        + "\n".join(list(overlay_elements))
        + "\n</g>"
    )
    if svg.strip() and "<svg" in svg and "</svg>" in svg:
        cleaned = re.sub(
            r"<g[^>]*id=[\"']sgk_master_overlay[\"'][\s\S]*?</g>",
            "",
            svg,
            flags=re.IGNORECASE,
        )
        idx = cleaned.lower().rfind("</svg>")
        if idx >= 0:
            return cleaned[:idx] + "\n" + overlay + "\n" + cleaned[idx:]
        return cleaned + "\n" + overlay
    return "<svg xmlns=\"http://www.w3.org/2000/svg\">\n" + overlay + "\n</svg>"


def _symbol_viewbox_from_svg(svg_text):
    try:
        renderer = QtSvg.QSvgRenderer(QtCore.QByteArray(str(svg_text or "").encode("utf-8")))
        vb = renderer.viewBoxF()
        if vb.isValid() and vb.width() > 1e-6 and vb.height() > 1e-6:
            return QtCore.QRectF(vb)
    except Exception:
        pass
    return QtCore.QRectF(0.0, 0.0, 120.0, 80.0)


def open_symbol_master_designer_dialog(parent=None, symbol_row=None):
    row = dict(symbol_row or {})
    sid = int(row.get("id", 0) or 0)
    if sid <= 0:
        return None

    rows = _db_rows_global(
        "SELECT id, category_id, name, code, description, svg_source FROM sgk_elec_symbol WHERE id=%s LIMIT 1",
        (sid,),
    )
    if not rows:
        return None
    src = dict(rows[0] or {})
    svg_source = str(src.get("svg_source", "") or "")

    temp_svg_path = ""
    try:
        from sgk_library.elektro.ui.template_editor_dialog import TemplateEditorDialog
        from sgk_library.i18n import tr as _tr_tpl

        template_row = {"id": 0, "name": str(src.get("name", "") or "Symbol"), "xml_source": "", "source_file": ""}
        dlg = TemplateEditorDialog(template_row, [], parent=parent, designer_mode="symbol")
        dlg.setWindowTitle(_tr("Symbol Master Designer"))
        try:
            dlg._workspace_scale_ratio = "1:1"
            dlg._workspace_page_format = "A4"
            dlg._workspace_orientation = "landscape"
            dlg._store_workspace_for_current_mode()
        except Exception:
            pass

        loaded_into_symbol_workspace = False
        try:
            symbol_payload = {
                "id": int(src.get("id", 0) or 0),
                "name": str(src.get("name", "") or ""),
                "code": str(src.get("code", "") or ""),
                "svg": str(svg_source or ""),
                "category_id": src.get("category_id"),
                "description": str(src.get("description", "") or ""),
            }
            if hasattr(dlg, "_set_selected_symbol"):
                dlg._set_selected_symbol(dict(symbol_payload), add_history=False)
                loaded_into_symbol_workspace = True
        except Exception:
            loaded_into_symbol_workspace = False
        if not loaded_into_symbol_workspace:
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".svg")
            temp_svg_path = str(tmp.name)
            tmp.close()
            with open(temp_svg_path, "w", encoding="utf-8", errors="replace") as f:
                f.write(svg_source)
            try:
                dlg._bg_image_path = temp_svg_path
            except Exception:
                pass
        try:
            dlg._set_left_panel_visible(False, mode="field")
            dlg._set_ribbon_tab(_tr_tpl("Zeichnen"))
        except Exception:
            pass
        try:
            dlg._redraw_preview()
            dlg._fit_preview_scene()
        except Exception:
            pass

        if dlg.exec_() != QtWidgets.QDialog.Accepted:
            return None
        payload = dlg.result_payload() or {}
        shapes = list(payload.get("shapes") or [])
        vb = _symbol_viewbox_from_svg(svg_source)
        overlay = _shape_to_svg_elements(shapes, vb)
        merged_svg = _merge_overlay_svg(svg_source, overlay)
        _db_exec_global("UPDATE sgk_elec_symbol SET svg_source=%s WHERE id=%s", (merged_svg, sid))

        fresh = _db_rows_global(
            "SELECT id, name, code, svg_source, category_id, description FROM sgk_elec_symbol WHERE id=%s LIMIT 1",
            (sid,),
        )
        if fresh:
            fr = fresh[0]
            return {
                "id": int(_row_get(fr, "id", 0) or sid),
                "name": str(_row_get(fr, "name", 1) or ""),
                "code": str(_row_get(fr, "code", 2) or ""),
                "svg": str(_row_get(fr, "svg_source", 3) or ""),
                "category_id": _row_get(fr, "category_id", 4),
                "description": str(_row_get(fr, "description", 5) or ""),
            }
        return None
    except Exception as exc:
        QtWidgets.QMessageBox.warning(parent, _tr("Fehler"), str(exc))
        return None
    finally:
        if temp_svg_path:
            try:
                os.remove(temp_svg_path)
            except Exception:
                pass
