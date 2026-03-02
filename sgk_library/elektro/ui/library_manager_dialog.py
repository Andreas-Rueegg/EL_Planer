# -*- coding: utf-8 -*-
"""ELEKTRO - Library Manager (categories + symbol import)

This is a minimal first version:
- create categories (root/child)
- import SVG as a symbol into a selected category

All data is stored in the sgk_elec_* tables.
"""

from __future__ import annotations

from PySide2 import QtCore, QtGui, QtWidgets

from pathlib import Path

from sgk_library.elektro import db as elec_db
from sgk_library.elektro.importer.qet_importer import scan_qet_collection, parse_elmt_to_symbol
from sgk_library.elektro.importer import titleblock_importer as tb_importer


def _row_get_id(row):
    """Return the `id` column from a cursor.fetchone() row.

    Depending on the PyMySQL cursor class, `fetchone()` may return:
    - a tuple (default cursor)
    - a dict-like row (DictCursor)

    This helper makes the code compatible with both.
    """
    if row is None:
        return None
    if isinstance(row, dict):
        return row.get("id")
    # tuple / list
    return row[0] if len(row) else None


# -----------------------------
# QET import helpers
# -----------------------------

import hashlib


def _orientation_to_angle(ori: str) -> float:
    """Map QET terminal orientation to degrees.

    QET uses letters like N/E/S/W (commonly) or sometimes numeric degrees.
    We store degrees (0=East, 90=South) in DB.
    """
    if not ori:
        return 0.0
    s = str(ori).strip().upper()
    mapping = {
        'E': 0.0,
        'W': 180.0,
        'N': -90.0,
        'S': 90.0,
        'NE': -45.0,
        'NW': -135.0,
        'SE': 45.0,
        'SW': 135.0,
    }
    if s in mapping:
        return mapping[s]
    try:
        return float(s)
    except Exception:
        return 0.0


def _make_symbol_code(rel_cat: str, sym_code: str, filename: str) -> str:
    """Create a stable code that fits into VARCHAR(80).

    Your DB schema uses VARCHAR(80) for sgk_elec_symbol.code.
    If the path is too long, we truncate and append a sha1 suffix.
    """
    rel_cat = (rel_cat or '').strip('/').replace('\\', '/')
    sym_code = (sym_code or '').strip()
    base = f"qet::{rel_cat}/{sym_code}" if rel_cat else f"qet::{sym_code}"
    base = base.replace('\\', '/').replace(' ', '_').strip('/')
    if base == 'qet::' or not base:
        base = f"qet::{filename}"
    if len(base) <= 80:
        return base
    h = hashlib.sha1(base.encode('utf-8')).hexdigest()[:12]
    keep = 80 - 1 - len(h)
    return base[:keep] + '_' + h


class LibraryManagerDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("ELEKTRO - Icon Library Manager")
        self.resize(900, 600)

        self.tabs = QtWidgets.QTabWidget()
        self.tabCats = QtWidgets.QWidget()
        self.tabImport = QtWidgets.QWidget()
        self.tabQET = QtWidgets.QWidget()
        self.tabTitleblocks = QtWidgets.QWidget()

        self.tabs.addTab(self.tabCats, "Kategorien")
        self.tabs.addTab(self.tabImport, "Import SVG")
        self.tabs.addTab(self.tabQET, "Import QET (.elmt)")
        self.tabs.addTab(self.tabTitleblocks, "Import Titleblocks")

        mainL = QtWidgets.QVBoxLayout(self)
        mainL.addWidget(self.tabs)

        self._build_categories_tab()
        self._build_import_tab()
        self._build_qet_import_tab()
        self._build_titleblock_import_tab()

        self.refresh_categories()

    # -------------------------
    # Categories tab
    # -------------------------
    def _build_categories_tab(self):
        l = QtWidgets.QHBoxLayout(self.tabCats)

        self.treeCats = QtWidgets.QTreeWidget()
        self.treeCats.setHeaderLabels(["Kategorie", "ID"])
        self.treeCats.header().setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)
        self.treeCats.header().setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeToContents)
        l.addWidget(self.treeCats, 1)

        right = QtWidgets.QWidget()
        rL = QtWidgets.QVBoxLayout(right)
        rL.setContentsMargins(0, 0, 0, 0)

        form = QtWidgets.QGroupBox("Neue Kategorie")
        fL = QtWidgets.QFormLayout(form)
        self.edCatName = QtWidgets.QLineEdit()
        self.edCatCode = QtWidgets.QLineEdit()
        self.spSort = QtWidgets.QSpinBox()
        self.spSort.setRange(-999999, 999999)
        self.cbAsChild = QtWidgets.QCheckBox("Als Unterkategorie der Auswahl")
        self.cbAsChild.setChecked(True)

        fL.addRow("Name", self.edCatName)
        fL.addRow("Code", self.edCatCode)
        fL.addRow("Sort", self.spSort)
        fL.addRow("", self.cbAsChild)

        self.btnAddCat = QtWidgets.QPushButton("Kategorie erstellen")
        self.btnAddCat.clicked.connect(self.create_category)

        self.btnRefresh = QtWidgets.QPushButton("Aktualisieren")
        self.btnRefresh.clicked.connect(self.refresh_categories)

        rL.addWidget(form)
        rL.addWidget(self.btnAddCat)
        rL.addSpacing(12)
        rL.addWidget(self.btnRefresh)
        rL.addStretch(1)

        l.addWidget(right, 0)

    def _selected_category_id(self):
        it = self.treeCats.currentItem()
        if not it:
            return None
        try:
            return int(it.text(1))
        except Exception:
            return None

    def refresh_categories(self):
        self.treeCats.clear()

        # load all categories and build tree client-side
        conn = elec_db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT id, parent_id, name, sort_order
                       FROM sgk_elec_symbol_category
                       WHERE is_active=1
                       ORDER BY COALESCE(parent_id, 0), sort_order, name"""
                )
                rows = cur.fetchall()
        finally:
            conn.close()

        by_parent = {}
        for r in rows:
            by_parent.setdefault(r["parent_id"], []).append(r)

        def add_children(parent_item, parent_id):
            for r in by_parent.get(parent_id, []):
                it = QtWidgets.QTreeWidgetItem([r["name"], str(r["id"])])
                it.setData(0, QtCore.Qt.UserRole, r["id"])
                if parent_item is None:
                    self.treeCats.addTopLevelItem(it)
                else:
                    parent_item.addChild(it)
                add_children(it, r["id"])

        add_children(None, None)
        self.treeCats.expandAll()

    def create_category(self):
        name = self.edCatName.text().strip()
        if not name:
            QtWidgets.QMessageBox.warning(self, "Fehlt", "Bitte Kategorie-Name eingeben.")
            return
        code = self.edCatCode.text().strip() or None
        sort_order = int(self.spSort.value())

        parent_id = None
        if self.cbAsChild.isChecked():
            parent_id = self._selected_category_id()

        conn = elec_db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO sgk_elec_symbol_category(parent_id, name, code, sort_order)
                       VALUES (%s, %s, %s, %s)""",
                    (parent_id, name, code, sort_order),
                )
        finally:
            conn.close()

        self.edCatName.clear()
        self.edCatCode.clear()
        self.refresh_categories()

    # -------------------------
    # Import tab
    # -------------------------
    def _build_import_tab(self):
        l = QtWidgets.QVBoxLayout(self.tabImport)

        form = QtWidgets.QGroupBox("SVG Import")
        fL = QtWidgets.QFormLayout(form)

        self.cbCategory = QtWidgets.QComboBox()
        self.cbCategory.setMinimumWidth(420)

        self.edSymName = QtWidgets.QLineEdit()
        self.edSymCode = QtWidgets.QLineEdit()

        pathRow = QtWidgets.QHBoxLayout()
        self.edSvgPath = QtWidgets.QLineEdit()
        self.btnPickSvg = QtWidgets.QPushButton("…")
        self.btnPickSvg.setFixedWidth(36)
        self.btnPickSvg.clicked.connect(self.pick_svg)
        pathRow.addWidget(self.edSvgPath, 1)
        pathRow.addWidget(self.btnPickSvg, 0)

        fL.addRow("Kategorie", self.cbCategory)
        fL.addRow("Name", self.edSymName)
        fL.addRow("Code", self.edSymCode)
        fL.addRow("SVG Datei", pathRow)

        self.btnImport = QtWidgets.QPushButton("Importieren")
        self.btnImport.clicked.connect(self.import_svg)

        l.addWidget(form)
        l.addWidget(self.btnImport)
        l.addStretch(1)

        # refresh categories into combobox when tab becomes active
        self.tabs.currentChanged.connect(self._on_tab_changed)

    def _on_tab_changed(self, idx):
        if self.tabs.widget(idx) is self.tabImport:
            self._refresh_category_combo()
        elif self.tabs.widget(idx) is self.tabTitleblocks:
            self._refresh_titleblock_db_info()

    def _refresh_category_combo(self):
        self.cbCategory.clear()
        conn = elec_db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """SELECT id, name
                       FROM sgk_elec_symbol_category
                       WHERE is_active=1
                       ORDER BY name"""
                )
                rows = cur.fetchall()
        finally:
            conn.close()

        self.cbCategory.addItem("(keine)", None)
        for r in rows:
            self.cbCategory.addItem(f'{r["name"]} (#{r["id"]})', r["id"])

    def pick_svg(self):
        p, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "SVG auswählen", "", "SVG (*.svg);;Alle Dateien (*.*)"
        )
        if p:
            self.edSvgPath.setText(p)

    def import_svg(self):
        category_id = self.cbCategory.currentData()
        name = self.edSymName.text().strip()
        if not name:
            QtWidgets.QMessageBox.warning(self, "Fehlt", "Bitte Symbol-Name eingeben.")
            return
        code = self.edSymCode.text().strip() or None
        svg_path = self.edSvgPath.text().strip()
        if not svg_path:
            QtWidgets.QMessageBox.warning(self, "Fehlt", "Bitte SVG-Datei auswählen.")
            return

        try:
            with open(svg_path, "r", encoding="utf-8") as f:
                svg_source = f.read()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Fehler", f"SVG konnte nicht gelesen werden:\n{e}")
            return

        conn = elec_db.connect()
        try:
            with conn.cursor() as cur:
                cur.execute(
                    """INSERT INTO sgk_elec_symbol(category_id, name, code, svg_source)
                       VALUES (%s, %s, %s, %s)""",
                    (category_id, name, code, svg_source),
                )
        finally:
            conn.close()

        QtWidgets.QMessageBox.information(self, "OK", "Symbol importiert.")
        self.edSymName.clear()
        self.edSymCode.clear()
        self.edSvgPath.clear()


    # -------------------------
    # QET import tab
    # -------------------------
    def _build_qet_import_tab(self):
        L = QtWidgets.QVBoxLayout(self.tabQET)

        info = QtWidgets.QLabel(
            "Importiere eine QElectroTech Collection (Ordner mit *.elmt).\n"
            "Kategorien werden aus der Ordnerstruktur erzeugt.\n"
            "Symbole werden nach SVG konvertiert und normalisiert (viewBox ab 0,0)."
        )
        info.setWordWrap(True)
        L.addWidget(info)

        pathRow = QtWidgets.QHBoxLayout()
        self.edQetPath = QtWidgets.QLineEdit()
        self.edQetPath.setPlaceholderText("Pfad zum QET Collection Ordner (entpackt)...")
        btnPick = QtWidgets.QPushButton("Ordner wählen…")
        btnPick.clicked.connect(self.pick_qet_folder)
        pathRow.addWidget(self.edQetPath, 1)
        pathRow.addWidget(btnPick)
        L.addLayout(pathRow)

        optRow = QtWidgets.QHBoxLayout()
        self.chkNormalize = QtWidgets.QCheckBox("Koordinaten normalisieren (empfohlen)")
        self.chkNormalize.setChecked(True)
        self.spMargin = QtWidgets.QDoubleSpinBox()
        self.spMargin.setRange(0.0, 50.0)
        self.spMargin.setValue(2.0)
        self.spMargin.setSingleStep(0.5)
        self.spMargin.setSuffix(" px")
        optRow.addWidget(self.chkNormalize)
        optRow.addStretch(1)
        optRow.addWidget(QtWidgets.QLabel("Rand:"))
        optRow.addWidget(self.spMargin)
        L.addLayout(optRow)

        actRow = QtWidgets.QHBoxLayout()
        self.btnQetDryRun = QtWidgets.QPushButton("Dry-Run (Vorschau)")
        self.btnQetImport = QtWidgets.QPushButton("Import in DB")
        self.btnQetImport.setEnabled(False)
        self.btnQetDryRun.clicked.connect(self.qet_dry_run)
        self.btnQetImport.clicked.connect(self.qet_import)
        actRow.addWidget(self.btnQetDryRun)
        actRow.addWidget(self.btnQetImport)
        actRow.addStretch(1)
        L.addLayout(actRow)

        # progress
        self.lblQetProgress = QtWidgets.QLabel("")
        self.pbQetProgress = QtWidgets.QProgressBar()
        self.pbQetProgress.setRange(0, 100)
        self.pbQetProgress.setValue(0)
        self.pbQetProgress.setTextVisible(True)
        L.addWidget(self.lblQetProgress)
        L.addWidget(self.pbQetProgress)

        self.teQetLog = QtWidgets.QPlainTextEdit()
        self.teQetLog.setReadOnly(True)
        self.teQetLog.setMinimumHeight(260)
        L.addWidget(self.teQetLog, 1)

        self._qet_scan = None

    def pick_qet_folder(self):
        d = QtWidgets.QFileDialog.getExistingDirectory(self, "QET Collection Ordner wählen")
        if d:
            self.edQetPath.setText(d)

    def qet_dry_run(self):
        path = (self.edQetPath.text() or "").strip()
        if not path:
            QtWidgets.QMessageBox.warning(self, "Fehlt", "Bitte QET Collection Ordner wählen.")
            return

        self.teQetLog.clear()
        try:
            scan = scan_qet_collection(path)
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Fehler", str(e))
            return

        # small preview parsing (sample)
        total = len(scan.symbols)
        cats = len(scan.categories)
        self.teQetLog.appendPlainText(f"QET Root: {scan.root}")
        self.teQetLog.appendPlainText(f"Kategorien: {cats}")
        self.teQetLog.appendPlainText(f"Symbole (*.elmt): {total}\n")

        # show first 5 symbols with pin counts
        normalize = self.chkNormalize.isChecked()
        margin = float(self.spMargin.value())
        shown = 0
        for cat, p in scan.symbols[:10]:
            try:
                sym = parse_elmt_to_symbol(p, normalize=normalize, margin=margin)
                self.teQetLog.appendPlainText(f"- {cat}/{p.name}  ->  name='{sym.name}'  pins={len(sym.pins)}  viewBox={sym.viewbox}")
            except Exception as e:
                self.teQetLog.appendPlainText(f"- {cat}/{p.name}  ERROR: {e}")
            shown += 1
        if total > shown:
            self.teQetLog.appendPlainText(f"\n… {total-shown} weitere Symbole")

        self._qet_scan = scan
        self.btnQetImport.setEnabled(True)

    def _ensure_category_path(self, cur, root_parent_id, rel_path: str) -> int:
        """Create/find categories along rel_path. Return last category id."""
        parent_id = root_parent_id
        if not rel_path:
            return parent_id

        parts = [p for p in rel_path.split("/") if p]
        for part in parts:
            cur.execute(
                "SELECT id FROM sgk_elec_symbol_category WHERE parent_id=%s AND name=%s LIMIT 1",
                (parent_id, part)
            )
            row = cur.fetchone()
            if row:
                parent_id = _row_get_id(row)
                continue

            code = part.lower().replace(" ", "_")
            cur.execute(
                "INSERT INTO sgk_elec_symbol_category(parent_id, name, code, sort_order) VALUES (%s, %s, %s, 0)",
                (parent_id, part, code)
            )
            parent_id = cur.lastrowid

        return parent_id

    def _ensure_symbol_i18n_table(self, cur):
        """Create symbol i18n table on demand (compatible with existing installs)."""
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS sgk_elec_symbol_i18n (
                id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                symbol_id BIGINT UNSIGNED NOT NULL,
                lang VARCHAR(12) NOT NULL,
                name VARCHAR(1024) NOT NULL,
                created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                UNIQUE KEY uq_symbol_lang (symbol_id, lang),
                KEY idx_lang_name (lang, name(191)),
                CONSTRAINT fk_symbol_i18n_symbol
                    FOREIGN KEY (symbol_id) REFERENCES sgk_elec_symbol(id)
                    ON DELETE CASCADE
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )

    def _store_symbol_i18n(self, cur, symbol_id: int, names_by_lang: dict, fallback_name: str):
        rows = {}
        for k, v in dict(names_by_lang or {}).items():
            lang = str(k or "").strip().lower()
            name = str(v or "").strip()
            if not lang or not name:
                continue
            rows[lang] = name
        if fallback_name and "en" not in rows:
            rows["en"] = str(fallback_name).strip()
        if fallback_name and "de" not in rows:
            rows["de"] = str(fallback_name).strip()

        cur.execute("DELETE FROM sgk_elec_symbol_i18n WHERE symbol_id=%s", (int(symbol_id),))
        if not rows:
            return
        for lang, name in rows.items():
            cur.execute(
                "INSERT INTO sgk_elec_symbol_i18n(symbol_id, lang, name) VALUES (%s,%s,%s)",
                (int(symbol_id), str(lang), str(name)),
            )

    def qet_import(self):
        if self._qet_scan is None:
            QtWidgets.QMessageBox.warning(self, "Fehlt", "Bitte zuerst Dry-Run machen.")
            return

        total = len(self._qet_scan.symbols)
        if QtWidgets.QMessageBox.question(self, "Import", f"{total} Symbole importieren?") != QtWidgets.QMessageBox.Yes:
            return

        normalize = self.chkNormalize.isChecked()
        margin = float(self.spMargin.value())

        # init progress
        self.pbQetProgress.setRange(0, total)
        self.pbQetProgress.setValue(0)
        self.lblQetProgress.setText(f"Processing 0 / {total}")
        QtWidgets.QApplication.processEvents()

        conn = elec_db.connect()
        try:
            with conn.cursor() as cur:
                # top-level category named after collection folder
                root_name = self._qet_scan.root.name
                root_code = root_name.lower().replace(" ", "_")
                cur.execute("SELECT id FROM sgk_elec_symbol_category WHERE parent_id IS NULL AND name=%s LIMIT 1", (root_name,))
                row = cur.fetchone()
                if row:
                    root_cat_id = _row_get_id(row)
                else:
                    cur.execute(
                        "INSERT INTO sgk_elec_symbol_category(parent_id, name, code, sort_order) VALUES (NULL, %s, %s, 0)",
                        (root_name, root_code)
                    )
                    root_cat_id = cur.lastrowid
                self._ensure_symbol_i18n_table(cur)

                processed = 0
                ok = 0
                failed = 0
                failed_paths = []
                for rel_cat, p in self._qet_scan.symbols:
                    processed += 1
                    try:
                        cat_id = root_cat_id if not rel_cat else self._ensure_category_path(cur, root_cat_id, rel_cat)
                        sym = parse_elmt_to_symbol(p, normalize=normalize, margin=margin)
                    except Exception as e:
                        failed += 1
                        failed_paths.append(str(p))
                        self.teQetLog.appendPlainText(f"[ERROR] {processed}/{total} parse failed: {p} -> {e}")
                        if processed % 25 == 0 or processed == total:
                            self.pbQetProgress.setValue(processed)
                            self.lblQetProgress.setText(f"Processing {processed} / {total}")
                            QtWidgets.QApplication.processEvents()
                        continue

                    # stable code (fits VARCHAR(80))
                    code = _make_symbol_code(rel_cat, getattr(sym, 'code', ''), p.name)

                    # insert/update symbol by code
                    cur.execute("SELECT id FROM sgk_elec_symbol WHERE code=%s LIMIT 1", (code,))
                    row = cur.fetchone()
                    if row:
                        symbol_id = _row_get_id(row)
                        cur.execute("UPDATE sgk_elec_symbol SET category_id=%s, name=%s, svg_source=%s WHERE id=%s", (cat_id, sym.name, sym.svg, symbol_id))
                    else:
                        cur.execute("INSERT INTO sgk_elec_symbol(category_id, name, code, svg_source) VALUES (%s,%s,%s,%s)", (cat_id, sym.name, code, sym.svg))
                        symbol_id = cur.lastrowid
                    try:
                        self._store_symbol_i18n(
                            cur,
                            int(symbol_id),
                            getattr(sym, "names_by_lang", {}) or {},
                            str(getattr(sym, "name", "") or ""),
                        )
                    except Exception as e:
                        self.teQetLog.appendPlainText(f"[WARN] Symbol i18n skipped: {e}")
                    # pins (optional table)
                    try:
                        cur.execute("DELETE FROM sgk_elec_symbol_pin WHERE symbol_id=%s", (symbol_id,))
                        for idx, pin in enumerate(sym.pins):
                            ang = _orientation_to_angle(getattr(pin, 'orientation', ''))
                            cur.execute(
                                "INSERT INTO sgk_elec_symbol_pin(symbol_id, name, pin_type, x, y, angle_deg, is_bus, sort_order) "
                                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                                (symbol_id, getattr(pin,'name',''), getattr(pin,'pin_type','Generic'), float(pin.x), float(pin.y), float(ang), 0, idx)
                            )
                    except Exception as e:
                        self.teQetLog.appendPlainText(f"[WARN] Pin import skipped: {e}")
                    ok += 1

                    # progress + batching
                    if processed % 250 == 0:
                        conn.commit()
                        self.teQetLog.appendPlainText(f"… {processed}/{total} processed (ok={ok}, failed={failed})")
                    if processed % 25 == 0 or processed == total:
                        self.pbQetProgress.setValue(processed)
                        self.lblQetProgress.setText(f"Processing {processed} / {total}")
                        QtWidgets.QApplication.processEvents()

                conn.commit()
                self.teQetLog.appendPlainText(f"\nDONE: ok={ok}, failed={failed}, total={total}")
                if failed_paths:
                    try:
                        import FreeCAD as App
                        out = Path(App.getUserAppDataDir()) / "SGK_ELEKTRO_qet_import_errors.txt"
                    except Exception:
                        out = Path.home() / "SGK_ELEKTRO_qet_import_errors.txt"
                    try:
                        out.write_text("\n".join(failed_paths), encoding="utf-8")
                        self.teQetLog.appendPlainText(f"[INFO] Error list written: {out}")
                    except Exception as e:
                        self.teQetLog.appendPlainText(f"[WARN] Could not write error list: {e}")
        finally:
            conn.close()

        QtWidgets.QMessageBox.information(self, "OK", "QET Import abgeschlossen.")
        self.teQetLog.appendPlainText("\nOK: QET Import abgeschlossen.")

    # -------------------------
    # Titleblock import tab
    # -------------------------
    def _default_titleblock_folder(self) -> str:
        here = Path(__file__).resolve()
        return str(here.parents[3] / "titleblocks")

    def _build_titleblock_import_tab(self):
        self._tb_scan = []

        L = QtWidgets.QVBoxLayout(self.tabTitleblocks)

        info = QtWidgets.QLabel(
            "Importiert *.titleblock Vorlagen in die Tabellen "
            "`sgk_elec_titleblock_template`, `sgk_elec_titleblock_field`, "
            "`sgk_elec_titleblock_import_log`."
        )
        info.setWordWrap(True)
        L.addWidget(info)

        row_path = QtWidgets.QHBoxLayout()
        self.edTbFolder = QtWidgets.QLineEdit(self._default_titleblock_folder())
        self.btnTbPick = QtWidgets.QPushButton("Ordner waehlen...")
        self.btnTbPick.clicked.connect(self._pick_titleblock_folder)
        self.btnTbScan = QtWidgets.QPushButton("Scannen")
        self.btnTbScan.clicked.connect(self._scan_titleblocks)
        row_path.addWidget(self.edTbFolder, 1)
        row_path.addWidget(self.btnTbPick, 0)
        row_path.addWidget(self.btnTbScan, 0)
        L.addLayout(row_path)

        self.lbTbDbInfo = QtWidgets.QLabel("DB: noch nicht geprueft")
        L.addWidget(self.lbTbDbInfo)

        self.tblTitleblocks = QtWidgets.QTableWidget(0, 5)
        self.tblTitleblocks.setHorizontalHeaderLabels(["Datei", "Hash", "Name", "Felder", "Status"])
        self.tblTitleblocks.horizontalHeader().setSectionResizeMode(0, QtWidgets.QHeaderView.Stretch)
        self.tblTitleblocks.horizontalHeader().setSectionResizeMode(1, QtWidgets.QHeaderView.ResizeToContents)
        self.tblTitleblocks.horizontalHeader().setSectionResizeMode(2, QtWidgets.QHeaderView.ResizeToContents)
        self.tblTitleblocks.horizontalHeader().setSectionResizeMode(3, QtWidgets.QHeaderView.ResizeToContents)
        self.tblTitleblocks.horizontalHeader().setSectionResizeMode(4, QtWidgets.QHeaderView.Stretch)
        L.addWidget(self.tblTitleblocks, 1)

        btn_row = QtWidgets.QHBoxLayout()
        self.btnTbImport = QtWidgets.QPushButton("In DB importieren")
        self.btnTbImport.clicked.connect(self._import_titleblocks_to_db)
        self.btnTbImport.setEnabled(False)
        btn_row.addWidget(self.btnTbImport)
        btn_row.addStretch(1)
        L.addLayout(btn_row)

        self.teTbLog = QtWidgets.QPlainTextEdit()
        self.teTbLog.setReadOnly(True)
        self.teTbLog.setMinimumHeight(140)
        L.addWidget(self.teTbLog)

    def _pick_titleblock_folder(self):
        d = QtWidgets.QFileDialog.getExistingDirectory(self, "Titleblock Ordner waehlen")
        if d:
            self.edTbFolder.setText(d)
            self._scan_titleblocks()

    def _scan_titleblocks(self):
        self.teTbLog.clear()
        folder = (self.edTbFolder.text() or "").strip()
        scan = tb_importer.scan_titleblock_folder(folder)
        self._tb_scan = scan.get("items", [])
        for err in scan.get("errors", []):
            self.teTbLog.appendPlainText("[ERROR] %s" % err)

        self._fill_titleblock_table()
        self.teTbLog.appendPlainText("Gefunden: %d Dateien" % len(self._tb_scan))
        self.btnTbImport.setEnabled(bool(self._tb_scan))
        self._refresh_titleblock_db_info()

    def _fill_titleblock_table(self):
        self.tblTitleblocks.setRowCount(len(self._tb_scan))
        for row, item in enumerate(self._tb_scan):
            self.tblTitleblocks.setItem(row, 0, QtWidgets.QTableWidgetItem(item.get("file", "")))
            self.tblTitleblocks.setItem(row, 1, QtWidgets.QTableWidgetItem(item.get("xml_hash", "")[:12]))
            self.tblTitleblocks.setItem(row, 2, QtWidgets.QTableWidgetItem(item.get("name", "")))
            self.tblTitleblocks.setItem(row, 3, QtWidgets.QTableWidgetItem(str(item.get("field_count", 0))))
            self.tblTitleblocks.setItem(row, 4, QtWidgets.QTableWidgetItem("bereit"))

    def _refresh_titleblock_db_info(self):
        try:
            conn = elec_db.connect()
            try:
                info = tb_importer.inspect_titleblock_tables(conn)
            finally:
                conn.close()
        except Exception as e:
            self.lbTbDbInfo.setText("DB check fehlgeschlagen: %s" % e)
            return

        tables = info.get("tables_found", [])
        missing = info.get("missing", [])
        counts = info.get("counts", {})
        if not tables:
            self.lbTbDbInfo.setText("Keine titleblock Tabellen gefunden.")
            return

        count_text = ", ".join("%s=%s" % (name, counts.get(name, "?")) for name in tables)
        if missing:
            self.lbTbDbInfo.setText("Fehlende Tabellen: %s | vorhanden: %s" % (", ".join(missing), count_text))
        else:
            self.lbTbDbInfo.setText("DB OK: %s" % count_text)

    def _import_titleblocks_to_db(self):
        if not self._tb_scan:
            QtWidgets.QMessageBox.warning(self, "Fehlt", "Bitte zuerst Titleblocks scannen.")
            return

        try:
            conn = elec_db.connect()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "DB Fehler", str(e))
            return

        self.teTbLog.clear()
        try:
            summary = tb_importer.import_titleblock_folder(
                conn,
                folder_path=(self.edTbFolder.text() or "").strip(),
                imported_from="LibraryManagerDialog",
            )
        finally:
            conn.close()

        by_file = {str(item.get("file", "")): item for item in summary.get("results", [])}
        for row, scanned in enumerate(self._tb_scan):
            result = by_file.get(scanned.get("file", ""))
            status = "n/a"
            if result:
                if result.get("status") == "ok":
                    status = "importiert"
                else:
                    status = "fehler"
            it = self.tblTitleblocks.item(row, 4)
            if it is None:
                it = QtWidgets.QTableWidgetItem("")
                self.tblTitleblocks.setItem(row, 4, it)
            it.setText(status)

        for result in summary.get("results", []):
            if result.get("status") == "ok":
                self.teTbLog.appendPlainText(
                    "[OK] %s (template_id=%s, fields=%s, mode=%s)"
                    % (
                        result.get("file", "?"),
                        result.get("template_id", "?"),
                        result.get("field_count", "?"),
                        result.get("mode", "?"),
                    )
                )
            else:
                self.teTbLog.appendPlainText("[ERROR] %s -> %s" % (result.get("file", "?"), result.get("error", "")))

        self._refresh_titleblock_db_info()
        QtWidgets.QMessageBox.information(
            self,
            "Import",
            "Titleblock Import fertig. OK=%d, Fehler=%d"
            % (int(summary.get("ok", 0)), int(summary.get("failed", 0))),
        )
