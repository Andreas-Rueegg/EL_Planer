# -*- coding: utf-8 -*-
"""
ELEKTRO schema panel (multi-page 2D editor skeleton)

First scaffold:
- multi-page scenes
- grid background
- page navigation
- placeholder symbol library table
- data model stub for linking placed symbols to SGK assets (for BOM later)

Design note:
We use a QGraphicsView/QGraphicsScene for a 2D canvas. Multi-page is implemented
as one scene per page, switched via a page list.
"""

# FreeCAD imports are only available inside FreeCAD.
import FreeCAD as App
import FreeCADGui as Gui

import os

from sgk_library.elektro import db as elec_db
from sgk_library.i18n import current_language

try:
    from PySide2 import QtCore, QtGui, QtWidgets, QtSvg
except Exception:
    from PySide6 import QtCore, QtGui, QtWidgets, QtSvg


def _res_icon(filename: str) -> str:
    """Absolute path to an icon in SGK_Library/Resources/icons.

    The ELEKTRO panel lives inside the SGK_Library addon. Icons are stored
    at SGK_Library/Resources/icons.
    """
    base_dir = os.path.abspath(
        os.path.join(
            os.path.dirname(__file__),
            "..", "..", "..", "..",  # -> SGK_Library
            "Resources", "icons",
        )
    )
    return os.path.join(base_dir, filename)


def _ensure_schema_object(doc):
    """
    Create a lightweight FeaturePython container that serializes with the FCStd.

    Stores schema JSON (pages, items) and basic settings.
    """
    name = "SGK_ElektroSchema"
    obj = doc.getObject(name)
    if obj:
        return obj
    obj = doc.addObject("App::FeaturePython", name)
    obj.Label = "ELEKTRO Schema"
    if not hasattr(obj, "SchemaJSON"):
        obj.addProperty("App::PropertyString", "SchemaJSON", "ELEKTRO", "Schema data as JSON")
        obj.SchemaJSON = ""
    if not hasattr(obj, "SchemaVersion"):
        obj.addProperty("App::PropertyInteger", "SchemaVersion", "ELEKTRO", "Schema format version")
        obj.SchemaVersion = 1
    return obj


def show_elektro_panel():
    mw = Gui.getMainWindow()

    # Reuse an existing dock if present
    dock_name = "SGK_ELEKTRO_Dock"
    for dw in mw.findChildren(QtWidgets.QDockWidget):
        if dw.objectName() == dock_name:
            dw.raise_()
            dw.show()
            return

    dock = QtWidgets.QDockWidget("ELEKTRO", mw)
    dock.setObjectName(dock_name)
    dock.setFeatures(QtWidgets.QDockWidget.DockWidgetMovable |
                     QtWidgets.QDockWidget.DockWidgetFloatable |
                     QtWidgets.QDockWidget.DockWidgetClosable)

    panel = ElektroPanel(dock)
    dock.setWidget(panel)
    mw.addDockWidget(QtCore.Qt.RightDockWidgetArea, dock)
    dock.show()
    dock.raise_()


class SchemaCanvasView(QtWidgets.QGraphicsView):
    """2D canvas with paper background + grid.

    - Background is a grey workspace
    - Paper rectangle (A4/A3 etc.) is drawn in the center
    - Grid is drawn only inside the paper area
    """

    FORMATS_MM = {
        "A4 Portrait": (210.0, 297.0),
        "A4 Landscape": (297.0, 210.0),
        "A3 Portrait": (297.0, 420.0),
        "A3 Landscape": (420.0, 297.0),
    }

    def __init__(self, parent=None):
        super().__init__(parent)
        self._scene = QtWidgets.QGraphicsScene(self)
        self.setScene(self._scene)

        self.setRenderHint(QtGui.QPainter.Antialiasing, True)
        self.setDragMode(QtWidgets.QGraphicsView.ScrollHandDrag)
        self.setViewportUpdateMode(QtWidgets.QGraphicsView.BoundingRectViewportUpdate)

        # schematic units (later: mm) – we treat 1 unit == 1 mm for now
        self.grid_spacing = 10.0
        self.grid_enabled = True

        self.paper_format_name = "A4 Portrait"
        self.paper_w, self.paper_h = self.FORMATS_MM[self.paper_format_name]
        self.paper_margin = 10.0  # workspace margin around paper in scene units

        self._apply_scene_rect()

    @property
    def scene_obj(self):
        return self._scene

    def set_scene_obj(self, s):
        self._scene = s
        self.setScene(self._scene)
        self._apply_scene_rect()

    def set_paper_format(self, name: str):
        if name not in self.FORMATS_MM:
            return
        self.paper_format_name = name
        self.paper_w, self.paper_h = self.FORMATS_MM[name]
        self._apply_scene_rect()
        self.viewport().update()

    def _apply_scene_rect(self):
        # Center paper at (0,0) so navigation is stable.
        w, h = float(self.paper_w), float(self.paper_h)
        m = float(self.paper_margin)
        rect = QtCore.QRectF(-(w/2.0 + m), -(h/2.0 + m), w + 2*m, h + 2*m)
        self._scene.setSceneRect(rect)

    def _paper_rect(self) -> QtCore.QRectF:
        w, h = float(self.paper_w), float(self.paper_h)
        return QtCore.QRectF(-w/2.0, -h/2.0, w, h)

    def drawBackground(self, painter, rect):
        # workspace background
        painter.fillRect(rect, QtGui.QColor(120, 120, 120))

        # draw paper
        paper = self._paper_rect()
        painter.fillRect(paper, QtGui.QColor(255, 255, 255))

        pen_border = QtGui.QPen(QtGui.QColor(30, 30, 30))
        pen_border.setWidthF(0.0)
        painter.setPen(pen_border)
        painter.drawRect(paper)

        # optional titleblock placeholder (simple)
        tb_w, tb_h = min(80.0, paper.width() * 0.35), 25.0
        tb = QtCore.QRectF(paper.right() - tb_w - 5.0, paper.bottom() - tb_h - 5.0, tb_w, tb_h)
        painter.drawRect(tb)

        # grid inside paper
        if not self.grid_enabled:
            return

        spacing = float(self.grid_spacing)
        if spacing <= 0:
            return

        clip = paper.intersected(rect)
        if clip.isEmpty():
            return

        painter.save()
        painter.setClipRect(clip)

        pen = QtGui.QPen(QtGui.QColor(220, 220, 220))
        pen.setWidthF(0.0)
        painter.setPen(pen)

        left = clip.left() - (clip.left() % spacing)
        top = clip.top() - (clip.top() % spacing)

        x = left
        while x <= clip.right():
            painter.drawLine(QtCore.QPointF(x, clip.top()), QtCore.QPointF(x, clip.bottom()))
            x += spacing

        y = top
        while y <= clip.bottom():
            painter.drawLine(QtCore.QPointF(clip.left(), y), QtCore.QPointF(clip.right(), y))
            y += spacing

        painter.restore()


class ElektroPanel(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ELEKTRO_PanelRoot")

        doc = App.ActiveDocument
        self.schema_obj = _ensure_schema_object(doc) if doc else None

        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(6)

        # top bar
        top = QtWidgets.QHBoxLayout()
        self.btnNewPage = QtWidgets.QToolButton()
        self.btnNewPage.setText("+ Seite")
        self.btnDelPage = QtWidgets.QToolButton()
        self.btnDelPage.setText("- Seite")
        self.cbGrid = QtWidgets.QCheckBox("Grid")
        self.cbGrid.setChecked(True)
        self.spGrid = QtWidgets.QDoubleSpinBox()
        self.spGrid.setRange(1.0, 200.0)
        self.spGrid.setValue(10.0)
        self.spGrid.setSuffix(" u")

        top.addWidget(self.btnNewPage)
        top.addWidget(self.btnDelPage)
        top.addSpacing(12)
        top.addStretch(1)
        top.addWidget(self.cbGrid)
        top.addWidget(QtWidgets.QLabel("Raster:"))
        top.addWidget(self.spGrid)
        layout.addLayout(top)

        
        # --- 3 column layout (Library | Pages | Worksheet) ---
        self.splitMain = QtWidgets.QSplitter()
        self.splitMain.setOrientation(QtCore.Qt.Horizontal)

        # Column 1: Icon Library (auto-hide)
        # Left panel: Pages (top) + Library (bottom, two columns)
        navWrap = QtWidgets.QWidget()
        navWrapL = QtWidgets.QVBoxLayout(navWrap)
        navWrapL.setContentsMargins(0, 0, 0, 0)
        navWrapL.setSpacing(0)

        self.navSplit = QtWidgets.QSplitter(QtCore.Qt.Vertical)
        self.navSplit.setObjectName("ELEKTRO_NavSplit")

        # --- Top: Pages
        pages = QtWidgets.QWidget()
        pagesL = QtWidgets.QVBoxLayout(pages)
        pagesL.setContentsMargins(6, 6, 6, 6)
        pagesL.setSpacing(6)
        pagesL.addWidget(QtWidgets.QLabel("Seiten"))
        self.listPages = QtWidgets.QListWidget()
        self.listPages.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        pagesL.addWidget(self.listPages)

        # --- Bottom: Library (Categories + Symbols)
        lib = QtWidgets.QWidget()
        libL = QtWidgets.QVBoxLayout(lib)
        libL.setContentsMargins(6, 6, 6, 6)
        libL.setSpacing(6)

        libHeader = QtWidgets.QWidget()
        libHeaderL = QtWidgets.QHBoxLayout(libHeader)
        libHeaderL.setContentsMargins(0, 0, 0, 0)
        libHeaderL.setSpacing(6)

        lbTitle = QtWidgets.QLabel("Bibliothek")
        f = lbTitle.font()
        f.setBold(True)
        lbTitle.setFont(f)
        libHeaderL.addWidget(lbTitle, 1)

        self.btnLibManager = QtWidgets.QToolButton()
        self.btnLibManager.setAutoRaise(True)
        self.btnLibManager.setToolTip("Kategorien/Symbole verwalten & SVG importieren")
        self.btnLibManager.setFixedSize(24, 24)
        self.btnLibManager.setIconSize(QtCore.QSize(16, 16))

        ip = _res_icon("sgk_elektro_library.svg")
        if ip and os.path.isfile(ip):
            self.btnLibManager.setIcon(QtGui.QIcon(ip))
        else:
            self.btnLibManager.setText("⚙")
        self.btnLibManager.clicked.connect(self._open_library_manager_dialog)
        libHeaderL.addWidget(self.btnLibManager, 0)

        libL.addWidget(libHeader, 0)

        self.libSplit = QtWidgets.QSplitter(QtCore.Qt.Horizontal)
        self.libSplit.setObjectName("ELEKTRO_LibSplit")

        # Categories tree (left)
        self.treeCats = QtWidgets.QTreeWidget()
        self.treeCats.setHeaderHidden(True)
        self.treeCats.setObjectName("ELEKTRO_IconTree")

        # Symbols list (right)
        symWrap = QtWidgets.QWidget()
        symWrapL = QtWidgets.QVBoxLayout(symWrap)
        symWrapL.setContentsMargins(0, 0, 0, 0)
        symWrapL.setSpacing(6)

        # Search + paging
        self.edSymSearch = QtWidgets.QLineEdit()
        self.edSymSearch.setPlaceholderText("Suche Symbolname...")
        self.btnSymPrev = QtWidgets.QToolButton()
        self.btnSymPrev.setText("◀")
        self.btnSymNext = QtWidgets.QToolButton()
        self.btnSymNext.setText("▶")
        self.lbSymPage = QtWidgets.QLabel("0/0")
        _row = QtWidgets.QHBoxLayout()
        _row.setContentsMargins(0, 0, 0, 0)
        _row.addWidget(self.edSymSearch, 1)
        _row.addWidget(self.btnSymPrev, 0)
        _row.addWidget(self.lbSymPage, 0)
        _row.addWidget(self.btnSymNext, 0)
        symWrapL.addLayout(_row)

        self.listSymbols = QtWidgets.QListWidget()
        self.listSymbols.setViewMode(QtWidgets.QListView.IconMode)
        self.listSymbols.setResizeMode(QtWidgets.QListView.Adjust)
        self.listSymbols.setMovement(QtWidgets.QListView.Static)
        self.listSymbols.setIconSize(QtCore.QSize(48, 48))
        self.listSymbols.setSpacing(8)
        self.listSymbols.setObjectName("ELEKTRO_SymbolList")
        symWrapL.addWidget(self.listSymbols, 1)

        self.libSplit.addWidget(self.treeCats)
        self.libSplit.addWidget(symWrap)

        try:
            self.libSplit.setStretchFactor(0, 0)
            self.libSplit.setStretchFactor(1, 1)
        except Exception:
            pass

        libL.addWidget(self.libSplit, 1)

        self.navSplit.addWidget(pages)
        self.navSplit.addWidget(lib)
        try:
            self.navSplit.setStretchFactor(0, 0)
            self.navSplit.setStretchFactor(1, 1)
        except Exception:
            pass

        navWrapL.addWidget(self.navSplit, 1)
        self.splitMain.addWidget(navWrap)

        # Column 3: Worksheet / Canvas (paper look)
        ws = QtWidgets.QWidget()
        wsL = QtWidgets.QVBoxLayout(ws)
        wsL.setContentsMargins(0, 0, 0, 0)
        wsL.setSpacing(6)

        wsTop = QtWidgets.QHBoxLayout()
        wsTop.addWidget(QtWidgets.QLabel("Format:"))
        self.cbFormat = QtWidgets.QComboBox()
        self.cbFormat.addItems(list(SchemaCanvasView.FORMATS_MM.keys()))
        self.cbFormat.setCurrentText(self.canvas.paper_format_name if hasattr(self, "canvas") else "A4 Portrait")
        wsTop.addWidget(self.cbFormat)
        wsTop.addStretch(1)
        wsL.addLayout(wsTop)

        self.canvas = SchemaCanvasView()
        wsL.addWidget(self.canvas)
        self.splitMain.addWidget(ws)

        # Stretch: Pages fixed-ish, Worksheet expands
        self.splitMain.setStretchFactor(0, 0)
        self.splitMain.setStretchFactor(1, 1)

        # initial sizes: collapsed library (only handle), pages, worksheet
        self._lib_expanded = False
        self._lib_collapsed_w = 28
        self._lib_expanded_w = 280
        self._pages_w = 180
        self.splitMain.setSizes([self._pages_w, 900])

        layout.addWidget(self.splitMain)


        # wire
        self.btnNewPage.clicked.connect(self.add_page)
        self.btnDelPage.clicked.connect(self.delete_page)
        self.listPages.currentRowChanged.connect(self.on_page_changed)
        self.cbGrid.toggled.connect(self.on_grid_toggle)
        self.spGrid.valueChanged.connect(self.on_grid_spacing)

        self.cbFormat.currentTextChanged.connect(self.on_format_changed)
        self.treeCats.itemSelectionChanged.connect(self.on_category_selected)
        self.edSymSearch.textChanged.connect(self.on_symbol_search_changed)
        self.btnSymPrev.clicked.connect(lambda: self._change_symbol_page(-1))
        self.btnSymNext.clicked.connect(lambda: self._change_symbol_page(1))
        self.listSymbols.itemDoubleClicked.connect(self.on_symbol_double_clicked)
        try:
            self.listPages.itemSelectionChanged.connect(self.on_page_selected)
        except Exception:
            pass

        # auto-hide library: collapse when mouse leaves the library panel and it loses focus
        self._lib_hide_timer = QtCore.QTimer(self)
        self._lib_hide_timer.setSingleShot(True)
        self._lib_hide_timer.timeout.connect(self._maybe_collapse_library)
        self.treeCats.installEventFilter(self)
        self.listSymbols.installEventFilter(self)

        # init
        self._init_library_browser()
        self.refresh_pages_from_schema()
        if self.listPages.count() == 0:
            self.add_page()
        try:
            from sgk_library.elektro.ui.schema_mdi_view import open_or_focus_schema_view
            page_no = self._selected_page_no()
            open_or_focus_schema_view(page_no=page_no)
        except Exception:
            pass
        # --- Library auto-hide behavior ---
        # NOTE: these are proper class methods (keep indentation!)

    # -------------------------
    # Symbol browser (DB)
    # -------------------------
    def _init_library_browser(self):
        self._cat_map = {}
        self._cat_children = {}
        self._sym_icon_cache = {}
        self._current_cat_id = None
        self._sym_page = 0
        self._sym_page_size = 200
        self._sym_total = 0
        try:
            self.treeCats.clear()
            self.listSymbols.clear()
        except Exception:
            pass
        self._load_categories_tree()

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

    def _row_get(self, row, key, idx):
        if isinstance(row, dict):
            return row.get(key)
        return row[idx] if row and len(row) > idx else None

    def _load_categories_tree(self):
        rows = self._db_rows(
            "SELECT id, parent_id, name, code "
            "FROM sgk_elec_symbol_category "
            "ORDER BY COALESCE(parent_id,0), name"
        )
        self._cat_map.clear()
        self._cat_children.clear()

        for r in rows:
            cid = int(self._row_get(r, "id", 0))
            pid = self._row_get(r, "parent_id", 1)
            pid = int(pid) if pid is not None else None
            name = self._row_get(r, "name", 2) or ""
            code = self._row_get(r, "code", 3) or ""
            self._cat_map[cid] = {"id": cid, "parent_id": pid, "name": name, "code": code}
            self._cat_children.setdefault(pid, []).append(cid)

        self.treeCats.clear()
        for cid in self._cat_children.get(None, []):
            it = QtWidgets.QTreeWidgetItem([self._cat_map[cid]["name"]])
            it.setData(0, QtCore.Qt.UserRole, cid)
            self.treeCats.addTopLevelItem(it)
            self._populate_children(it, cid)
        self.treeCats.expandToDepth(1)

    def _populate_children(self, parent_item, parent_id):
        for cid in self._cat_children.get(parent_id, []):
            it = QtWidgets.QTreeWidgetItem([self._cat_map[cid]["name"]])
            it.setData(0, QtCore.Qt.UserRole, cid)
            parent_item.addChild(it)
            self._populate_children(it, cid)

    def _selected_category_id(self):
        it = self.treeCats.currentItem()
        if not it:
            return None
        try:
            return int(it.data(0, QtCore.Qt.UserRole))
        except Exception:
            return None

    def on_category_selected(self):
        cid = self._selected_category_id()
        if not cid:
            return
        self._current_cat_id = cid
        self._sym_page = 0
        self._reload_symbols()

    def on_symbol_search_changed(self, txt):
        self._sym_page = 0
        self._reload_symbols()

    def _change_symbol_page(self, delta):
        if self._sym_total <= 0:
            return
        pages = max(1, (self._sym_total + self._sym_page_size - 1) // self._sym_page_size)
        self._sym_page = max(0, min(pages - 1, self._sym_page + int(delta)))
        self._reload_symbols()

    def _reload_symbols(self):
        cid = self._current_cat_id
        if not cid:
            return

        search = (self.edSymSearch.text() or "").strip()
        lang = str(current_language() or "en").strip().lower() or "en"
        where = "s.category_id=%s"
        params = [lang, cid]
        if search:
            where += " AND COALESCE(si_lang.name, si_en.name, s.name) LIKE %s"
            params.append(f"%{search}%")

        try:
            tot = self._db_rows(
                "SELECT COUNT(*) "
                "FROM sgk_elec_symbol s "
                "LEFT JOIN sgk_elec_symbol_i18n si_lang ON si_lang.symbol_id=s.id AND si_lang.lang=%s "
                "LEFT JOIN sgk_elec_symbol_i18n si_en ON si_en.symbol_id=s.id AND si_en.lang='en' "
                f"WHERE {where}",
                params,
            )
            use_i18n = True
        except Exception:
            use_i18n = False
            fallback_where = "category_id=%s"
            fallback_params = [cid]
            if search:
                fallback_where += " AND name LIKE %s"
                fallback_params.append(f"%{search}%")
            tot = self._db_rows(f"SELECT COUNT(*) FROM sgk_elec_symbol WHERE {fallback_where}", fallback_params)
        self._sym_total = int(self._row_get(tot[0], "COUNT(*)", 0) or 0) if tot else 0

        pages = max(1, (self._sym_total + self._sym_page_size - 1) // self._sym_page_size)
        try:
            self.lbSymPage.setText(f"{self._sym_page+1}/{pages}")
        except Exception:
            pass

        offset = self._sym_page * self._sym_page_size
        if use_i18n:
            rows = self._db_rows(
                "SELECT s.id AS id, COALESCE(si_lang.name, si_en.name, s.name) AS disp_name, s.svg_source AS svg_source "
                "FROM sgk_elec_symbol s "
                "LEFT JOIN sgk_elec_symbol_i18n si_lang ON si_lang.symbol_id=s.id AND si_lang.lang=%s "
                "LEFT JOIN sgk_elec_symbol_i18n si_en ON si_en.symbol_id=s.id AND si_en.lang='en' "
                f"WHERE {where} ORDER BY disp_name LIMIT %s OFFSET %s",
                params + [self._sym_page_size, offset],
            )
        else:
            fallback_where = "category_id=%s"
            fallback_params = [cid]
            if search:
                fallback_where += " AND name LIKE %s"
                fallback_params.append(f"%{search}%")
            rows = self._db_rows(
                f"SELECT id, name AS disp_name, svg_source FROM sgk_elec_symbol WHERE {fallback_where} ORDER BY disp_name LIMIT %s OFFSET %s",
                fallback_params + [self._sym_page_size, offset],
            )

        self.listSymbols.clear()
        for r in rows:
            sid = int(self._row_get(r, "id", 0))
            name = self._row_get(r, "disp_name", 1) or ""
            svg = self._row_get(r, "svg_source", 2) or ""

            item = QtWidgets.QListWidgetItem(name)
            item.setData(QtCore.Qt.UserRole, sid)

            ico = self._sym_icon_cache.get(sid)
            if ico is None:
                ico = self._svg_to_icon(svg, 64, 64)
                self._sym_icon_cache[sid] = ico
            if ico:
                item.setIcon(ico)

            self.listSymbols.addItem(item)

    def _svg_to_icon(self, svg_text, w, h):
        if not svg_text:
            return None
        try:
            renderer = QtSvg.QSvgRenderer(QtCore.QByteArray(svg_text.encode("utf-8")))
            img = QtGui.QImage(w, h, QtGui.QImage.Format_ARGB32)
            img.fill(QtCore.Qt.transparent)
            p = QtGui.QPainter(img)
            renderer.render(p)
            p.end()
            pm = QtGui.QPixmap.fromImage(img)
            return QtGui.QIcon(pm)
        except Exception:
            return None

    def _selected_page_no(self):
        item = self.listPages.currentItem()
        if not item:
            return None
        try:
            return int(item.data(QtCore.Qt.UserRole) or 0) or None
        except Exception:
            return None

    def refresh_pages_from_schema(self, select_page_no=None, select_page_name=None):
        try:
            from sgk_library.elektro.commands.schema_pages import (
                get_active_page,
                get_active_schema,
                list_pages,
                set_active_page,
            )
        except Exception:
            return

        doc = App.ActiveDocument
        if not doc:
            return

        schema = get_active_schema(doc, prefer_selection=True)
        pages = list_pages(schema) if schema else []
        active = get_active_page(doc, schema) if schema else None
        target_no = select_page_no
        if target_no is None and select_page_name:
            try:
                target_no = int(str(select_page_name).replace("Page", ""))
            except Exception:
                target_no = None
        if target_no is None:
            target_no = int((active or {}).get("no", 1) or 1)

        self.listPages.blockSignals(True)
        try:
            self.listPages.clear()
            target_row = -1
            for idx, page in enumerate(pages):
                page_no = int(page.get("no", idx + 1))
                page_name = page.get("name", "Page%03d" % page_no)
                page_title = (page.get("title", "") or "").strip()
                label = f"{page_name} | {page_title}" if page_title else page_name
                item = QtWidgets.QListWidgetItem(label)
                item.setData(QtCore.Qt.UserRole, page_no)
                self.listPages.addItem(item)
                if page_no == target_no:
                    target_row = idx

            if target_row < 0 and pages:
                target_row = 0
            if target_row >= 0:
                self.listPages.setCurrentRow(target_row)
                try:
                    set_active_page(doc, schema, pages[target_row]["no"])
                except Exception:
                    pass
        finally:
            self.listPages.blockSignals(False)

    def on_page_selected(self):
        page_no = self._selected_page_no()
        if not page_no:
            return

        try:
            from sgk_library.elektro.commands.schema_pages import (
                get_active_schema,
                set_active_page,
            )
            doc = App.ActiveDocument
            schema = get_active_schema(doc, prefer_selection=True) if doc else None
            if schema:
                set_active_page(doc, schema, page_no)
        except Exception:
            pass

        try:
            from sgk_library.elektro.ui.schema_mdi_view import open_or_focus_schema_view
            open_or_focus_schema_view(page_no=page_no)
        except Exception:
            pass

    def on_symbol_double_clicked(self, item):
        try:
            sid = int(item.data(QtCore.Qt.UserRole))
        except Exception:
            return
        try:
            App.Console.PrintMessage(f"[ELEKTRO] Symbol selected: id={sid} '{item.text()}'\n")
        except Exception:
            pass

    def open_library_manager(self):
        """Open library manager dialog (categories + SVG import)."""
        try:
            from .library_manager_dialog import LibraryManagerDialog
            dlg = LibraryManagerDialog(self)
            dlg.exec_()
            self._init_library_browser()
        except Exception as e:
            try:
                App.Console.PrintError("SGK ELEKTRO: failed to open library manager: %s\n" % e)
            except Exception:
                pass

    def _open_library_manager_dialog(self):
        # Compatibility alias used by existing button wiring.
        self.open_library_manager()

    def on_library_toggle(self, checked):
        return

    def expand_library(self):
        return

    def collapse_library(self):
        return

    def _maybe_collapse_library(self):
        # Auto-hide is intentionally disabled in this layout.
        return

    def eventFilter(self, obj, event):
        # Layout is always visible; no auto-hide logic.
        return False

    def on_format_changed(self, name):
        self.canvas.set_paper_format(name)

    def on_grid_toggle(self, on):
        self.canvas.grid_enabled = bool(on)
        self.canvas.viewport().update()

    def on_grid_spacing(self, v):
        try:
            self.canvas.grid_spacing = float(v)
            self.canvas.viewport().update()
        except Exception:
            pass

    def add_page(self):
        doc = App.ActiveDocument
        if not doc:
            return
        try:
            from sgk_library.elektro.commands.schema_pages import (
                append_page,
                get_active_schema,
            )
            schema = get_active_schema(doc, prefer_selection=True)
            if not schema:
                return
            page = append_page(doc, schema, title="")
            doc.recompute()
            self.refresh_pages_from_schema(select_page_no=(page or {}).get("no"))
            self.on_page_selected()
        except Exception as e:
            try:
                App.Console.PrintError("SGK ELEKTRO: add page failed: %s\n" % e)
            except Exception:
                pass

    def delete_page(self):
        doc = App.ActiveDocument
        if not doc:
            return
        try:
            from sgk_library.elektro.commands.schema_pages import (
                delete_page as delete_schema_page,
                get_active_page,
                get_active_schema,
            )
            schema = get_active_schema(doc, prefer_selection=True)
            if not schema:
                return

            active_page = get_active_page(doc, schema)
            if not active_page:
                return
            next_page = delete_schema_page(doc, schema, page_no=active_page.get("no"))
            doc.recompute()
            if next_page:
                self.refresh_pages_from_schema(select_page_no=next_page.get("no"))
                self.on_page_selected()
        except Exception as e:
            try:
                App.Console.PrintError("SGK ELEKTRO: delete page failed: %s\n" % e)
            except Exception:
                pass

    def on_page_changed(self, row):
        if row < 0:
            return
        self.on_page_selected()
