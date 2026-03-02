# -*- coding: utf-8 -*-
"""
SGK Library (MySQL) - FreeCAD Macro (robust, Windows/Linux)

Features:
- Dock/Panel wird IMMER angezeigt (keine Crashes beim Start)
- Portable PyMySQL: Ordner "pymysql/" liegt neben dem Makro (kein pip/venv)
- DB-Verbindung wird erst auf Knopfdruck / beim Laden versucht (lazy)
- Kategoriebaum (category) + Assetliste + 2D-Thumbs + 3D-Preview
- Upload (mit Kategorieauswahl aus Baum)
- Thumbnail generieren (aus 3D Preview rendern, PNG in DB)

DB Tabellen:
- asset (inkl. category_id)
- asset_file
- asset_thumb
- category

Hinweis:
- Wenn der Server Auth-Plugin "auth_gssapi_client" fordert, ist das serverseitig
  und nicht per Makro lösbar. Das Panel zeigt dann eine klare Meldung.
"""

import os
import re
import sys
import hashlib
import mimetypes
import tempfile
import json
import traceback
import time

import FreeCAD as App
import FreeCADGui as Gui

# -----------------------------
# Qt Import (PySide2/PySide6 fallback)
# -----------------------------
try:
    from PySide2 import QtCore, QtGui, QtWidgets
except Exception:
    try:
        from PySide6 import QtCore, QtGui, QtWidgets
    except Exception:
        from PySide import QtCore, QtGui, QtWidgets



# -----------------------------
# Event filter: block left-navigation handler on RIGHT mouse clicks
# (Qt in FreeCAD can emit itemPressed before context menu; this prevents accidental navigation)
# -----------------------------
class _RightClickBlocker(QtCore.QObject):
    def __init__(self, owner, flag_attr="_nav_block_click", clear_ms=300):
        super(_RightClickBlocker, self).__init__(owner)
        self.owner = owner
        self.flag_attr = flag_attr
        self.clear_ms = int(clear_ms)

    def _clear_flag(self):
        try:
            setattr(self.owner, self.flag_attr, False)
        except Exception:
            pass

    def eventFilter(self, obj, event):
        try:
            if event.type() == QtCore.QEvent.MouseButtonPress:
                try:
                    btn = event.button()
                except Exception:
                    btn = None
                if btn == QtCore.Qt.RightButton:
                    try:
                        setattr(self.owner, self.flag_attr, True)
                    except Exception:
                        pass
                    try:
                        QtCore.QTimer.singleShot(self.clear_ms, self._clear_flag)
                    except Exception:
                        self._clear_flag()
        except Exception:
            pass
        return False


# -----------------------------
# Tooltip Style (gelb, ungekürzt)
# -----------------------------
try:
    QtWidgets.QToolTip.setStyleSheet("""
    QToolTip {
        background-color: #fff7b2;
        color: #000000;
        border: 1px solid #b5a100;
        padding: 6px;
        font-size: 10pt;
    }
    """)
except Exception:
    pass

# -----------------------------
# Portable PyMySQL laden (Ordner "pymysql/" neben Makro)
# -----------------------------
def _get_macro_dir():
    try:
        return os.path.dirname(__file__)
    except Exception:
        # Fallback: FreeCAD user macro dir
        # App.getUserAppDataDir() ends with .../FreeCAD/ on Windows; Macro folder is usually Macro/
        base = App.getUserAppDataDir()
        # try typical Macro directory
        cand = os.path.join(base, "Macro")
        return cand if os.path.isdir(cand) else base


MACRO_DIR = _get_macro_dir()
if MACRO_DIR and MACRO_DIR not in sys.path:
    sys.path.insert(0, MACRO_DIR)

try:
    import pymysql
except Exception as e:
    pymysql = None
    _PYMYSQL_IMPORT_ERROR = e
else:
    _PYMYSQL_IMPORT_ERROR = None


# -----------------------------
# Defaults (können via ENV überschrieben werden)
# -----------------------------
# NOTE: Addon port: DB settings come ONLY from sgk_library.db_settings
# -----------------------------
from sgk_library import db_settings as _sgk_db_settings
DEFAULT_DB_HOST = _sgk_db_settings.HOST
DEFAULT_DB_USER = _sgk_db_settings.USER
DEFAULT_DB_PASS = _sgk_db_settings.PASSWORD
DEFAULT_DB_NAME = _sgk_db_settings.DATABASE
DEFAULT_DB_PORT = int(getattr(_sgk_db_settings, 'PORT', 3306))
DEFAULT_DB_CHARSET = getattr(_sgk_db_settings, 'CHARSET', 'utf8mb4')

# -----------------------------
# DEFAULT_DB_HOST = os.environ.get("SGK_DB_HOST", "127.0.0.1")  # moved to db_settings.py
# DEFAULT_DB_USER = os.environ.get("SGK_DB_USER", "freecad_app")  # moved to db_settings.py
# DEFAULT_DB_PASS = os.environ.get("SGK_DB_PASS", "")  # leer lassen -> User tippt im Panel  # moved to db_settings.py
# DEFAULT_DB_NAME = os.environ.get("SGK_DB_NAME", "SGK_Libery")  # moved to db_settings.py

# Cache (Windows/Linux)
CACHE_DIR = os.path.join(tempfile.gettempdir(), "sgk_freecad_library_cache")
THUMB_CACHE_DIR = os.path.join(CACHE_DIR, "_thumbs")
os.makedirs(CACHE_DIR, exist_ok=True)
os.makedirs(THUMB_CACHE_DIR, exist_ok=True)

# -----------------------------
# Local JSON Cache (optional)
# -----------------------------
PREF_PATH = "User parameter:BaseApp/Preferences/SGKLibrary"
_prefs = App.ParamGet(PREF_PATH)

def cache_enabled() -> bool:
    try:
        return bool(_prefs.GetBool("CacheEnabled", True))
    except Exception:
        return True

def set_cache_enabled(v: bool):
    try:
        _prefs.SetBool("CacheEnabled", bool(v))
    except Exception:
        pass

CACHE_META_PATH = os.path.join(CACHE_DIR, "_cache_meta.json")
CACHE_CATEGORIES_PATH = os.path.join(CACHE_DIR, "categories_cache.json")
CACHE_ASSETS_PATH = os.path.join(CACHE_DIR, "assets_cache.json")

def _load_json(path, default):
    try:
        if not os.path.exists(path):
            return default
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default

def _save_json(path, data):
    try:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return True
    except Exception:
        return False

def server_fingerprint():
    q = """
    SELECT
      (SELECT COUNT(*) FROM category) AS cc,
      (SELECT COUNT(*) FROM asset) AS ac,
      (SELECT COALESCE(MAX(id),0) FROM category) AS cmax,
      (SELECT COALESCE(MAX(id),0) FROM asset) AS amax
    """
    with DB.connect().cursor() as cur:
        cur.execute(q)
        r = cur.fetchone()
    return f"cc={r[0]}|ac={r[1]}|cmax={r[2]}|amax={r[3]}"

def fetch_categories_from_db():
    q = "SELECT id, parent_id, name, sort FROM category ORDER BY parent_id IS NOT NULL, sort, name"
    with DB.connect().cursor() as cur:
        cur.execute(q)
        rows = cur.fetchall()
    out = []
    for r in rows:
        out.append({
            "id": int(r[0]),
            "parent_id": (int(r[1]) if r[1] is not None else None),
            "name": r[2],
            "sort": int(r[3] or 0),
        })
    return out

def fetch_assets_metadata_from_db(limit: int = 20000):
    q = """
    SELECT id, name, category_id, category, tags, description,
           article_no, manufacturer, unit, purchase_net, sell_net, factor_sell, time_minutes
    FROM asset
    ORDER BY id DESC
    LIMIT %s
    """
    with DB.connect().cursor() as cur:
        cur.execute(q, (limit,))
        rows = cur.fetchall()
    out = []
    for r in rows:
        out.append({
            "id": int(r[0]),
            "name": r[1],
            "category_id": (int(r[2]) if r[2] is not None else None),
            "category": r[3],
            "tags": r[4],
            "description": r[5],
            "article_no": r[6],
            "manufacturer": r[7],
            "unit": r[8],
            "purchase_net": (float(r[9]) if r[9] is not None else None),
            "sell_net": (float(r[10]) if r[10] is not None else None),
            "factor_sell": (float(r[11]) if r[11] is not None else None),
            "time_minutes": (int(r[12]) if r[12] is not None else None),
        })
    return out

def cache_sync(force=False):
    if not cache_enabled() and not force:
        return False
    fp = None
    try:
        fp = server_fingerprint()
    except Exception:
        fp = None

    meta = _load_json(CACHE_META_PATH, {})
    if (not force) and fp and meta.get("server_fp") == fp and os.path.exists(CACHE_CATEGORIES_PATH) and os.path.exists(CACHE_ASSETS_PATH):
        return False

    cats = fetch_categories_from_db()
    assets = fetch_assets_metadata_from_db()

    _save_json(CACHE_CATEGORIES_PATH, cats)
    _save_json(CACHE_ASSETS_PATH, assets)

    meta["server_fp"] = fp
    meta["last_sync"] = QtCore.QDateTime.currentDateTime().toString(QtCore.Qt.ISODate)
    _save_json(CACHE_META_PATH, meta)
    return True

def cache_get_categories():
    return _load_json(CACHE_CATEGORIES_PATH, [])

def cache_get_assets():
    return _load_json(CACHE_ASSETS_PATH, [])

# Preview Limit (MB) - große FCStd nicht als 3D Preview laden
PREVIEW_MAX_MB = 25


def _safe_name(s: str) -> str:
    s = (s or "").strip()
    s = re.sub(r"[^\w\-\.\s]+", "_", s, flags=re.UNICODE)
    return s[:140] if len(s) > 140 else s


def _sha256(data: bytes) -> str:
    h = hashlib.sha256()
    h.update(data)
    return h.hexdigest()


# -----------------------------
# DB Client (stateful, with clear errors)
# -----------------------------
class DbClient:
    def __init__(self):
        self.host = DEFAULT_DB_HOST
        self.user = DEFAULT_DB_USER
        self.password = DEFAULT_DB_PASS
        self.dbname = DEFAULT_DB_NAME



# ---- Catalog grid handlers (Kategorie/Asset Kacheln in Spalte 1) ----
def on_catalog_item_click(self, item):
    """Single click: select category/asset and update middle/right panes."""
    try:
        data = item.data(QtCore.Qt.UserRole)
    except Exception:
        data = None

    # Fallback: nothing to do
    if not data:
        return

    # data expected: tuple(kind, id)
    try:
        kind, _id = data
    except Exception:
        # allow dict style
        kind = data.get("kind") if isinstance(data, dict) else None
        _id = data.get("id") if isinstance(data, dict) else None

    if kind == "cat":
        # set current category level to this category
        try:
            self._nav_set_current_category(int(_id), push=True)
        except Exception:
            # fallback: old API
            try:
                self.selected_category_id = int(_id)
            except Exception:
                pass
        # refresh middle list
        try:
            self._reload_middle_list()
        except Exception:
            try:
                self.on_search()
            except Exception:
                pass

    elif kind == "asset":
        try:
            self._select_asset_by_id(int(_id))
        except Exception:
            # fallback: load details by existing handler
            try:
                self.current_asset_id = int(_id)
                self.on_refresh_files()
            except Exception:
                pass

def on_catalog_item_doubleclick(self, item):
    """Double click: if asset -> import/open depending on active doc; if cat -> enter."""
    try:
        data = item.data(QtCore.Qt.UserRole)
    except Exception:
        data = None
    if not data:
        return

    try:
        kind, _id = data
    except Exception:
        kind = data.get("kind") if isinstance(data, dict) else None
        _id = data.get("id") if isinstance(data, dict) else None

    if kind == "cat":
        # enter category
        self.on_catalog_item_click(item)
        return

    if kind == "asset":
        try:
            self._select_asset_by_id(int(_id))
        except Exception:
            pass
        # default: import into active if project/doc exists, else open FCStd
        try:
            if App.ActiveDocument:
                self.on_import_selected()
            else:
                self.on_open_fcstd()
        except Exception:
            try:
                self.on_open_fcstd()
            except Exception:
                pass


# ---- Fallback helpers (only used if newer handlers are missing) ----
def _reload_middle_list(self):
    """Reload middle list (Spalte 2) based on selected_category_id and current filter."""
    # Reuse existing search method if available
    if hasattr(self, "on_search"):
        self.on_search()

def _select_asset_by_id(self, asset_id: int):
    """Select an asset in middle list/table by id and load details."""
    self.current_asset_id = int(asset_id)
    # refresh files + preview + forms if implemented
    if hasattr(self, "on_refresh_files"):
        self.on_refresh_files()
    if hasattr(self, "_load_asset_into_form"):
        try:
            self._load_asset_into_form(int(asset_id))
        except Exception:
            pass
    # if there is a preview autoload, try it
    try:
        self._try_load_preview_for_asset(int(asset_id))
    except Exception:
        pass

def _nav_set_current_category(self, category_id: int, push: bool = True):
    """Set selected_category_id and refresh."""
    self.selected_category_id = int(category_id)


# ---- Project form compatibility (older code expects pName/pCustomer/...) ----
def _ensure_project_aliases(self):
    """Create aliases used by project dialogs (pName, pCustomer, ...)."""
    mapping = {
        "pName": ["edProjectName", "edProjName", "projectNameEdit", "projNameEdit", "edPName"],
        "pProjectNo": ["edProjectNo", "edProjNo", "projectNoEdit", "projNoEdit"],
        "pCustomer": ["edCustomer", "customerEdit", "edProjCustomer"],
        "pAddress": ["edAddress", "addressEdit", "edProjAddress"],
        "pContact": ["edContact", "contactEdit", "edProjContact"],
        "pEmail": ["edEmail", "emailEdit", "edProjEmail"],
        "pPhone": ["edPhone", "phoneEdit", "edProjPhone"],
        "pDescription": ["edDescription", "descriptionEdit", "edProjDescription", "edDesc", "pDesc"],
        "pNotes": ["edNotes", "notesEdit", "edProjNotes"],
        "pStatus": ["cbStatus", "statusCombo", "edStatus", "projStatusCombo"],
    }
    for legacy, names in mapping.items():
        if hasattr(self, legacy):
            continue
        for n in names:
            if hasattr(self, n):
                setattr(self, legacy, getattr(self, n))
                break

    # last resort: placeholders so menu actions don't crash
    try:
        from PySide2 import QtWidgets as _QtWidgets
    except Exception:
        try:
            from PySide6 import QtWidgets as _QtWidgets
        except Exception:
            from PySide import QtGui as _QtWidgets

    if not hasattr(self, "pName"):
        self.pName = _QtWidgets.QLineEdit()
    if not hasattr(self, "pProjectNo"):
        self.pProjectNo = _QtWidgets.QLineEdit()
    if not hasattr(self, "pCustomer"):
        self.pCustomer = _QtWidgets.QLineEdit()
    if not hasattr(self, "pAddress"):
        self.pAddress = _QtWidgets.QLineEdit()
    if not hasattr(self, "pContact"):
        self.pContact = _QtWidgets.QLineEdit()
    if not hasattr(self, "pEmail"):
        self.pEmail = _QtWidgets.QLineEdit()
    if not hasattr(self, "pPhone"):
        self.pPhone = _QtWidgets.QLineEdit()
    if not hasattr(self, "pDescription"):
        self.pDescription = _QtWidgets.QPlainTextEdit()
    if not hasattr(self, "pNotes"):
        self.pNotes = _QtWidgets.QPlainTextEdit()
    if not hasattr(self, "pStatus"):
        self.pStatus = _QtWidgets.QComboBox()




# ---- Asset list reload (Column 2) ----
def _reload_assets_for_selected_category(self):
    """Reload assets in Column 2 based on selected_category_id and current filter."""
    try:
        term = self.searchEdit.text().strip() if hasattr(self, "searchEdit") else ""
    except Exception:
        term = ""
    term = term or "%"

    try:
        cid = getattr(self, "selected_category_id", None)
    except Exception:
        cid = None

    rows = []
    if "fetch_assets_by_category" in globals():
        try:
            rows = fetch_assets_by_category(
                category_id=cid,
                include_children=(self.actChildren.isChecked() if hasattr(self, 'actChildren') and self.actChildren is not None else True),
                name_like=term,
                limit=500
            )
        except Exception:
            rows = []

    # Preferred: assetTable (QTableWidget with thumbs)
    if hasattr(self, "assetTable") and self.assetTable is not None:
        try:
            tbl = self.assetTable
            tbl.setRowCount(0)
            for r in rows:
                asset_id, name, cat_text, tags = int(r[0]), r[1], r[2], r[3]
                row = tbl.rowCount()
                tbl.insertRow(row)
                ti = QtWidgets.QTableWidgetItem()
                try:
                    icon = qicon_from_thumb(asset_id)
                    if icon:
                        ti.setIcon(icon)
                except Exception:
                    pass
                tbl.setItem(row, 0, ti)
                tbl.setItem(row, 1, QtWidgets.QTableWidgetItem(str(asset_id)))
                tbl.setItem(row, 2, QtWidgets.QTableWidgetItem(str(name)))
                tbl.setItem(row, 3, QtWidgets.QTableWidgetItem("" if cat_text is None else str(cat_text)))
                tbl.setItem(row, 4, QtWidgets.QTableWidgetItem("" if tags is None else str(tags)))
            return
        except Exception:
            pass

    # Fallback: call existing on_search which may populate the asset view
    if hasattr(self, "on_search"):
        try:
            self.on_search()
        except Exception:
            pass

    def connect(self):
        if pymysql is None:
            raise RuntimeError(
                "PyMySQL fehlt.\n"
                f"Makro-Ordner: {MACRO_DIR}\n"
                "Bitte den Ordner 'pymysql' (komplett) neben das Makro kopieren.\n"
                f"Import-Fehler: {_PYMYSQL_IMPORT_ERROR}"
            )

        # autocommit True, einfache Nutzung
        return pymysql.connect(
            host=self.host,
            user=self.user,
            password=self.password,
            database=self.dbname,
            charset="utf8mb4",
            autocommit=True,
        )



# --- Fix: ensure DbClient.connect exists (some merges can break indentation) ---
if not hasattr(DbClient, "connect"):
    def _dbclient_connect(self):
        if pymysql is None:
            raise RuntimeError(
                "PyMySQL fehlt.\n"
                f"Makro-Ordner: {MACRO_DIR}\n"
                "Bitte den Ordner 'pymysql' (komplett) neben das Makro kopieren.\n"
                f"Import-Fehler: {_PYMYSQL_IMPORT_ERROR}"
            )
        return pymysql.connect(
            host=self.host,
            user=self.user,
            password=self.password,
            database=self.dbname,
            charset="utf8mb4",
            autocommit=True,
        )
    DbClient.connect = _dbclient_connect

DB = DbClient()


# -----------------------------
# DB Helpers (alle gehen über client.connect() und werfen saubere Exceptions)
# -----------------------------
def fetch_categories():
    if cache_enabled():
        try:
            cats = cache_get_categories()
            if cats:
                return cats
        except Exception:
            pass
    return fetch_categories_from_db()


def get_root_category_id():
    q = "SELECT id FROM category WHERE parent_id IS NULL AND name='Root' LIMIT 1"
    with DB.connect().cursor() as cur:
        cur.execute(q)
        row = cur.fetchone()
    return int(row[0]) if row else None


def create_category(parent_id, name: str):
    name = (name or "").strip()
    if not name:
        raise ValueError("Kategorie-Name leer.")

    q1 = "SELECT id FROM category WHERE ((parent_id IS NULL AND %s IS NULL) OR parent_id=%s) AND name=%s LIMIT 1"
    with DB.connect().cursor() as cur:
        cur.execute(q1, (parent_id, parent_id, name))
        row = cur.fetchone()
        if row:
            return int(row[0])

    q2 = "INSERT INTO category (parent_id, name, sort) VALUES (%s, %s, 0)"
    with DB.connect().cursor() as cur:
        cur.execute(q2, (parent_id, name))
        return int(cur.lastrowid)




def update_category_name(category_id: int, new_name: str):
    new_name = (new_name or "").strip()
    if not new_name:
        raise ValueError("Kategorie-Name leer.")
    q = "UPDATE category SET name=%s WHERE id=%s"
    with DB.connect().cursor() as cur:
        cur.execute(q, (new_name, category_id))


def update_category_sort(category_id: int, sort_value: int):
    q = "UPDATE category SET sort=%s WHERE id=%s"
    with DB.connect().cursor() as cur:
        cur.execute(q, (int(sort_value), int(category_id)))


def count_assets_in_category_ids(category_ids) -> int:
    ids = [int(x) for x in (category_ids or [])]
    if not ids:
        return 0
    ph = ",".join(["%s"] * len(ids))
    q = f"SELECT COUNT(*) FROM asset WHERE category_id IN ({ph})"
    with DB.connect().cursor() as cur:
        cur.execute(q, tuple(ids))
        r = cur.fetchone()
    return int(r[0] or 0)


def delete_category_ids(category_ids):
    ids = [int(x) for x in (category_ids or [])]
    if not ids:
        return
    ph = ",".join(["%s"] * len(ids))
    with DB.connect().cursor() as cur:
        # optional table category_image (ignore if not present)
        try:
            cur.execute(f"DELETE FROM category_image WHERE category_id IN ({ph})", tuple(ids))
        except Exception:
            pass
        cur.execute(f"DELETE FROM category WHERE id IN ({ph})", tuple(ids))



def set_category_parent(category_id: int, new_parent_id: int | None):
    q = "UPDATE category SET parent_id=%s WHERE id=%s"
    with DB.connect().cursor() as cur:
        cur.execute(q, (new_parent_id, category_id))


def category_child_count(category_id: int) -> int:
    q = "SELECT COUNT(*) FROM category WHERE parent_id=%s"
    with DB.connect().cursor() as cur:
        cur.execute(q, (category_id,))
        r = cur.fetchone()
    return int(r[0] or 0)


def category_asset_count(category_id: int) -> int:
    q = "SELECT COUNT(*) FROM asset WHERE category_id=%s"
    with DB.connect().cursor() as cur:
        cur.execute(q, (category_id,))
        r = cur.fetchone()
    return int(r[0] or 0)


def delete_category_if_empty(category_id: int):
    ch = category_child_count(category_id)
    ac = category_asset_count(category_id)
    if ch != 0 or ac != 0:
        raise RuntimeError(f"Kategorie ist nicht leer (Unterkategorien: {ch}, Assets: {ac}).")
    q = "DELETE FROM category WHERE id=%s"
    with DB.connect().cursor() as cur:
        cur.execute(q, (category_id,))

def update_category_image(category_id: int, png_bytes: bytes | None):
    # store image in category.image_blob
    q = "UPDATE category SET image_blob=%s WHERE id=%s"
    with DB.connect().cursor() as cur:
        cur.execute(q, (png_bytes, int(category_id)))



def fetch_assets_by_category(category_id, include_children: bool, name_like: str, limit: int = 300):
    like = term if "%" in term else f"%{term}%"

    colmap = {
        "Name": "name",
        "Tags": "tags",
        "Artikel-Nr": "article_no",
        "Hersteller": "manufacturer",
    }
    col = colmap.get(field, "name")

    if cache_enabled():
        try:
            assets = cache_get_assets()
            cats = cache_get_categories()
            if assets and cats:
                children = {}
                for c in cats:
                    children.setdefault(c.get("parent_id"), []).append(int(c["id"]))

                ids = None
                if category_id is not None:
                    if include_children:
                        want=set()
                        stack=[int(category_id)]
                        while stack:
                            cid=stack.pop()
                            if cid in want:
                                continue
                            want.add(cid)
                            for ch in children.get(cid, []):
                                stack.append(ch)
                        ids = want
                    else:
                        ids = {int(category_id)}

                term = (name_like or "").replace("%","").lower()

                rows=[]
                for a in assets:
                    cid = a.get("category_id")
                    if ids is not None:
                        if cid is None or int(cid) not in ids:
                            continue
                    if term and term not in (a.get("name") or "").lower():
                        continue
                    rows.append((int(a["id"]), a.get("name"), a.get("category"), a.get("tags")))
                rows.sort(key=lambda r: r[0], reverse=True)
                return rows[:int(limit)]
        except Exception:
            pass

    # DB fallback
    with DB.connect().cursor() as cur:
        if category_id is None:
            q = """
            SELECT id, name, category, tags
            FROM asset
            WHERE name LIKE %s
            ORDER BY id DESC
            LIMIT %s
            """
            cur.execute(q, (like, limit))
            return cur.fetchall()

        if not include_children:
            q = """
            SELECT id, name, category, tags
            FROM asset
            WHERE category_id=%s AND name LIKE %s
            ORDER BY id DESC
            LIMIT %s
            """
            cur.execute(q, (category_id, like, limit))
            return cur.fetchall()

    cats = fetch_categories_from_db()
    children = {}
    for c in cats:
        children.setdefault(c["parent_id"], []).append(c["id"])

    want = set()
    stack = [category_id]
    while stack:
        cid = stack.pop()
        if cid in want:
            continue
        want.add(cid)
        for ch in children.get(cid, []):
            stack.append(ch)

    ids = sorted(list(want))
    placeholders = ",".join(["%s"] * len(ids))
    q = f"""
    SELECT id, name, category, tags
    FROM asset
    WHERE category_id IN ({placeholders})
      AND name LIKE %s
    ORDER BY id DESC
    LIMIT %s
    """
    with DB.connect().cursor() as cur:
        cur.execute(q, (*ids, like, limit))
        return cur.fetchall()


def fetch_assets_simple(category_id: int, include_children: bool, term: str = "%", field: str = "Name", limit: int = 500):
    """
    Return list of (id, name, description) for catalog grid.

    field values expected from UI combobox: "Name", "Tags", "Artikel-Nr", "Hersteller"
    """
    term = (term or "").strip() or "%"
    like = term if "%" in term else f"%{term}%"

    colmap = {
        "Name": "name",
        "Tags": "tags",
        "Artikel-Nr": "article_no",
        "Hersteller": "manufacturer",
    }
    col = colmap.get(field, "name")

    # No category filter (global search)
    with DB.connect().cursor() as cur:
        if category_id is None:
            q = f"""
            SELECT id, name, description
            FROM asset
            WHERE {col} LIKE %s
            ORDER BY id DESC
            LIMIT %s
            """
            cur.execute(q, (like, limit))
            return cur.fetchall()

        if not include_children:
            q = f"""
            SELECT id, name, description
            FROM asset
            WHERE category_id=%s AND {col} LIKE %s
            ORDER BY id DESC
            LIMIT %s
            """
            cur.execute(q, (category_id, like, limit))
            return cur.fetchall()

    # include children: compute category ids in python
    cats = fetch_categories()
    children = {}
    for c in cats:
        children.setdefault(c["parent_id"], []).append(c["id"])

    want = set()
    stack = [int(category_id)]
    while stack:
        cid = stack.pop()
        if cid in want:
            continue
        want.add(cid)
        for ch in children.get(cid, []):
            stack.append(int(ch))

    ids = sorted(list(want))
    placeholders = ",".join(["%s"] * len(ids))
    q = f"""
    SELECT id, name, description
    FROM asset
    WHERE category_id IN ({placeholders})
      AND {col} LIKE %s
    ORDER BY id DESC
    LIMIT %s
    """
    with DB.connect().cursor() as cur:
        cur.execute(q, (*ids, like, limit))
        return cur.fetchall()


def fetch_files(asset_id: int):
    q = "SELECT file_role, filename, bytes_blob, sha256 FROM asset_file WHERE asset_id=%s"
    with DB.connect().cursor() as cur:
        cur.execute(q, (asset_id,))
        return cur.fetchall()


def fetch_thumb(asset_id: int):
    q = "SELECT mime_type, bytes_blob FROM asset_thumb WHERE asset_id=%s"
    with DB.connect().cursor() as cur:
        cur.execute(q, (asset_id,))
        return cur.fetchone()


def upsert_thumb(asset_id: int, png_bytes: bytes):
    q = """
    INSERT INTO asset_thumb (asset_id, mime_type, bytes_blob)
    VALUES (%s, %s, %s)
    ON DUPLICATE KEY UPDATE
      mime_type=VALUES(mime_type),
      bytes_blob=VALUES(bytes_blob),
      updated_at=CURRENT_TIMESTAMP
    """
    with DB.connect().cursor() as cur:
        cur.execute(q, (asset_id, "image/png", png_bytes))




def delete_thumb(asset_id: int):
    q = "DELETE FROM asset_thumb WHERE asset_id=%s"
    with DB.connect().cursor() as cur:
        cur.execute(q, (asset_id,))
def insert_asset(name, category_text, tags, description, params_text, category_id):
    q = """
    INSERT INTO asset (name, category, tags, description, params_json, category_id)
    VALUES (%s, %s, %s, %s, %s, %s)
    """
    with DB.connect().cursor() as cur:
        cur.execute(q, (name, category_text, tags, description, params_text, category_id))
        return int(cur.lastrowid)


def insert_asset_file(asset_id, role, path):
    with open(path, "rb") as f:
        data = f.read()
    digest = _sha256(data)
    size = len(data)
    mime, _ = mimetypes.guess_type(path)
    mime = mime or "application/octet-stream"
    filename = os.path.basename(path)

    q = """
    INSERT INTO asset_file
      (asset_id, file_role, filename, mime_type, bytes_blob, sha256, size_bytes)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    with DB.connect().cursor() as cur:
        cur.execute(q, (asset_id, role, filename, mime, data, digest, size))
def get_asset(asset_id: int):
    q = """
    SELECT id, name, category, tags, description, params_json, category_id,
           article_no, manufacturer, unit, purchase_net, sell_net, factor_sell, time_minutes
    FROM asset
    WHERE id=%s
    """
    with DB.connect().cursor() as cur:
        cur.execute(q, (asset_id,))
        return cur.fetchone()

def update_asset(asset_id: int, data: dict):
    # erlaubte Felder (Fixfelder + bestehende)
    allowed = {
        "name", "category", "tags", "description", "params_json", "category_id",
        "article_no", "manufacturer", "unit", "purchase_net", "sell_net", "factor_sell", "time_minutes"
    }
    keys = [k for k in data.keys() if k in allowed]
    if not keys:
        return

    sets = ", ".join([f"{k}=%s" for k in keys])
    vals = [data[k] for k in keys]
    q = f"UPDATE asset SET {sets} WHERE id=%s"
    with DB.connect().cursor() as cur:
        cur.execute(q, (*vals, asset_id))

def delete_asset(asset_id: int):
    # ON DELETE CASCADE räumt abhängige Tabellen auf (asset_file, asset_thumb, asset_pset, asset_pset_value)
    q = "DELETE FROM asset WHERE id=%s"
    with DB.connect().cursor() as cur:
        cur.execute(q, (asset_id,))

def list_psets():
    q = "SELECT id, name, label FROM pset ORDER BY sort, label"
    with DB.connect().cursor() as cur:
        cur.execute(q)
        return cur.fetchall()

def list_pset_fields(pset_id: int):
    q = """
    SELECT id, name, label, field_type, unit
    FROM pset_field
    WHERE pset_id=%s
    ORDER BY sort, label
    """
    with DB.connect().cursor() as cur:
        cur.execute(q, (pset_id,))
        return cur.fetchall()

def get_asset_psets(asset_id: int):
    q = "SELECT pset_id FROM asset_pset WHERE asset_id=%s"
    with DB.connect().cursor() as cur:
        cur.execute(q, (asset_id,))
        return [int(r[0]) for r in cur.fetchall()]

def set_asset_psets(asset_id: int, pset_ids: list[int]):
    # einfache Strategie: löschen + neu einfügen
    with DB.connect().cursor() as cur:
        cur.execute("DELETE FROM asset_pset WHERE asset_id=%s", (asset_id,))
        for pid in pset_ids:
            cur.execute("INSERT INTO asset_pset (asset_id, pset_id) VALUES (%s, %s)", (asset_id, pid))

def get_asset_values(asset_id: int):
    # liefert dict: field_id -> typed values
    q = """
    SELECT field_id, value_text, value_number, value_money, value_bool, value_date
    FROM asset_pset_value
    WHERE asset_id=%s
    """
    with DB.connect().cursor() as cur:
        cur.execute(q, (asset_id,))
        rows = cur.fetchall()

    out = {}
    for r in rows:
        out[int(r[0])] = {
            "text": r[1],
            "number": r[2],
            "money": r[3],
            "bool": r[4],
            "date": r[5],
        }
    return out

def upsert_asset_value(asset_id: int, field_id: int, field_type: str, value):
    # setzt nur das passende value_* Feld, andere auf NULL
    cols = {"text":"value_text","number":"value_number","money":"value_money","bool":"value_bool","date":"value_date"}
    col = cols.get(field_type, "value_text")

    q = f"""
    INSERT INTO asset_pset_value (asset_id, field_id, value_text, value_number, value_money, value_bool, value_date)
    VALUES (%s, %s, NULL, NULL, NULL, NULL, NULL)
    ON DUPLICATE KEY UPDATE
      value_text=NULL, value_number=NULL, value_money=NULL, value_bool=NULL, value_date=NULL
    """
    with DB.connect().cursor() as cur:
        cur.execute(q, (asset_id, field_id))
        cur.execute(f"UPDATE asset_pset_value SET {col}=%s WHERE asset_id=%s AND field_id=%s", (value, asset_id, field_id))





# -----------------------------
# Project DB Helpers (schema-adaptive)
# Your current project table columns (per SHOW COLUMNS):
# id, project_no, name, customer, address, contact, email, phone, currency, notes,
# created_at, updated_at, description, status
# -----------------------------
_PROJECT_COLS_CACHE = None

def _project_cols():
    global _PROJECT_COLS_CACHE
    if _PROJECT_COLS_CACHE is not None:
        return _PROJECT_COLS_CACHE
    cols = set()
    try:
        with DB.connect().cursor() as cur:
            cur.execute("SHOW COLUMNS FROM project")
            rows = cur.fetchall()
        for r in rows:
            cols.add(str(r[0]))
    except Exception:
        cols = set()
    _PROJECT_COLS_CACHE = cols
    return cols

def _pick_project_col(*names):
    cols = _project_cols()
    for n in names:
        if n in cols:
            return n
    return None

def insert_project(name: str,
                   project_no=None,
                   customer=None,
                   address=None,
                   contact=None,
                   email=None,
                   phone=None,
                   currency=None,
                   notes=None,
                   description=None,
                   status="draft"):
    cols = _project_cols()

    name_col   = _pick_project_col("name", "project_name", "title", "titel") or "name"
    no_col     = _pick_project_col("project_no", "project_nr", "projekt_no", "projekt_nr", "nr")
    cust_col   = _pick_project_col("customer", "customer_name", "kunde", "client")
    addr_col   = _pick_project_col("address", "customer_address", "adresse")
    cont_col   = _pick_project_col("contact", "contact_name", "kontakt", "ansprechpartner")
    email_col  = _pick_project_col("email", "customer_email", "mail")
    phone_col  = _pick_project_col("phone", "customer_phone", "tel", "telefon")
    curr_col   = _pick_project_col("currency")
    # some schemas use notes instead of description
    notes_col  = _pick_project_col("notes")
    desc_col   = _pick_project_col("description", "project_description")
    status_col = _pick_project_col("status", "state", "project_status")

    fields = [name_col]
    values = [name]

    def add(col, val):
        if col and (col in cols) and (col not in fields):
            fields.append(col)
            values.append(val)

    add(no_col, project_no)
    add(cust_col, customer)
    add(addr_col, address)
    add(cont_col, contact)
    add(email_col, email)
    add(phone_col, phone)
    add(curr_col, currency)
    # write both if present (keep in sync)
    if desc_col:
        add(desc_col, description)
    elif notes_col:
        add(notes_col, description)
    if notes_col:
        add(notes_col, notes)
    add(status_col, status)

    cols_sql = ", ".join([f"`{c}`" for c in fields])
    ph_sql = ", ".join(["%s"] * len(fields))
    q = f"INSERT INTO project ({cols_sql}) VALUES ({ph_sql})"
    with DB.connect().cursor() as cur:
        cur.execute(q, tuple(values))
        return int(cur.lastrowid)

def fetch_projects(term: str = "", limit: int = 200):
    term = (term or "").strip()
    like = f"%{term}%"

    name_col   = _pick_project_col("name", "project_name", "title", "titel") or "name"
    no_col     = _pick_project_col("project_no", "project_nr", "projekt_no", "projekt_nr", "nr")
    cust_col   = _pick_project_col("customer", "customer_name", "kunde", "client")
    status_col = _pick_project_col("status", "state", "project_status")
    upd_col    = _pick_project_col("updated_at", "updated", "changed_at", "modified_at") or _pick_project_col("created_at", "created")

    sel_no = f"`{no_col}`" if no_col else "NULL"
    sel_cust = f"`{cust_col}`" if cust_col else "NULL"
    sel_status = f"`{status_col}`" if status_col else "NULL"
    sel_upd = f"`{upd_col}`" if upd_col else "NULL"

    where = f"(%s='' OR `{name_col}` LIKE %s"
    params = [term, like]
    if no_col:
        where += f" OR `{no_col}` LIKE %s"
        params.append(like)
    if cust_col:
        where += f" OR `{cust_col}` LIKE %s"
        params.append(like)
    where += ")"

    q = f"""
    SELECT id,
           `{name_col}` AS name,
           {sel_no} AS project_no,
           {sel_cust} AS customer,
           {sel_status} AS status,
           {sel_upd} AS updated_at
    FROM project
    WHERE {where}
    ORDER BY {sel_upd} DESC, id DESC
    LIMIT %s
    """
    params.append(limit)
    with DB.connect().cursor() as cur:
        cur.execute(q, tuple(params))
        return cur.fetchall()

def get_project(project_id: int):
    name_col   = _pick_project_col("name", "project_name", "title", "titel") or "name"
    no_col     = _pick_project_col("project_no", "project_nr", "projekt_no", "projekt_nr", "nr")
    cust_col   = _pick_project_col("customer", "customer_name", "kunde", "client")
    addr_col   = _pick_project_col("address", "customer_address", "adresse")
    cont_col   = _pick_project_col("contact", "contact_name", "kontakt", "ansprechpartner")
    email_col  = _pick_project_col("email", "customer_email", "mail")
    phone_col  = _pick_project_col("phone", "customer_phone", "tel", "telefon")
    curr_col   = _pick_project_col("currency")
    notes_col  = _pick_project_col("notes")
    desc_col   = _pick_project_col("description", "project_description")
    status_col = _pick_project_col("status", "state", "project_status")

    sel = [
        "id",
        f"`{name_col}` AS name",
        (f"`{no_col}` AS project_no" if no_col else "NULL AS project_no"),
        (f"`{cust_col}` AS customer" if cust_col else "NULL AS customer"),
        (f"`{addr_col}` AS address" if addr_col else "NULL AS address"),
        (f"`{cont_col}` AS contact" if cont_col else "NULL AS contact"),
        (f"`{email_col}` AS email" if email_col else "NULL AS email"),
        (f"`{phone_col}` AS phone" if phone_col else "NULL AS phone"),
        (f"`{curr_col}` AS currency" if curr_col else "NULL AS currency"),
        (f"`{notes_col}` AS notes" if notes_col else "NULL AS notes"),
        (f"`{desc_col}` AS description" if desc_col else "NULL AS description"),
        (f"`{status_col}` AS status" if status_col else "NULL AS status"),
    ]
    q = f"SELECT {', '.join(sel)} FROM project WHERE id=%s"
    with DB.connect().cursor() as cur:
        cur.execute(q, (project_id,))
        return cur.fetchone()

def update_project(project_id: int, data: dict):
    cols = _project_cols()

    name_col   = _pick_project_col("name", "project_name", "title", "titel") or "name"
    no_col     = _pick_project_col("project_no", "project_nr", "projekt_no", "projekt_nr", "nr")
    cust_col   = _pick_project_col("customer", "customer_name", "kunde", "client")
    addr_col   = _pick_project_col("address", "customer_address", "adresse")
    cont_col   = _pick_project_col("contact", "contact_name", "kontakt", "ansprechpartner")
    email_col  = _pick_project_col("email", "customer_email", "mail")
    phone_col  = _pick_project_col("phone", "customer_phone", "tel", "telefon")
    curr_col   = _pick_project_col("currency")
    notes_col  = _pick_project_col("notes")
    desc_col   = _pick_project_col("description", "project_description")
    status_col = _pick_project_col("status", "state", "project_status")

    mapping = {
        "name": name_col,
        "project_no": no_col,
        "customer": cust_col,
        "address": addr_col,
        "contact": cont_col,
        "email": email_col,
        "phone": phone_col,
        "currency": curr_col,
        "notes": notes_col,
        "description": desc_col if desc_col else notes_col,
        "status": status_col,
    }

    sets = []
    vals = []
    for k, v in (data or {}).items():
        col = mapping.get(k)
        if col and col in cols:
            sets.append(f"`{col}`=%s")
            vals.append(v)

    if not sets:
        return
    q = "UPDATE project SET " + ", ".join(sets) + " WHERE id=%s"
    with DB.connect().cursor() as cur:
        cur.execute(q, (*vals, project_id))

def fetch_project_items(project_id: int):
    q = """
    SELECT id, asset_id, title, qty, unit, length_m, remark, purchase_net, sell_net, factor_sell, time_minutes, sort
    FROM project_item
    WHERE project_id=%s
    ORDER BY sort, id
    """
    with DB.connect().cursor() as cur:
        cur.execute(q, (project_id,))
        return cur.fetchall()

# -----------------------------
# Cache helpers
# -----------------------------
def write_blob_to_cache(role: str, filename: str, blob: bytes, sha256_hex: str | None):
    base = os.path.basename(filename) if filename else role
    base = _safe_name(base)
    digest = sha256_hex or _sha256(blob)

    _, ext = os.path.splitext(base)
    if not ext:
        ext = {"fcstd": ".FCStd", "step": ".step", "stl": ".stl", "dxf": ".dxf"}.get(str(role).lower(), "")

    out_path = os.path.join(CACHE_DIR, f"{digest}{ext}")
    if not os.path.exists(out_path):
        with open(out_path, "wb") as f:
            f.write(blob)
    return out_path


def thumb_cache_path(asset_id: int):
    return os.path.join(THUMB_CACHE_DIR, f"thumb_{asset_id}.png")


def thumb_cache_path_sized(asset_id: int, size: int):
    """Persistent derived cache for scaled thumbnails (UI icon sizes).
    Keeps master thumb_{id}.png as the original DB thumb bytes.
    """
    try:
        s = int(size or 0)
    except Exception:
        s = 0
    if s <= 0:
        return thumb_cache_path(asset_id)
    return os.path.join(THUMB_CACHE_DIR, f"thumb_{asset_id}_{s}.png")


def qicon_from_thumb(asset_id: int, size: int = 256):
    """Return a QIcon for an asset thumbnail at a given UI size.
    Uses a persistent derived cache file thumb_{id}_{size}.png to avoid repeated scaling.
    Falls back to master thumb_{id}.png.
    """
    try:
        asset_id = int(asset_id)
    except Exception:
        return QtGui.QIcon()

    try:
        size = int(size or 0)
    except Exception:
        size = 0
    if size <= 0:
        size = 256

    # Prefer derived cache
    try:
        cp_s = thumb_cache_path_sized(asset_id, size)
        if os.path.exists(cp_s):
            pix = QtGui.QPixmap(cp_s)
            if not pix.isNull():
                return QtGui.QIcon(pix)
    except Exception:
        pass

    # Ensure master cache exists (fetch from DB if needed)
    cp = thumb_cache_path(asset_id)
    try:
        if not os.path.exists(cp):
            row = fetch_thumb(asset_id)
            if row and row[1]:
                with open(cp, "wb") as f:
                    f.write(row[1])
    except Exception:
        pass

    # Load master and scale to target size, write derived cache
    try:
        if os.path.exists(cp):
            pix = QtGui.QPixmap(cp)
            if not pix.isNull():
                pix2 = pix.scaled(size, size, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
                try:
                    cp_s = thumb_cache_path_sized(asset_id, size)
                    if cp_s != cp and (not os.path.exists(cp_s)):
                        pix2.save(cp_s, "PNG")
                except Exception:
                    pass
                return QtGui.QIcon(pix2)
    except Exception:
        pass

    return QtGui.QIcon()


def _qicon_from_text(text: str, size: int = 32):
    """Fallback icon: generate a simple tile with 1-3 letters."""
    try:
        txt = (text or "").strip()
        if not txt:
            txt = "?"
        letters = "".join([w[0] for w in txt.split()[:2]]).upper()[:3] or txt[:2].upper()
        img = QtGui.QImage(size, size, QtGui.QImage.Format_ARGB32)
        img.fill(QtGui.QColor("#f2f2f2"))
        p = QtGui.QPainter(img)
        p.setPen(QtGui.QColor("#222"))
        f = QtGui.QFont()
        f.setBold(True)
        f.setPointSize(max(8, int(size*0.35)))
        p.setFont(f)
        p.drawRect(0, 0, size-1, size-1)
        p.drawText(QtCore.QRect(0,0,size,size), QtCore.Qt.AlignCenter, letters)
        p.end()
        return QtGui.QIcon(QtGui.QPixmap.fromImage(img))
    except Exception:
        return None


def fetch_category_image_blob(category_id: int):
    """Try to fetch category image bytes from either category_image table or category.image_blob column."""
    # 1) category_image table (preferred)
    try:
        q = "SELECT bytes_blob FROM category_image WHERE category_id=%s"
        with DB.connect().cursor() as cur:
            cur.execute(q, (category_id,))
            r = cur.fetchone()
        if r and r[0]:
            return r[0]
    except Exception:
        pass

    # 2) category.image_blob column (if present)
    try:
        q = "SELECT image_blob FROM category WHERE id=%s"
        with DB.connect().cursor() as cur:
            cur.execute(q, (category_id,))
            r = cur.fetchone()
        if r and r[0]:
            return r[0]
    except Exception:
        pass
    return None


def qicon_from_category(category_id: int, name: str, size: int = 256):
    """Return QIcon for category; uses stored image if available, else generated text tile.
    size: target pixel size (icons will be scaled to this size).
    """
    blob = fetch_category_image_blob(category_id)
    if blob:
        try:
            img = QtGui.QImage.fromData(blob)
            if not img.isNull():
                pix = QtGui.QPixmap.fromImage(img)
                if size and (pix.width() != size or pix.height() != size):
                    pix = pix.scaled(size, size, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
                return QtGui.QIcon(pix)
        except Exception:
            pass
    return _qicon_from_text(name, size if size else 32)

# -----------------------------
# FreeCAD actions
# -----------------------------
def open_fcstd(path: str):
    App.openDocument(path)
    if App.ActiveDocument:
        Gui.ActiveDocument = Gui.getDocument(App.ActiveDocument.Name)
        Gui.SendMsgToActiveView("ViewFit")


def import_into_active(path: str):
    doc = App.ActiveDocument or App.newDocument()
    low = path.lower()
    if low.endswith(".step") or low.endswith(".stp"):
        import ImportGui
        ImportGui.insert(path, doc.Name)
    elif low.endswith(".stl"):
        import Mesh
        Mesh.insert(path, doc.Name)
    elif low.endswith(".dxf"):
        import importDXF
        importDXF.insert(path, doc.Name)
    else:
        import ImportGui
        ImportGui.insert(path, doc.Name)
    doc.recompute()
    Gui.ActiveDocument = Gui.getDocument(doc.Name)
    Gui.SendMsgToActiveView("ViewFit")


def import_into_doc(path: str, doc):
    """Importiert Datei in ein bestimmtes Dokument (nicht ins Preview)."""
    if doc is None:
        doc = App.ActiveDocument or App.newDocument("Project")
    # doc kann Name oder Document sein
    if isinstance(doc, str):
        doc = App.getDocument(doc)
    if doc is None:
        doc = App.ActiveDocument or App.newDocument("Project")

    prev = App.ActiveDocument
    try:
        try:
            App.setActiveDocument(doc.Name)
        except Exception:
            pass
        import_into_active(path)
    finally:
        if prev:
            try:
                App.setActiveDocument(prev.Name)
            except Exception:
                pass


# -----------------------------
# 3D Preview Manager
# -----------------------------
class PreviewManager(QtWidgets.QWidget):
    PREVIEW_DOC_NAME = "__SGK_PREVIEW__"

    def __init__(self, parent=None):
        super().__init__(parent)
        self.vbox = QtWidgets.QVBoxLayout(self)
        self.vbox.setContentsMargins(0, 0, 0, 0)

        head = QtWidgets.QHBoxLayout()
        self.label = QtWidgets.QLabel("3D Preview")
        self.label.setStyleSheet("font-weight:600; padding:4px;")
        head.addWidget(self.label, 1)
        self.isoBtn = QtWidgets.QPushButton("Iso")
        self.fitBtn = QtWidgets.QPushButton("Fit")
        self.isoBtn.clicked.connect(self.iso_view)
        self.fitBtn.clicked.connect(self.fit_all)
        head.addWidget(self.isoBtn)
        head.addWidget(self.fitBtn)
        self.vbox.addLayout(head)

        self.view_widget = None
        self.preview_doc = None
        self.preview_view = None
        self._preview_owned = False


        self.placeholder = QtWidgets.QLabel("Wähle ein Asset aus…")
        self.placeholder.setAlignment(QtCore.Qt.AlignCenter)
        self.placeholder.setStyleSheet("color:#888; padding:12px;")
        self.vbox.addWidget(self.placeholder, 1)

    def _detach_old_view(self):
        if self.view_widget is not None:
            self.vbox.removeWidget(self.view_widget)
            self.view_widget.setParent(None)
            self.view_widget = None
        self.preview_view = None

    def _close_preview_doc(self):
        if getattr(self, "preview_doc", None) and getattr(self, "_preview_owned", False):
            try:
                App.closeDocument(self.preview_doc.Name)
            except Exception:
                pass
        self.preview_doc = None
        self._preview_owned = False

    def _ensure_preview_doc(self):
        """Legacy: create empty preview doc (not used in V3.35)."""
        self._close_preview_doc()
        self.preview_doc = App.newDocument(self.PREVIEW_DOC_NAME)
        self._preview_owned = True

        try:
            self.current_asset_id = int(asset_id) if asset_id is not None else None
        except Exception:
            self.current_asset_id = None
        return self.preview_doc

    def _embed_view(self, gdoc):
        self._detach_old_view()
        try:
            self.placeholder.setParent(None)
        except Exception:
            pass

        view = gdoc.ActiveView
        self.preview_view = view

        try:
            vw = view.getWidget()
            vw.setParent(self)
            self.vbox.addWidget(vw, 1)
            self.view_widget = vw
            return True
        except Exception:
            return False

    def load_fcstd(self, fcstd_path: str, asset_id=None):
        # Öffnet das FCStd direkt als temporäres Preview-Dokument und bettet die Ansicht ein.
        # Kein copyObject + recompute -> reduziert Expression/Binding Fehler.
        self.label.setText(f"3D Preview: {os.path.basename(fcstd_path)}")
        self._close_preview_doc()

        opened = App.openDocument(fcstd_path)
        self.preview_doc = opened
        self._preview_owned = True

        try:
            opened.Label = "[Preview] " + os.path.basename(fcstd_path)
        except Exception:
            pass

        gdoc = Gui.getDocument(opened.Name)
        embedded = self._embed_view(gdoc)
        if embedded:
            self.iso_view()
            self.fit_all()
        else:
            Gui.ActiveDocument = gdoc
            self.iso_view()
            self.fit_all()

    def iso_view(self):
        try:
            if self.preview_view:
                self.preview_view.viewIsometric()
        except Exception:
            pass

    def fit_all(self):
        try:
            if self.preview_view:
                self.preview_view.fitAll()
        except Exception:
            pass

    def _prepare_thumbnail_scene(self):
        """Try to hide construction/reference objects so thumbnails look clean."""
        try:
            doc = getattr(self, "preview_doc", None)
            if not doc:
                return
            hide_typeids = set([
                "App::Plane", "App::Line", "App::Point",
                "PartDesign::Plane", "PartDesign::Line", "PartDesign::Point",
                "PartDesign::CoordinateSystem",
                "Sketcher::SketchObject",
                "Part::Datum", "PartDesign::DatumPlane", "PartDesign::DatumLine", "PartDesign::DatumPoint",
            ])
            for obj in getattr(doc, "Objects", []):
                try:
                    vo = obj.ViewObject
                except Exception:
                    vo = None
                if not vo:
                    continue
                tid = getattr(obj, "TypeId", "") or ""
                name = getattr(obj, "Name", "") or ""
                label = getattr(obj, "Label", "") or ""
                is_hide = False
                if tid in hide_typeids:
                    is_hide = True
                if name.lower().startswith(("datum", "sketch", "origin")):
                    is_hide = True
                if label.lower().startswith(("datum", "sketch", "origin")):
                    is_hide = True
                try:
                    if is_hide:
                        vo.Visibility = False
                    else:
                        vo.Visibility = True
                        # enforce shaded view when possible
                        try:
                            vo.DisplayMode = "Shaded"
                        except Exception:
                            pass
                except Exception:
                    pass
        except Exception:
            pass

    def render_thumb_png_bytes(self, w=768, h=768, view_mode="Front"):
        """Render a clean thumbnail: default Front view, orthographic, hide helper planes/sketches."""
        if not self.preview_view:
            raise RuntimeError("Kein Preview aktiv.")
        # camera + view
        try:
            if view_mode == "Front":
                self.preview_view.viewFront()
            elif view_mode == "Iso":
                self.preview_view.viewIsometric()
            elif view_mode == "Top":
                self.preview_view.viewTop()
            elif view_mode == "Right":
                self.preview_view.viewRight()
        except Exception:
            pass
        try:
            self.preview_view.setCameraType("Orthographic")
        except Exception:
            pass
        # clean scene + fit
        self._prepare_thumbnail_scene()
        try:
            self.preview_view.fitAll()
        except Exception:
            pass
        return self.render_png_bytes(w, h)

    def render_png_bytes(self, w=256, h=256):
        if not self.preview_view:
            raise RuntimeError("Kein Preview aktiv.")
        tmp_path = os.path.join(CACHE_DIR, "__tmp_thumb.png")
        try:
            try:
                self.preview_view.saveImage(tmp_path, w, h, "White")
            except Exception:
                self.preview_view.saveImage(tmp_path, w, h)
            with open(tmp_path, "rb") as f:
                return f.read()
        finally:
            try:
                os.remove(tmp_path)
            except Exception:
                pass


# -----------------------------
# Settings dialog (DB config)
# -----------------------------
class DbSettingsDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("DB Einstellungen")
        self.setModal(True)
        self.resize(520, 220)

        layout = QtWidgets.QFormLayout(self)

        self.edHost = QtWidgets.QLineEdit(DB.host)
        self.edUser = QtWidgets.QLineEdit(DB.user)
        self.edPass = QtWidgets.QLineEdit(DB.password)
        self.edPass.setEchoMode(QtWidgets.QLineEdit.Password)
        self.edDb = QtWidgets.QLineEdit(DB.dbname)

        layout.addRow("Host", self.edHost)
        layout.addRow("User", self.edUser)
        layout.addRow("Passwort", self.edPass)
        layout.addRow("Datenbank", self.edDb)

        btns = QtWidgets.QHBoxLayout()
        self.btnTest = QtWidgets.QPushButton("Test Verbindung")
        self.btnOk = QtWidgets.QPushButton("OK")
        self.btnCancel = QtWidgets.QPushButton("Abbrechen")
        btns.addWidget(self.btnTest)
        btns.addStretch(1)
        btns.addWidget(self.btnOk)
        btns.addWidget(self.btnCancel)

        layout.addRow(btns)

        self.btnCancel.clicked.connect(self.reject)
        self.btnOk.clicked.connect(self.accept)
        self.btnTest.clicked.connect(self.on_test)

        self.msg = QtWidgets.QLabel("")
        self.msg.setStyleSheet("color:#666; padding:4px;")
        layout.addRow(self.msg)

    def on_test(self):
        DB.host = self.edHost.text().strip()
        DB.user = self.edUser.text().strip()
        DB.password = self.edPass.text()
        DB.dbname = self.edDb.text().strip()
        try:
            con = DB.connect()
            con.close()
            self.msg.setText("OK: Verbindung erfolgreich.")
        except Exception as e:
            self.msg.setText(f"Fehler: {e}")

    def apply(self):
        DB.host = self.edHost.text().strip()
        DB.user = self.edUser.text().strip()
        DB.password = self.edPass.text()
        DB.dbname = self.edDb.text().strip()


# -----------------------------
# Main Panel
# -----------------------------




# -----------------------------
# Settings dialog (Image sizes)
# -----------------------------
class ImageSizeSettingsDialog(QtWidgets.QDialog):
    """
    Bild-/Icon-Grössen & Vorschau-Settings.

    Fixwerte (Radio-Buttons, pro Bereich 1 Auswahl):
    - Kategorie Icons (Navigation links)
    - Asset Icons (Spalte 2 / Grid)
    - Zeile 2 / Spalte 1 (aktuelles Kategorie-Bild)
    - Zeile 2 / Spalte 2 (Breadcrumb-Icons)

    Zusätzlich:
    - Automatisches Thumbnail (PNG) – Auflösung (SpinBox)
    - Asset MouseOver Vorschau (aktivierbar, Bildgrösse + Text)
    """

    KEY_CAT = "CatNavIconSize"
    KEY_ASSET = "AssetGridIconSize"
    KEY_ROW2_C1 = "Row2Col1IconSize"
    KEY_ROW2_C2 = "Row2Col2IconSize"

    KEY_THUMBGEN = "ThumbGenSize"

    KEY_HOVER_ENABLED = "AssetHoverEnabled"
    KEY_HOVER_SIZE = "AssetHoverImageSize"
    KEY_HOVER_SHOW_TEXT = "AssetHoverShowText"
    KEY_HOVER_FONT_PT = "AssetHoverFontPt"
    KEY_HOVER_MAX_CHARS = "AssetHoverMaxChars"

    KEY_HOVER_MODE = "AssetHoverMode"  # 0=Ganzbild, 1=Lupe
    KEY_HOVER_LENS_SIZE = "AssetHoverLensSize"
    KEY_HOVER_LENS_ZOOM = "AssetHoverLensZoom"

    KEY_HOVER_LENS_SOURCE = "AssetHoverLensSource"  # 0=Thumbnail (DB), 1=Original Bilddatei (asset_file)

    CAT_CHOICES = [64, 96, 128]
    ASSET_CHOICES = [96, 128, 192]
    ROW2_CHOICES = [48, 64, 96]

    HOVER_LENS_SIZE_CHOICES = [240, 320, 400]
    HOVER_LENS_ZOOM_CHOICES = [2, 3, 4]

    def __init__(self, parent=None):
        super(ImageSizeSettingsDialog, self).__init__(parent)
        self.setWindowTitle("Bildgrössen")
        self.setModal(True)

        v = QtWidgets.QVBoxLayout(self)

        info = QtWidgets.QLabel(
            "Pro Bereich bitte eine Grösse wählen. Änderungen werden sofort nach 'Speichern' angewendet."
        )
        info.setWordWrap(True)
        v.addWidget(info)

        self.grpCat = self._make_group("Kategorie-Bilder (Navigation links)", self.CAT_CHOICES, self.KEY_CAT, 96)
        self.grpAsset = self._make_group("Asset-Bilder (Spalte 2 / Grid)", self.ASSET_CHOICES, self.KEY_ASSET, 192)
        self.grpRow2C1 = self._make_group("Zeile 2 / Spalte 1 (aktuelles Kategorie-Bild)", self.ROW2_CHOICES, self.KEY_ROW2_C1, 64)
        self.grpRow2C2 = self._make_group("Zeile 2 / Spalte 2 (Breadcrumb Icons)", self.ROW2_CHOICES, self.KEY_ROW2_C2, 64)

        v.addWidget(self.grpCat)
        v.addWidget(self.grpAsset)
        v.addWidget(self.grpRow2C1)
        v.addWidget(self.grpRow2C2)

        # Thumbnail-Generierung (automatisch)
        self.grpThumbGen = QtWidgets.QGroupBox("Automatisches Thumbnail (PNG) – Auflösung")
        layT = QtWidgets.QHBoxLayout(self.grpThumbGen)
        layT.setContentsMargins(10, 8, 10, 8)
        labT = QtWidgets.QLabel("Grösse:")
        self.spThumbGen = QtWidgets.QSpinBox()
        self.spThumbGen.setRange(128, 2048)
        self.spThumbGen.setSingleStep(64)
        self.spThumbGen.setSuffix(" px")
        self.spThumbGen.setValue(768)
        hintT = QtWidgets.QLabel('(wird für "Thumbnail automatisch erzeugen" verwendet)')
        hintT.setWordWrap(True)
        layT.addWidget(labT)
        layT.addWidget(self.spThumbGen)
        layT.addSpacing(8)
        layT.addWidget(hintT, 1)
        v.addWidget(self.grpThumbGen)

        # Asset Hover Vorschau
        self.grpHover = QtWidgets.QGroupBox("Asset MouseOver Vorschau")
        layH = QtWidgets.QGridLayout(self.grpHover)
        layH.setContentsMargins(10, 8, 10, 8)
        layH.setHorizontalSpacing(10)
        layH.setVerticalSpacing(6)

        self.chkHoverEnabled = QtWidgets.QCheckBox("Aktivieren")
        self.chkHoverEnabled.setChecked(True)

        # Mode (Ganzbild vs Lupe)
        self.bgHoverMode = QtWidgets.QButtonGroup(self.grpHover)
        self.bgHoverMode.setExclusive(True)
        self.rbHoverFull = QtWidgets.QRadioButton("Ganzbild + Text")
        self.rbHoverLens = QtWidgets.QRadioButton("Lupe (Ausschnitt) + Text")
        self.bgHoverMode.addButton(self.rbHoverFull, 0)
        self.bgHoverMode.addButton(self.rbHoverLens, 1)
        self.rbHoverFull.setChecked(True)

        # Full image size / Source size for lens (in px)
        self.spHoverSize = QtWidgets.QSpinBox()
        self.spHoverSize.setRange(256, 2048)
        self.spHoverSize.setSingleStep(64)
        self.spHoverSize.setSuffix(" px")
        self.spHoverSize.setValue(1024)

        # Lens display size (3 fixed)
        self.bgHoverLensSize = QtWidgets.QButtonGroup(self.grpHover)
        self.bgHoverLensSize.setExclusive(True)
        self._rbLensSize = []
        lens_wrap = QtWidgets.QWidget()
        lens_lay = QtWidgets.QHBoxLayout(lens_wrap)
        lens_lay.setContentsMargins(0, 0, 0, 0)
        lens_lay.setSpacing(8)
        for n in self.HOVER_LENS_SIZE_CHOICES:
            rb = QtWidgets.QRadioButton(f"{int(n)}px")
            self.bgHoverLensSize.addButton(rb, int(n))
            lens_lay.addWidget(rb)
            self._rbLensSize.append(rb)
        lens_lay.addStretch(1)
        try:
            self.bgHoverLensSize.button(int(self.HOVER_LENS_SIZE_CHOICES[1])).setChecked(True)  # 320
        except Exception:
            pass

        # Lens zoom (3 fixed)
        self.bgHoverLensZoom = QtWidgets.QButtonGroup(self.grpHover)
        self.bgHoverLensZoom.setExclusive(True)
        self._rbLensZoom = []
        zoom_wrap = QtWidgets.QWidget()
        zoom_lay = QtWidgets.QHBoxLayout(zoom_wrap)
        zoom_lay.setContentsMargins(0, 0, 0, 0)
        zoom_lay.setSpacing(8)
        for z in self.HOVER_LENS_ZOOM_CHOICES:
            rb = QtWidgets.QRadioButton(f"{int(z)}×")
            self.bgHoverLensZoom.addButton(rb, int(z))
            zoom_lay.addWidget(rb)
            self._rbLensZoom.append(rb)
        zoom_lay.addStretch(1)
        try:
            self.bgHoverLensZoom.button(int(self.HOVER_LENS_ZOOM_CHOICES[1])).setChecked(True)  # 3x
        except Exception:
            pass

        # Lupe Quelle (Thumbnail vs Originaldatei)
        self.bgHoverLensSource = QtWidgets.QButtonGroup(self.grpHover)
        self.bgHoverLensSource.setExclusive(True)
        self.rbHoverSrcThumb = QtWidgets.QRadioButton("Quelle: Thumbnail (schnell)")
        self.rbHoverSrcOrig = QtWidgets.QRadioButton("Quelle: Originaldatei (max Details)")
        self.bgHoverLensSource.addButton(self.rbHoverSrcThumb, 0)
        self.bgHoverLensSource.addButton(self.rbHoverSrcOrig, 1)
        self.rbHoverSrcThumb.setChecked(True)

        src_wrap = QtWidgets.QWidget()
        src_lay = QtWidgets.QHBoxLayout(src_wrap)
        src_lay.setContentsMargins(0, 0, 0, 0)
        src_lay.setSpacing(10)
        src_lay.addWidget(self.rbHoverSrcThumb)
        src_lay.addWidget(self.rbHoverSrcOrig)
        src_lay.addStretch(1)

        self.chkHoverText = QtWidgets.QCheckBox("Text/Beschreibung anzeigen")
        self.chkHoverText.setChecked(True)

        self.spHoverFont = QtWidgets.QSpinBox()
        self.spHoverFont.setRange(7, 18)
        self.spHoverFont.setSuffix(" pt")
        self.spHoverFont.setValue(10)

        self.spHoverMaxChars = QtWidgets.QSpinBox()
        self.spHoverMaxChars.setRange(80, 4000)
        self.spHoverMaxChars.setSingleStep(50)
        self.spHoverMaxChars.setValue(600)

        layH.addWidget(self.chkHoverEnabled, 0, 0, 1, 2)

        layH.addWidget(QtWidgets.QLabel("Modus:"), 1, 0)
        mode_wrap = QtWidgets.QWidget()
        mode_lay = QtWidgets.QHBoxLayout(mode_wrap)
        mode_lay.setContentsMargins(0, 0, 0, 0)
        mode_lay.setSpacing(10)
        mode_lay.addWidget(self.rbHoverFull)
        mode_lay.addWidget(self.rbHoverLens)
        mode_lay.addStretch(1)
        layH.addWidget(mode_wrap, 1, 1)

        layH.addWidget(QtWidgets.QLabel("Bildgrösse (Ganzbild / Quelle):"), 2, 0)
        layH.addWidget(self.spHoverSize, 2, 1)

        layH.addWidget(QtWidgets.QLabel("Lupe Fenstergrösse:"), 3, 0)
        layH.addWidget(lens_wrap, 3, 1)

        layH.addWidget(QtWidgets.QLabel("Lupe Zoom:"), 4, 0)
        layH.addWidget(zoom_wrap, 4, 1)

        layH.addWidget(QtWidgets.QLabel("Lupe Quelle:"), 5, 0)
        layH.addWidget(src_wrap, 5, 1)

        layH.addWidget(self.chkHoverText, 6, 0, 1, 2)
        layH.addWidget(QtWidgets.QLabel("Textgrösse:"), 7, 0)
        layH.addWidget(self.spHoverFont, 7, 1)
        layH.addWidget(QtWidgets.QLabel("Text max. Zeichen:"), 8, 0)
        layH.addWidget(self.spHoverMaxChars, 8, 1)

        v.addWidget(self.grpHover)

        btns = QtWidgets.QHBoxLayout()
        btns.addStretch(1)
        self.btnCancel = QtWidgets.QPushButton("Abbrechen")
        self.btnSave = QtWidgets.QPushButton("Speichern")
        btns.addWidget(self.btnCancel)
        btns.addWidget(self.btnSave)
        v.addLayout(btns)

        self.btnCancel.clicked.connect(self.reject)
        self.btnSave.clicked.connect(self.accept)

        self._load_from_prefs()
        self.resize(560, 520)

        # enable/disable sub-controls
        self.chkHoverEnabled.toggled.connect(self._update_hover_enabled_ui)
        try:
            self.chkHoverText.toggled.connect(self._update_hover_enabled_ui)
        except Exception:
            pass
        try:
            self.rbHoverFull.toggled.connect(self._update_hover_enabled_ui)
            self.rbHoverLens.toggled.connect(self._update_hover_enabled_ui)
        except Exception:
            pass
        self._update_hover_enabled_ui()

    def _update_hover_enabled_ui(self):
        en = bool(self.chkHoverEnabled.isChecked())
        try:
            mode = 0
            try:
                mode = int(self.bgHoverMode.checkedId())
            except Exception:
                mode = 0

            # always available when enabled
            self.rbHoverFull.setEnabled(en)
            self.rbHoverLens.setEnabled(en)
            self.spHoverSize.setEnabled(en)

            # lens-only controls
            lens_en = en and (mode == 1)
            try:
                for b in self.bgHoverLensSize.buttons():
                    b.setEnabled(lens_en)
            except Exception:
                pass
            try:
                for b in self.bgHoverLensZoom.buttons():
                    b.setEnabled(lens_en)
            except Exception:
                pass

            # lens source controls
            try:
                for b in self.bgHoverLensSource.buttons():
                    b.setEnabled(lens_en)
            except Exception:
                pass

            # text controls
            self.chkHoverText.setEnabled(en)
            txt_en = en and self.chkHoverText.isChecked()
            self.spHoverFont.setEnabled(txt_en)
            self.spHoverMaxChars.setEnabled(txt_en)
        except Exception:
            pass

    def _make_group(self, title, choices, key, default_value):
        box = QtWidgets.QGroupBox(title)
        lay = QtWidgets.QHBoxLayout(box)
        lay.setContentsMargins(10, 8, 10, 8)
        bg = QtWidgets.QButtonGroup(box)
        bg.setExclusive(True)
        for n in choices:
            rb = QtWidgets.QRadioButton(f"{n}px")
            bg.addButton(rb, int(n))
            lay.addWidget(rb)
        lay.addStretch(1)
        box._bg = bg
        box._key = key
        box._default = int(default_value)
        box._choices = [int(x) for x in choices]
        return box

    def _pref_get_int(self, key, default_val):
        try:
            return int(_prefs.GetInt(str(key), int(default_val)))
        except Exception:
            try:
                return int(default_val)
            except Exception:
                return 0

    def _pref_set_int(self, key, v):
        try:
            _prefs.SetInt(str(key), int(v))
        except Exception:
            pass

    def _pref_get_bool(self, key, default_val=False):
        try:
            return bool(_prefs.GetBool(str(key), bool(default_val)))
        except Exception:
            return bool(default_val)

    def _pref_set_bool(self, key, v):
        try:
            _prefs.SetBool(str(key), bool(v))
        except Exception:
            # fallback int
            try:
                _prefs.SetInt(str(key), 1 if v else 0)
            except Exception:
                pass

    def _load_from_prefs(self):
        for box in [self.grpCat, self.grpAsset, self.grpRow2C1, self.grpRow2C2]:
            key = getattr(box, "_key", "")
            default_val = getattr(box, "_default", 0)
            val = self._pref_get_int(key, default_val)

            try:
                choices = [int(x) for x in getattr(box, "_choices", [])]
            except Exception:
                choices = []

            if val not in choices and choices:
                val = min(choices, key=lambda x: abs(int(x) - int(val)))

            try:
                btn = box._bg.button(int(val))
                if btn:
                    btn.setChecked(True)
            except Exception:
                pass

        # ThumbGen size
        try:
            v = self._pref_get_int(self.KEY_THUMBGEN, 768)
            v = max(128, min(2048, int(v)))
            self.spThumbGen.setValue(int(v))
        except Exception:
            pass

        # Hover
        try:
            self.chkHoverEnabled.setChecked(self._pref_get_bool(self.KEY_HOVER_ENABLED, True))
        except Exception:
            pass

        try:
            hs = self._pref_get_int(self.KEY_HOVER_SIZE, 1024)
            hs = max(256, min(2048, int(hs)))
            self.spHoverSize.setValue(int(hs))
        except Exception:
            pass

        try:
            self.chkHoverText.setChecked(self._pref_get_bool(self.KEY_HOVER_SHOW_TEXT, True))
        except Exception:
            pass

        try:
            fp = self._pref_get_int(self.KEY_HOVER_FONT_PT, 10)
            fp = max(7, min(18, int(fp)))
            self.spHoverFont.setValue(int(fp))
        except Exception:
            pass

        try:
            mc = self._pref_get_int(self.KEY_HOVER_MAX_CHARS, 600)
            mc = max(80, min(4000, int(mc)))
            self.spHoverMaxChars.setValue(int(mc))
        except Exception:
            pass

        # Mode + Lupe Settings
        try:
            mode = self._pref_get_int(self.KEY_HOVER_MODE, 0)
            mode = 1 if int(mode) == 1 else 0
            if mode == 1:
                self.rbHoverLens.setChecked(True)
            else:
                self.rbHoverFull.setChecked(True)
        except Exception:
            pass

        try:
            ls = self._pref_get_int(self.KEY_HOVER_LENS_SIZE, int(self.HOVER_LENS_SIZE_CHOICES[1]))
            choices = [int(x) for x in self.HOVER_LENS_SIZE_CHOICES]
            if choices and ls not in choices:
                ls = min(choices, key=lambda x: abs(int(x) - int(ls)))
            btn = self.bgHoverLensSize.button(int(ls))
            if btn:
                btn.setChecked(True)
        except Exception:
            pass

        try:
            lz = self._pref_get_int(self.KEY_HOVER_LENS_ZOOM, int(self.HOVER_LENS_ZOOM_CHOICES[1]))
            choices = [int(x) for x in self.HOVER_LENS_ZOOM_CHOICES]
            if choices and lz not in choices:
                lz = min(choices, key=lambda x: abs(int(x) - int(lz)))
            btn = self.bgHoverLensZoom.button(int(lz))
            if btn:
                btn.setChecked(True)
        except Exception:
            pass

        # Lupe Quelle
        try:
            src_mode = self._pref_get_int(self.KEY_HOVER_LENS_SOURCE, 0)
            src_mode = 1 if int(src_mode) == 1 else 0
            if src_mode == 1:
                self.rbHoverSrcOrig.setChecked(True)
            else:
                self.rbHoverSrcThumb.setChecked(True)
        except Exception:
            pass
        self._update_hover_enabled_ui()

    def values(self) -> dict:
        out = {}
        # radio groups
        for box in [self.grpCat, self.grpAsset, self.grpRow2C1, self.grpRow2C2]:
            key = getattr(box, "_key", "")
            try:
                out[key] = int(box._bg.checkedId())
            except Exception:
                out[key] = int(getattr(box, "_default", 0) or 0)

        # thumb gen
        try:
            out[self.KEY_THUMBGEN] = int(self.spThumbGen.value())
        except Exception:
            out[self.KEY_THUMBGEN] = 768

        # hover
        out[self.KEY_HOVER_ENABLED] = bool(self.chkHoverEnabled.isChecked())
        out[self.KEY_HOVER_SIZE] = int(self.spHoverSize.value())
        out[self.KEY_HOVER_SHOW_TEXT] = bool(self.chkHoverText.isChecked())
        out[self.KEY_HOVER_FONT_PT] = int(self.spHoverFont.value())
        out[self.KEY_HOVER_MAX_CHARS] = int(self.spHoverMaxChars.value())
        try:
            out[self.KEY_HOVER_MODE] = int(self.bgHoverMode.checkedId())
        except Exception:
            out[self.KEY_HOVER_MODE] = 0
        try:
            out[self.KEY_HOVER_LENS_SIZE] = int(self.bgHoverLensSize.checkedId())
        except Exception:
            out[self.KEY_HOVER_LENS_SIZE] = int(self.HOVER_LENS_SIZE_CHOICES[1])
        try:
            out[self.KEY_HOVER_LENS_ZOOM] = int(self.bgHoverLensZoom.checkedId())
        except Exception:
            out[self.KEY_HOVER_LENS_ZOOM] = int(self.HOVER_LENS_ZOOM_CHOICES[1])

        try:
            out[self.KEY_HOVER_LENS_SOURCE] = int(self.bgHoverLensSource.checkedId())
        except Exception:
            out[self.KEY_HOVER_LENS_SOURCE] = 0

        return out


    def apply(self):
        vals = self.values()

        # ints
        for k in [self.KEY_CAT, self.KEY_ASSET, self.KEY_ROW2_C1, self.KEY_ROW2_C2, self.KEY_THUMBGEN,
                  self.KEY_HOVER_SIZE, self.KEY_HOVER_FONT_PT, self.KEY_HOVER_MAX_CHARS,
                  self.KEY_HOVER_MODE, self.KEY_HOVER_LENS_SIZE, self.KEY_HOVER_LENS_ZOOM, self.KEY_HOVER_LENS_SOURCE]:
            if k in vals:
                self._pref_set_int(k, int(vals[k]))

        # bools
        for k in [self.KEY_HOVER_ENABLED, self.KEY_HOVER_SHOW_TEXT]:
            if k in vals:
                self._pref_set_bool(k, bool(vals[k]))

        return vals


# -----------------------------
# Hover Popup for Asset Thumbnails (Mouseover)
# -----------------------------
# --- moved to sgk_library.ui.library_browser.hover_popup ---
from sgk_library.ui.library_browser.hover_popup import AssetHoverPopup

# -----------------------------
# Simple Thumbnail Editor
# -----------------------------
class ThumbnailEditDialog(QtWidgets.QDialog):
    def __init__(self, parent, qimage: QtGui.QImage):
        super().__init__(parent)
        self.setWindowTitle("Thumbnail bearbeiten")
        self.setModal(True)

        self._orig = QtGui.QImage(qimage)
        self._img = QtGui.QImage(qimage)

        v = QtWidgets.QVBoxLayout(self)
        self.lbl = QtWidgets.QLabel()
        self.lbl.setAlignment(QtCore.Qt.AlignCenter)
        v.addWidget(self.lbl, 1)

        btns = QtWidgets.QHBoxLayout()
        self.btnRotL = QtWidgets.QPushButton("⟲ 90°")
        self.btnRotR = QtWidgets.QPushButton("⟳ 90°")
        self.btnFlipH = QtWidgets.QPushButton("⇋ Spiegel H")
        self.btnFlipV = QtWidgets.QPushButton("⇵ Spiegel V")
        self.btnReset = QtWidgets.QPushButton("Reset")
        btns.addWidget(self.btnRotL)
        btns.addWidget(self.btnRotR)
        btns.addWidget(self.btnFlipH)
        btns.addWidget(self.btnFlipV)
        btns.addWidget(self.btnReset)
        v.addLayout(btns)

        okrow = QtWidgets.QHBoxLayout()
        okrow.addStretch(1)
        self.btnCancel = QtWidgets.QPushButton("Abbrechen")
        self.btnSave = QtWidgets.QPushButton("Speichern")
        okrow.addWidget(self.btnCancel)
        okrow.addWidget(self.btnSave)
        v.addLayout(okrow)

        self.btnCancel.clicked.connect(self.reject)
        self.btnSave.clicked.connect(self.accept)
        self.btnRotL.clicked.connect(lambda: self._rotate(-90))
        self.btnRotR.clicked.connect(lambda: self._rotate(90))
        self.btnFlipH.clicked.connect(lambda: self._flip(True, False))
        self.btnFlipV.clicked.connect(lambda: self._flip(False, True))
        self.btnReset.clicked.connect(self._reset)

        self.resize(640, 520)
        self._refresh()

    def _refresh(self):
        pix = QtGui.QPixmap.fromImage(self._img)
        if not pix.isNull():
            pix = pix.scaled(512, 512, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
        self.lbl.setPixmap(pix)

    def _rotate(self, deg):
        tr = QtGui.QTransform()
        tr.rotate(deg)
        self._img = self._img.transformed(tr, QtCore.Qt.SmoothTransformation)
        self._refresh()

    def _flip(self, h, v):
        self._img = self._img.mirrored(h, v)
        self._refresh()

    def _reset(self):
        self._img = QtGui.QImage(self._orig)
        self._refresh()

    def result_png_bytes(self) -> bytes:
        ba = QtCore.QByteArray()
        buf = QtCore.QBuffer(ba)
        buf.open(QtCore.QIODevice.WriteOnly)
        self._img.save(buf, "PNG")
        return bytes(ba)
class SGKLibraryPanel(QtWidgets.QWidget):

    def _apply_nav_view_mode(self):
        # Ziel: Navigation bleibt IMMER eine vertikale Liste (kein Umbruch / kein Reflow),
        # auch wenn das Fenster kleiner wird. Scrollbar zeigt restliche Elemente.
        try:
            # verhindert "auto-resize to contents" Effekte
            try:
                self.navCats.setSizeAdjustPolicy(QtWidgets.QAbstractScrollArea.AdjustIgnored)
            except Exception:
                pass

            if getattr(self, "image_mode", True):
                # Bildmodus: ListMode (vertikal stabil), große Icons, ohne Text
                self.navCats.setViewMode(QtWidgets.QListView.ListMode)
                self.navCats.setFlow(QtWidgets.QListView.TopToBottom)
                self.navCats.setWrapping(False)
                self.navCats.setUniformItemSizes(True)
                self.navCats.setIconSize(QtCore.QSize(getattr(self,'CAT_NAV_ICON',96), getattr(self,'CAT_NAV_ICON',96)))
                self.navCats.setSpacing(6)
                self.navCats.setWordWrap(False)
                self.navCats.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
                self.navCats.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
            else:
                # Textmodus: ListMode mit Text
                self.navCats.setViewMode(QtWidgets.QListView.ListMode)
                self.navCats.setFlow(QtWidgets.QListView.TopToBottom)
                self.navCats.setWrapping(False)
                self.navCats.setUniformItemSizes(False)
                self.navCats.setIconSize(QtCore.QSize(getattr(self,'CAT_NAV_ICON',96), getattr(self,'CAT_NAV_ICON',96)))
                self.navCats.setSpacing(4)
                self.navCats.setWordWrap(True)
                self.navCats.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
                self.navCats.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        except Exception:
            pass


        # Apply mode also to Assetliste (Katalog-Grid)
        try:
            if hasattr(self, "catalogGrid") and self.catalogGrid:
                if self.navViewMode == "image":
                    self.catalogGrid.setViewMode(QtWidgets.QListView.IconMode)
                    self.catalogGrid.setFlow(QtWidgets.QListView.TopToBottom)   # eine Spalte
                    self.catalogGrid.setWrapping(False)
                    self.catalogGrid.setMovement(QtWidgets.QListView.Static)
                    self.catalogGrid.setResizeMode(QtWidgets.QListView.Adjust)
                    self.catalogGrid.setIconSize(QtCore.QSize(getattr(self,'ASSET_ICON',192), getattr(self,'ASSET_ICON',192)))
                    self.catalogGrid.setGridSize(QtCore.QSize(int(getattr(self,'ASSET_ICON',192))+12, int(getattr(self,'ASSET_ICON',192))+12))
                    self.catalogGrid.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
                    self.catalogGrid.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
                else:
                    self.catalogGrid.setViewMode(QtWidgets.QListView.ListMode)
                    self.catalogGrid.setFlow(QtWidgets.QListView.TopToBottom)
                    self.catalogGrid.setWrapping(False)
                    self.catalogGrid.setIconSize(QtCore.QSize(48, 48))
                    self.catalogGrid.setGridSize(QtCore.QSize())
                    self.catalogGrid.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOn)
                    self.catalogGrid.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)
        except Exception:
            pass

    # -----------------------------
    # Splitter Größen (Zeilen/Spalten) speichern & wiederherstellen
    # -----------------------------
    def _splitter_sizes_to_str(self, sizes):
        try:
            return ",".join([str(int(x)) for x in list(sizes)])
        except Exception:
            return ""

    def _splitter_sizes_from_str(self, s):
        out = []
        try:
            for part in (s or "").split(","):
                part = part.strip()
                if part and re.match(r"^-?\d+$", part):
                    out.append(int(part))
        except Exception:
            pass
        return out

    def _queue_save_splitter_sizes(self):
        try:
            if not hasattr(self, "_splitter_save_timer"):
                self._splitter_save_timer = QtCore.QTimer(self)
                self._splitter_save_timer.setSingleShot(True)
                self._splitter_save_timer.timeout.connect(self._save_splitter_sizes)
            self._splitter_save_timer.start(400)
        except Exception:
            pass

    def _save_splitter_sizes(self):
        try:
            if hasattr(self, "_param") and self._param:
                if hasattr(self, "rows_split") and self.rows_split:
                    self._param.SetString("RowSplitterSizes", self._splitter_sizes_to_str(self.rows_split.sizes()))
                if hasattr(self, "main_split") and self.main_split:
                    self._param.SetString("ColSplitterSizes", self._splitter_sizes_to_str(self.main_split.sizes()))
        except Exception:
            pass

    def _restore_splitter_sizes(self):
        try:
            if hasattr(self, "_param") and self._param:
                rs = self._splitter_sizes_from_str(self._param.GetString("RowSplitterSizes", ""))
                if hasattr(self, "rows_split") and self.rows_split and len(rs) >= 3:
                    self.rows_split.setSizes(rs[:3])

                cs = self._splitter_sizes_from_str(self._param.GetString("ColSplitterSizes", ""))
                if hasattr(self, "main_split") and self.main_split and len(cs) >= 3:
                    self.main_split.setSizes(cs[:3])
        except Exception:
            pass

    def closeEvent(self, ev):
        # auch wenn das Dock geschlossen wird: Größen merken
        try:
            self._save_splitter_sizes()
        except Exception:
            pass
        try:
            return super().closeEvent(ev)
        except Exception:
            try:
                ev.accept()
            except Exception:
                pass


    def _fixed_px_for_chars(self, widget, chars=30, pad=26, min_px=60):
        """Set a widget's fixed width based on approx. character count."""
        try:
            fm = QtGui.QFontMetrics(widget.font())
            w = fm.horizontalAdvance("M" * int(chars)) + int(pad)
            widget.setFixedWidth(max(int(min_px), int(w)))
            try:
                widget.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Preferred)
            except Exception:
                pass
        except Exception:
            try:
                widget.setMinimumWidth(240)
            except Exception:
                pass



    def __init__(self):
        super().__init__()
        # Bridge to legacy module-level helper functions (used by extracted modules)
        try:
            self._legacy_globals = globals()
        except Exception:
            self._legacy_globals = {}
        self.setWindowTitle("SGK Library (MySQL)")
        self.setMinimumSize(900, 620)

        self.connected = False

        # Icon Größen (über Einstellungen -> Bildgrössen…)
        self.CAT_NAV_ICON = 96
        self.ASSET_ICON = 192
        self.ROW2_COL1_ICON = 64
        self.ROW2_COL2_ICON = 64
        # legacy alias
        self.CAT_ICON = 96
        try:
            self._load_image_size_prefs()
        except Exception:
            pass

        self.categories_by_id = {}
        self.current_asset_id = None
        self.current_files = []
        self.category_map = {}  # category_id -> QTreeWidgetItem

        # --- Layout ---
        root_layout = QtWidgets.QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Zeilen-Splitter: Benutzer kann Zeile 2 in der Höhe anpassen
        self.rows_split = QtWidgets.QSplitter(QtCore.Qt.Vertical)
        root_layout.addWidget(self.rows_split, 1)

        # Zeile 1: Menü-Leiste (Widget, damit Splitter Höhe verwalten kann)
        top_wrap = QtWidgets.QWidget()
        top_wrap.setObjectName("sgk_row1_top")
        top_wrap.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        top = QtWidgets.QHBoxLayout(top_wrap)

        # --- Dropdown: Einstellungen ---
        self.btnMenuSettings = QtWidgets.QToolButton()
        self.btnMenuSettings.setText("Einstellungen")
        self.btnMenuSettings.setPopupMode(QtWidgets.QToolButton.InstantPopup)
        self.menuSettings = QtWidgets.QMenu(self)

        act_db = self.menuSettings.addAction("DB Einstellungen…")
        act_db.triggered.connect(self.on_settings)
        act_conn = self.menuSettings.addAction("Verbinden & Laden")
        act_conn.triggered.connect(self.on_connect_and_load)
        self.menuSettings.addSeparator()
        act_newcat = self.menuSettings.addAction("Kategorie Neu")
        act_newcat.triggered.connect(self.on_new_category)
        act_upload = self.menuSettings.addAction("Upload…")
        act_upload.triggered.connect(self.on_upload)

        self.menuSettings.addSeparator()
        self.actCacheEnable = QtWidgets.QAction("Cache aktivieren", self)
        self.actCacheEnable.setCheckable(True)
        self.actCacheEnable.setChecked(cache_enabled())
        self.actCacheEnable.triggered.connect(self.on_cache_toggle)
        self.menuSettings.addAction(self.actCacheEnable)

        act_cache_sync = self.menuSettings.addAction("Cache jetzt synchronisieren")
        act_cache_sync.triggered.connect(self.on_cache_sync)

        self.menuSettings.addSeparator()
        act_img_sizes = self.menuSettings.addAction("Bildgrössen…")
        act_img_sizes.triggered.connect(self.on_image_sizes)

        self.btnMenuSettings.setMenu(self.menuSettings)
        self.btnMenuSettings.clicked.connect(self.btnMenuSettings.showMenu)
        self.btnMenuSettings.setAutoRaise(False)

        # --- Dropdown: Ansicht ---
        self.btnMenuView = QtWidgets.QToolButton()
        self.btnMenuView.setText("Ansicht")
        self.btnMenuView.setPopupMode(QtWidgets.QToolButton.InstantPopup)
        self.menuView = QtWidgets.QMenu(self)

        # Unterkategorien (checkable)
        self.actChildren = QtWidgets.QAction("Unterkategorien berücksichtigen", self)
        self.actChildren.setCheckable(True)
        self.actChildren.setChecked(True)
        self.actChildren.toggled.connect(lambda _v: self.on_reload_tree())
        self.menuView.addAction(self.actChildren)

        self.menuView.addSeparator()

        # Text/Bild Modus (default aus Param)
        self._param = App.ParamGet("User parameter:BaseApp/Preferences/SGKLibrary")
        self.image_mode = self._param.GetBool("ImageMode", True)

        self.actImageMode = QtWidgets.QAction("Bildnavigation", self)
        self.actImageMode.setCheckable(True)
        self.actTextMode = QtWidgets.QAction("Textnavigation", self)
        self.actTextMode.setCheckable(True)

        group = QtWidgets.QActionGroup(self)
        group.setExclusive(True)
        group.addAction(self.actImageMode)
        group.addAction(self.actTextMode)

        self.actImageMode.setChecked(bool(self.image_mode))
        self.actTextMode.setChecked(not bool(self.image_mode))

        self.actImageMode.triggered.connect(lambda: self.on_toggle_mode(True))
        self.actTextMode.triggered.connect(lambda: self.on_toggle_mode(False))

        self.menuView.addAction(self.actImageMode)
        self.menuView.addAction(self.actTextMode)

        self.btnMenuView.setMenu(self.menuView)
        self.btnMenuView.clicked.connect(self.btnMenuView.showMenu)
        self.btnMenuView.setAutoRaise(False)

        # --- Search ---
        self.cbFilterField = QtWidgets.QComboBox()
        self.cbFilterField.addItems(["Name", "Tags", "Artikel-Nr", "Hersteller"])

        # Dropdown Items linksbündig und minimal etwas breiter (5px)
        try:
            for i in range(self.cbFilterField.count()):
                self.cbFilterField.setItemData(i, int(QtCore.Qt.AlignLeft | QtCore.Qt.AlignVCenter), QtCore.Qt.TextAlignmentRole)
        except Exception:
            pass
        # Breite des Dropdowns an Text anpassen
        try:
            self.cbFilterField.setSizeAdjustPolicy(QtWidgets.QComboBox.AdjustToContents)
        except Exception:
            pass
        try:
            self.cbFilterField.setMinimumContentsLength(0)
        except Exception:
            pass
        try:
            self.cbFilterField.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Preferred)
        except Exception:
            pass

        try:
            # robust Breite: längster Text + Pfeil/Style-Padding
            try:
                fm = self.cbFilterField.fontMetrics()
                longest = ""
                for _i in range(self.cbFilterField.count()):
                    t = str(self.cbFilterField.itemText(_i))
                    if len(t) > len(longest):
                        longest = t
                # extra Platz für Dropdown-Pfeil + Innenpadding
                w = int(fm.horizontalAdvance(longest)) + 42
                self.cbFilterField.setFixedWidth(w)
            except Exception:
                pass
        except Exception:
            pass

        self.searchEdit = QtWidgets.QLineEdit()
        self.searchEdit.setPlaceholderText("Filter…")
        # Breite ~21 Zeichen (30% kleiner)
        try:
            self._fixed_px_for_chars(self.searchEdit, 12)
        except Exception:
            pass
        try:
            self.searchEdit.setMaximumWidth(self.searchEdit.width())
        except Exception:
            pass
        self.searchEdit.returnPressed.connect(self.on_reload_tree)

        self.btnSearch = QtWidgets.QPushButton("Suchen")
        try:
            self.btnSearch.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Preferred)
        except Exception:
            pass
        try:
            self.btnSearch.setFixedWidth(int(self.btnSearch.sizeHint().width()) + 8)
        except Exception:
            pass
        self.btnSearch.clicked.connect(self.on_reload_tree)

        # add widgets to top
        top.addWidget(self.btnMenuSettings)
        top.addWidget(self.btnMenuView)
        top.addSpacing(12)
        top.addWidget(self.cbFilterField)
        top.addWidget(self.searchEdit)
        top.addWidget(self.btnSearch)
        top.addStretch(1)
        self.rows_split.addWidget(top_wrap)

        # Zeile 2: Aktuelle Kategorie (Bild) + Pfad/Text
        row2_wrap = QtWidgets.QWidget()
        row2_wrap.setObjectName("sgk_row2_breadcrumb")
        row2_wrap.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Preferred)
        row2_wrap.setMinimumHeight(42)
        row2 = QtWidgets.QHBoxLayout(row2_wrap)
        row2.setContentsMargins(0, 0, 0, 0)
        row2.setSpacing(8)

        self.currentCatIcon = QtWidgets.QLabel()
        self.currentCatIcon.setFixedSize(64, 64)
        self.currentCatIcon.setAlignment(QtCore.Qt.AlignCenter)
        self.currentCatIcon.setStyleSheet("border:1px solid #ddd; background:#fff;")
        row2.addWidget(self.currentCatIcon, 0)

        # Breadcrumb (Zeile 2, Spalte 2): Textpfad oder Bildpfad (je nach Einstellung)
        self.breadcrumbStack = QtWidgets.QStackedWidget()

        # Textansicht: klickbarer Textpfad
        self.breadcrumbText = QtWidgets.QLabel("–")
        self.breadcrumbText.setWordWrap(True)
        self.breadcrumbText.setTextFormat(QtCore.Qt.RichText)
        self.breadcrumbText.setTextInteractionFlags(QtCore.Qt.TextBrowserInteraction)
        self.breadcrumbText.setOpenExternalLinks(False)
        try:
            self.breadcrumbText.linkActivated.connect(self.on_breadcrumb_link)
        except Exception:
            pass
        self.breadcrumbText.setStyleSheet("font-weight:600; padding:4px;")
        self.breadcrumbStack.addWidget(self.breadcrumbText)

        # Bildnavigation: Icons nebeneinander (horizontal scroll)
        self.breadcrumbIconScroll = QtWidgets.QScrollArea()
        self.breadcrumbIconScroll.setWidgetResizable(True)
        self.breadcrumbIconScroll.setFrameShape(QtWidgets.QFrame.NoFrame)
        self.breadcrumbIconScroll.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
        self.breadcrumbIconScroll.setVerticalScrollBarPolicy(QtCore.Qt.ScrollBarAlwaysOff)

        self.breadcrumbIconBar = QtWidgets.QWidget()
        self.breadcrumbIconLayout = QtWidgets.QHBoxLayout(self.breadcrumbIconBar)
        self.breadcrumbIconLayout.setContentsMargins(4, 2, 4, 2)
        self.breadcrumbIconLayout.setSpacing(5)
        self.breadcrumbIconLayout.addStretch(1)
        self.breadcrumbIconScroll.setWidget(self.breadcrumbIconBar)
        self.breadcrumbStack.addWidget(self.breadcrumbIconScroll)

        # Kompatibilität: alter Name bleibt bestehen
        self.currentCatPath = self.breadcrumbText

        row2.addWidget(self.breadcrumbStack, 1)

        self.rows_split.addWidget(row2_wrap)

        # Kompatibilität zu bestehenden Funktionen (V3.x): Alias-Namen
        self.navIcon = self.currentCatIcon
        self.navText = self.breadcrumbText
        # interner Kategorie-Baum (nicht sichtbar, wird für CRUD/Mapping genutzt)
        self.tree = QtWidgets.QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.hide()

        # Zeile 3: 3 Spalten (Navigation / Assets / Formulare)
        self.main_split = QtWidgets.QSplitter(QtCore.Qt.Horizontal)
        main_split = self.main_split
        self.rows_split.addWidget(main_split)


        # Splitter Setup: Zeile 2 (Breadcrumb) in Höhe anpassbar
        try:
            self.rows_split.setHandleWidth(6)
            self.rows_split.setStretchFactor(0, 0)  # Zeile 1
            self.rows_split.setStretchFactor(1, 0)  # Zeile 2
            self.rows_split.setStretchFactor(2, 1)  # Inhalt
            self.rows_split.setCollapsible(0, False)
            self.rows_split.setCollapsible(1, False)
        except Exception:
            pass

        # Splitter-Persistenz (merkt sich Größen)
        try:
            self.rows_split.splitterMoved.connect(lambda *_: self._queue_save_splitter_sizes())
            self.main_split.splitterMoved.connect(lambda *_: self._queue_save_splitter_sizes())
        except Exception:
            pass


        # Spalte 1: Bildkatalog Navigation (vertikal, Scroll)
        nav_wrap = QtWidgets.QWidget()
        nav_l = QtWidgets.QVBoxLayout(nav_wrap)
        nav_l.setContentsMargins(0, 0, 0, 0)
        nav_l.setSpacing(6)

        self.navCats = QtWidgets.QListWidget()
        self.navCats.setStyleSheet('QScrollBar:vertical{width:14px;}')
        self.navCats.setVerticalScrollMode(QtWidgets.QAbstractItemView.ScrollPerPixel)
        try:
            self.navCats.setWrapping(False)  # niemals reflow/horizontal umbrechen
            self.navCats.setFlow(QtWidgets.QListView.TopToBottom)
            self.navCats.setResizeMode(QtWidgets.QListView.Fixed)
            self.navCats.setViewMode(QtWidgets.QListView.IconMode if getattr(self, "image_mode", True) else QtWidgets.QListView.ListMode)
        except Exception:
            pass
        self.navCats.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        # Context menu (Kategorie): ensure right-click works reliably in FreeCAD
        try:
            self.navCats.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        except Exception:
            pass
        try:
            self.navCats.customContextMenuRequested.connect(self.on_nav_context_menu)
        except Exception:
            pass
        try:
            self.navCats.viewport().setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
            self.navCats.viewport().customContextMenuRequested.connect(self.on_nav_context_menu)
        except Exception:
            pass
        # Block navigation handler on RIGHT mouse press (otherwise itemPressed can navigate before menu appears)
        try:
            self._nav_rc_filter = _RightClickBlocker(self, flag_attr="_nav_block_click", clear_ms=350)
            self.navCats.viewport().installEventFilter(self._nav_rc_filter)
        except Exception:
            pass
        try:
            # Enable hover handling (will not block events)
            self.navCats.viewport().installEventFilter(self)
        except Exception:
            pass
        # Robust nav signals: itemPressed fires even when item already selected; itemClicked is kept but debounced in handler
        self.navCats.itemPressed.connect(self.on_nav_item_click)
        self.navCats.itemClicked.connect(self.on_nav_item_click)
        self.navCats.itemSelectionChanged.connect(self.on_nav_selection_changed)
        nav_l.addWidget(self.navCats, 1)
        main_split.addWidget(nav_wrap)

        # Spalte 2: Assets (vertikal, Scroll)
        assets_wrap = QtWidgets.QWidget()
        assets_l = QtWidgets.QVBoxLayout(assets_wrap)
        assets_l.setContentsMargins(0, 0, 0, 0)
        assets_l.setSpacing(6)

        self.catalogGrid = QtWidgets.QListWidget()
        self.catalogGrid.setStyleSheet('QScrollBar:vertical{width:14px;}')
        self.catalogGrid.setVerticalScrollMode(QtWidgets.QAbstractItemView.ScrollPerPixel)
        self.catalogGrid.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        # Assets sollen immer Bild haben; Text via Hover-Popup, kein reines Text-Tooltip
        try:
            self.catalogGrid.setMouseTracking(True)
        except Exception:
            pass

        # Katalog-Grid: vertikal, Icons gleich groß, kein Umbruch
        try:
            self.catalogGrid.setViewMode(QtWidgets.QListView.IconMode)
            self.catalogGrid.setFlow(QtWidgets.QListView.TopToBottom)
            self.catalogGrid.setWrapping(False)
            self.catalogGrid.setResizeMode(QtWidgets.QListView.Fixed)
            self.catalogGrid.setMovement(QtWidgets.QListView.Static)
            self.catalogGrid.setUniformItemSizes(True)
            self.catalogGrid.setWordWrap(False)
            self.catalogGrid.setIconSize(QtCore.QSize(self.ASSET_ICON, self.ASSET_ICON))
            self.catalogGrid.setGridSize(QtCore.QSize(self.ASSET_ICON + 24, self.ASSET_ICON + 24))
            self.catalogGrid.setSpacing(8)
        except Exception:
            pass
        self.catalogGrid.itemClicked.connect(self.on_catalog_item_click)
        self.catalogGrid.itemDoubleClicked.connect(self.on_catalog_item_doubleclick)
        # Context menu: use viewport to ensure right-click works reliably in FreeCAD
        self.catalogGrid.setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
        try:
            # Connect both: some FreeCAD/Qt builds emit from viewport, others from the widget
            self.catalogGrid.viewport().setContextMenuPolicy(QtCore.Qt.CustomContextMenu)
            self.catalogGrid.viewport().customContextMenuRequested.connect(self.on_catalog_context_menu)
        except Exception:
            pass
        try:
            self.catalogGrid.customContextMenuRequested.connect(self.on_catalog_context_menu)
        except Exception:
            pass
        try:
            # Enable rich hover popup (image + text)
            self.catalogGrid.viewport().installEventFilter(self)
        except Exception:
            pass
        # Hover popup instance (Asset MouseOver)
        try:
            self._assetHover = AssetHoverPopup(None)
            # apply prefs if already loaded
            try:
                self._assetHover.set_text_font_pt(int(getattr(self, "ASSET_HOVER_FONT_PT", 10) or 10))
                self._assetHover.set_show_text(bool(getattr(self, "ASSET_HOVER_SHOW_TEXT", True)))
            except Exception:
                pass
        except Exception:
            self._assetHover = None

        assets_l.addWidget(self.catalogGrid, 1)
        main_split.addWidget(assets_wrap)

        # Spalte 3: Formulare/Tabs
        self.tabs = QtWidgets.QTabWidget()
        main_split.addWidget(self.tabs)
        try:
            self.tabs.setMaximumWidth(520)
        except Exception:
            pass

        # --- Tabs: Vorschau / Stammdaten / PropertySets / Dateien / Projekt ---
        # Vorschau (deaktiviert – Platzhalter für spätere Funktionen)
        self.previewTab = QtWidgets.QWidget()
        _pvL = QtWidgets.QVBoxLayout(self.previewTab)
        try:
            _pvL.setContentsMargins(8, 8, 8, 8)
        except Exception:
            pass
        _lbl = QtWidgets.QLabel("Vorschau ist momentan deaktiviert.\nDieser Tab wird später für neue Funktionen verwendet.")
        _lbl.setWordWrap(True)
        _pvL.addWidget(_lbl)
        _pvL.addStretch(1)
        self.tabs.addTab(self.previewTab, "Vorschau")

        # Preview Engine (unsichtbar) für Thumbnail-Render usw.
        self.preview = PreviewManager()
        try:
            self.preview.hide()
        except Exception:
            pass

        # Stammdaten
        self.metaTab = QtWidgets.QWidget()
        metaL = QtWidgets.QFormLayout(self.metaTab)

        self.edName = QtWidgets.QLineEdit()
        self.edArticle = QtWidgets.QLineEdit()
        self.edManu = QtWidgets.QLineEdit()
        self.edUnit = QtWidgets.QLineEdit()

        self.edPurchase = QtWidgets.QDoubleSpinBox(); self.edPurchase.setMaximum(1e9); self.edPurchase.setDecimals(2)
        self.edSell = QtWidgets.QDoubleSpinBox(); self.edSell.setMaximum(1e9); self.edSell.setDecimals(2)
        self.edFactor = QtWidgets.QDoubleSpinBox(); self.edFactor.setMaximum(1e6); self.edFactor.setDecimals(4)
        self.edTime = QtWidgets.QSpinBox(); self.edTime.setMaximum(1000000)

        self.edTags = QtWidgets.QLineEdit()
        self.edDesc = QtWidgets.QPlainTextEdit()

        # Stammdaten-Felder: Breite ~30 Zeichen
        try:
            for _w in [self.edName, self.edArticle, self.edManu, self.edUnit, self.edTags]:
                self._fixed_px_for_chars(_w, 21)
            for _w in [self.edPurchase, self.edSell, self.edFactor, self.edTime]:
                self._fixed_px_for_chars(_w, 21)
            self._fixed_px_for_chars(self.edDesc, 21)
            self.edDesc.setMinimumHeight(90)
            # +3px Feintuning
            for _w in [self.edName, self.edArticle, self.edManu, self.edUnit, self.edTags, self.edPurchase, self.edSell, self.edFactor, self.edTime]:
                try:
                    _w.setFixedWidth(int(_w.width()) + 3)
                except Exception:
                    pass
            try:
                self.edDesc.setFixedWidth(int(self.edDesc.width()) + 3)
            except Exception:
                pass

            # Beschreibung: Rahmen sichtbar
            try:
                self.edDesc.setFrameShape(QtWidgets.QFrame.StyledPanel)
                self.edDesc.setFrameShadow(QtWidgets.QFrame.Sunken)
                self.edDesc.setLineWidth(1)
            except Exception:
                try:
                    self.edDesc.setStyleSheet("QPlainTextEdit{border:1px solid palette(dark);}")
                except Exception:
                    pass

        except Exception:
            pass

        metaL.addRow("Name", self.edName)
        metaL.addRow("Artikel-Nr", self.edArticle)
        metaL.addRow("Hersteller", self.edManu)
        metaL.addRow("Einheit", self.edUnit)
        metaL.addRow("EK netto", self.edPurchase)
        metaL.addRow("VK netto", self.edSell)
        metaL.addRow("Faktor", self.edFactor)
        metaL.addRow("Zeit (min)", self.edTime)
        metaL.addRow("Tags", self.edTags)
        metaL.addRow("Beschreibung", self.edDesc)

        btnRow = QtWidgets.QHBoxLayout()
        self.btnSave = QtWidgets.QPushButton("Speichern")
        self.btnDelete = QtWidgets.QPushButton("Löschen")
        btnRow.addWidget(self.btnSave)
        btnRow.addWidget(self.btnDelete)
        btnRow.addStretch(1)
        metaL.addRow(btnRow)

        self.btnSave.clicked.connect(self.on_save_asset)
        self.btnDelete.clicked.connect(self.on_delete_asset)

        self.tabs.addTab(self.metaTab, "Stammdaten")

        # PropertySets
        self.psetTab = QtWidgets.QWidget()
        psL = QtWidgets.QVBoxLayout(self.psetTab)
        # Layout kompakt halten (kein großer linker Rand)
        try:
            psL.setContentsMargins(0, 12, 0, 0)
            psL.setSpacing(6)
        except Exception:
            pass

        # --- Top row: Pset Auswahl + Buttons ---
        topWrap = QtWidgets.QWidget()
        try:
            topWrap.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        except Exception:
            pass
        topP = QtWidgets.QVBoxLayout(topWrap)
        try:
            topP.setContentsMargins(0, 0, 0, 0)
            topP.setSpacing(3)  # eng (User Wunsch: 3px)
        except Exception:
            pass

        self.cbPset = QtWidgets.QComboBox()
        # Pset Dropdown: kompakt, aber NICHT zu knapp (Pfeil/Style Padding)
        try:
            self.cbPset.setSizeAdjustPolicy(QtWidgets.QComboBox.AdjustToContents)
        except Exception:
            pass
        try:
            self.cbPset.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Preferred)
        except Exception:
            pass
        try:
            fm = self.cbPset.fontMetrics()
            # Dropdown kompakt halten (User: ~50% schmaler), Text wird bei Bedarf mit … gekürzt
            base_chars = 9
            w = int(fm.horizontalAdvance('X' * base_chars)) + 42  # Pfeil/Insets/Padding
            w = max(w, int(fm.horizontalAdvance('X' * 8)) + 42)
            self.cbPset.setFixedWidth(w)
        except Exception:
            pass

        # Lange Texte im Dropdown mit … kürzen (statt Dropdown breiter zu machen)
        try:
            self.cbPset.view().setTextElideMode(QtCore.Qt.ElideRight)
        except Exception:
            pass

        self.btnPsetAdd = QtWidgets.QPushButton("Pset zuweisen")
        self.btnPsetRemove = QtWidgets.QPushButton("Pset entfernen")
        for _b in (self.btnPsetAdd, self.btnPsetRemove):
            try:
                _b.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Preferred)
                _b.setFixedWidth(int(_b.sizeHint().width()) + 4)  # schmaler
            except Exception:
                pass

                # --- Row 1: Dropdown (links), Rest frei ---
        rowP1 = QtWidgets.QHBoxLayout()
        try:
            rowP1.setContentsMargins(0, 0, 0, 0)
            rowP1.setSpacing(3)
        except Exception:
            pass
        rowP1.addWidget(self.cbPset)
        rowP1.addStretch(1)

        # --- Row 2: Buttons unter Dropdown (links) ---
        rowP2 = QtWidgets.QHBoxLayout()
        try:
            rowP2.setContentsMargins(0, 0, 0, 0)
            rowP2.setSpacing(3)  # 3px Abstand zwischen Buttons
        except Exception:
            pass
        rowP2.addWidget(self.btnPsetAdd)
        rowP2.addWidget(self.btnPsetRemove)
        rowP2.addStretch(1)

        topP.addLayout(rowP1)
        topP.addLayout(rowP2)

        # PropertySets sollen volle Tab-Breite nutzen (kein Fixed-Width Sync)
        self._pset_target_width = None

        psL.addWidget(topWrap, 0)

        # --- Tabelle ---
        self.tblPset = QtWidgets.QTableWidget(0, 4)
        self.tblPset.setHorizontalHeaderLabels(["Feld", "Typ", "Einheit", "Wert"])
        # "Typ" Spalte nicht anzeigen; Einheit/Wert auf ~10 Zeichen fixieren
        try:
            self.tblPset.setColumnHidden(1, True)
        except Exception:
            pass
        try:
            hdr = self.tblPset.horizontalHeader()
            try:
                hdr.setStretchLastSection(False)
            except Exception:
                pass
            try:
                hdr.setSectionResizeMode(0, QtWidgets.QHeaderView.ResizeToContents)  # kompakt, kein Stretch-Gap
                hdr.setSectionResizeMode(1, QtWidgets.QHeaderView.Fixed)
                hdr.setSectionResizeMode(2, QtWidgets.QHeaderView.Fixed)
                hdr.setSectionResizeMode(3, QtWidgets.QHeaderView.Fixed)
            except Exception:
                pass
            fm = self.tblPset.fontMetrics()
            w10 = int(fm.horizontalAdvance('X' * 10)) + 18
            self.tblPset.setColumnWidth(2, w10)  # Einheit
            self.tblPset.setColumnWidth(3, w10)  # Wert
            try:
                self.tblPset.setHorizontalScrollBarPolicy(QtCore.Qt.ScrollBarAsNeeded)
            except Exception:
                pass
        except Exception:
            pass

        self.tblPset.horizontalHeader().setStretchLastSection(False)
        self.tblPset.setEditTriggers(QtWidgets.QAbstractItemView.AllEditTriggers)
        psL.addWidget(self.tblPset, 1)

        # --- Save row ---
        botWrap = QtWidgets.QWidget()
        try:
            botWrap.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Fixed)
        except Exception:
            pass
        btnP = QtWidgets.QHBoxLayout(botWrap)
        try:
            btnP.setContentsMargins(0, 0, 0, 0)
            btnP.setSpacing(6)
        except Exception:
            pass
        self.btnPsetSave = QtWidgets.QPushButton("Pset-Werte speichern")
        btnP.addWidget(self.btnPsetSave)
        btnP.addStretch(1)
        psL.addWidget(botWrap, 0)

        self.btnPsetAdd.clicked.connect(self.on_pset_assign)
        self.btnPsetRemove.clicked.connect(self.on_pset_unassign)
        self.btnPsetSave.clicked.connect(self.on_pset_save_values)
        self.cbPset.currentIndexChanged.connect(self.on_pset_selected)

        self.tabs.addTab(self.psetTab, "PropertySets")

# Dateien
        self.filesTab = QtWidgets.QWidget()
        fL = QtWidgets.QHBoxLayout(self.filesTab)
        # Top padding (damit Buttons optisch als Buttons erkennbar sind)
        try:
            fL.setContentsMargins(0, 12, 0, 0)
            fL.setSpacing(8)
        except Exception:
            pass

        self.filesList = QtWidgets.QListWidget()
        try:
            self.filesList.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        except Exception:
            pass
        fL.addWidget(self.filesList, 1)

        # Buttons-Spalte (links an der List-Spalte, rechts mit Spacer, keine fixe Breite)
        fBtnsWrap = QtWidgets.QWidget()
        fBtns = QtWidgets.QVBoxLayout(fBtnsWrap)
        try:
            fBtns.setContentsMargins(0, 0, 0, 0)
            fBtns.setSpacing(6)
        except Exception:
            pass

        self.openBtn = QtWidgets.QPushButton("Open FCStd")
        self.importBtn = QtWidgets.QPushButton("Import")
        self.refreshBtn = QtWidgets.QPushButton("Refresh")
        self.thumbBtn = QtWidgets.QPushButton("Thumb")
        self.uploadBtn = QtWidgets.QPushButton("Upload…")

        self.openBtn.clicked.connect(self.on_open_fcstd)
        self.importBtn.clicked.connect(self.on_import_selected)
        self.refreshBtn.clicked.connect(self.on_refresh_files)
        self.thumbBtn.clicked.connect(self.on_generate_thumb)
        self.uploadBtn.clicked.connect(self.on_upload)

        fBtns.addWidget(self.openBtn)
        fBtns.addWidget(self.importBtn)
        fBtns.addWidget(self.refreshBtn)
        fBtns.addWidget(self.thumbBtn)
        fBtns.addWidget(self.uploadBtn)
        fBtns.addStretch(1)
        fL.addWidget(fBtnsWrap, 0)

        # Spacer rechts: reduziert List-Breite ~50% und rückt Buttons nach links
        fL.addStretch(1)

        self.tabs.addTab(self.filesTab, "Dateien")

        # Projekt
        self.projectTab = QtWidgets.QWidget()
        pL = QtWidgets.QVBoxLayout(self.projectTab)

        form = QtWidgets.QFormLayout()
        self.edProjectNo = QtWidgets.QLineEdit()
        self.edProjectName = QtWidgets.QLineEdit()
        self.edCustomer = QtWidgets.QLineEdit()
        self.edAddress = QtWidgets.QLineEdit()
        self.edContact = QtWidgets.QLineEdit()
        self.edEmail = QtWidgets.QLineEdit()
        self.edPhone = QtWidgets.QLineEdit()
        self.cbCurrency = QtWidgets.QComboBox()
        self.cbCurrency.addItems(["CHF", "EUR", "USD"])
        self.cbStatus = QtWidgets.QComboBox()
        self.cbStatus.addItems(["draft", "offer", "ordered", "done"])
        self.edProjectDesc = QtWidgets.QPlainTextEdit()
        self.edNotes = QtWidgets.QPlainTextEdit()

        # Projekt-Felder: gleiche Breite wie Stammdaten (~21 Zeichen + 3px)
        try:
            _proj_fields = [self.edProjectNo, self.edProjectName, self.edCustomer, self.edAddress,
                            self.edContact, self.edEmail, self.edPhone]
            for _w in _proj_fields:
                self._fixed_px_for_chars(_w, 21)
                try:
                    _w.setFixedWidth(int(_w.width()) + 3)
                except Exception:
                    pass
            for _w in [self.cbCurrency, self.cbStatus]:
                self._fixed_px_for_chars(_w, 21)
                try:
                    _w.setFixedWidth(int(_w.width()) + 3)
                except Exception:
                    pass
            for _w in [self.edProjectDesc, self.edNotes]:
                self._fixed_px_for_chars(_w, 21)
                try:
                    _w.setFixedWidth(int(_w.width()) + 3)
                except Exception:
                    pass
            try:
                self.edProjectDesc.setMinimumHeight(70)
                self.edNotes.setMinimumHeight(70)
            except Exception:
                pass
        except Exception:
            pass

        form.addRow("Projekt-Nr", self.edProjectNo)
        form.addRow("Name", self.edProjectName)
        form.addRow("Kunde", self.edCustomer)
        form.addRow("Adresse", self.edAddress)
        form.addRow("Kontakt", self.edContact)
        form.addRow("E-Mail", self.edEmail)
        form.addRow("Telefon", self.edPhone)
        form.addRow("Währung", self.cbCurrency)
        form.addRow("Status", self.cbStatus)
        form.addRow("Beschreibung", self.edProjectDesc)
        form.addRow("Notizen", self.edNotes)
        pL.addLayout(form)

        # --- Projekt Buttons ---
        self.btnProjectSave = QtWidgets.QPushButton("Speichern")
        self.btnProjectNew = QtWidgets.QPushButton("Neu…")
        self.btnProjectOpen = QtWidgets.QPushButton("Öffnen…")
        self.btnProjectMat = QtWidgets.QPushButton("Materialliste")

        # Buttons: Breite gemäss Text
        for _b in (self.btnProjectSave, self.btnProjectNew, self.btnProjectOpen, self.btnProjectMat):
            try:
                _b.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Preferred)
                _b.setFixedWidth(int(_b.sizeHint().width()) + 8)
            except Exception:
                pass
        self.btnProjectSave.clicked.connect(self.on_project_save)
        self.btnProjectNew.clicked.connect(self.on_project_new)
        self.btnProjectOpen.clicked.connect(self.on_project_open)
        self.btnProjectMat.clicked.connect(self.on_project_materiallist)

        # Layout: Zeile 1 -> Speichern / Neu / Öffnen, Zeile 2 -> Materialliste (unter Speichern)
        _btnWrap = QtWidgets.QWidget()
        _btnV = QtWidgets.QVBoxLayout(_btnWrap)
        try:
            _btnV.setContentsMargins(0, 0, 0, 0)
            _btnV.setSpacing(2)
        except Exception:
            pass

        btns_top = QtWidgets.QHBoxLayout()
        try:
            btns_top.setContentsMargins(0, 0, 0, 0)
            btns_top.setSpacing(2)
        except Exception:
            pass
        btns_top.addWidget(self.btnProjectSave)
        btns_top.addWidget(self.btnProjectNew)
        btns_top.addWidget(self.btnProjectOpen)
        btns_top.addStretch(1)

        btns_bottom = QtWidgets.QHBoxLayout()
        try:
            btns_bottom.setContentsMargins(0, 0, 0, 0)
            btns_bottom.setSpacing(2)
        except Exception:
            pass
        btns_bottom.addWidget(self.btnProjectMat)
        btns_bottom.addStretch(1)

        _btnV.addLayout(btns_top)
        _btnV.addLayout(btns_bottom)
        pL.addWidget(_btnWrap)

        self.projectItems = QtWidgets.QTableWidget(0, 6)
        self.projectItems.setHorizontalHeaderLabels(["Pos", "Asset", "Titel", "Menge", "Einheit", "Bemerkung"])
        self.projectItems.horizontalHeader().setStretchLastSection(True)
        self.projectItems.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
                # projectItems table is shown in separate 'Materialliste' window
        self.projectItems.hide()

        self.tabs.addTab(self.projectTab, "Projekt")

        # Splitter Breiten
        main_split.setStretchFactor(0, 3)   # Navigation
        main_split.setStretchFactor(1, 5)   # Assets
        main_split.setStretchFactor(2, 3)   # Formulare

        # Status
        self.status = QtWidgets.QLabel("")
        self.status.setStyleSheet("color:#666; padding:4px;")
        root_layout.addWidget(self.status)
        # Katalog-Grid Signale
        self.catalogGrid.itemDoubleClicked.connect(self.on_catalog_asset_doubleclick)
        self.catalogGrid.itemClicked.connect(self.on_catalog_asset_click)

        # Default Splitter Größen (nur wenn noch nichts gespeichert)
        try:
            if hasattr(self, "_param") and self._param and not self._param.GetString("RowSplitterSizes", ""):
                # Zeile1: Toolbars, Zeile2: Breadcrumb (ca. 64px), Rest: Inhalt
                self.rows_split.setSizes([max(32, top_wrap.sizeHint().height()+4), 72, 600])
            if hasattr(self, "_param") and self._param and not self._param.GetString("ColSplitterSizes", ""):
                self.main_split.setSizes([260, 520, 320])
        except Exception:
            pass

        # gespeicherte Größen wiederherstellen
        self._restore_splitter_sizes()

        # Toolbar-Zeile fixieren (damit sie nicht versehentlich riesig wird)
        try:
            top_wrap.setMaximumHeight(top_wrap.sizeHint().height()+6)
        except Exception:
            pass

        # Bildgrössen aus Preferences anwenden
        try:
            self.apply_image_sizes(refresh=False)
        except Exception:
            pass

        self.set_connected(False)
        self.set_status("Bereit. Bitte 'DB Einstellungen…' prüfen und dann 'Verbinden & Laden'.")

    # ---------- basic helpers ----------
    def set_status(self, msg: str):
        self.status.setText(msg)

    def set_connected(self, ok: bool):
        self.connected = ok
        self.tree.setEnabled(ok)
        self.btnMenuSettings.setEnabled(True)
        self.btnMenuSettings.setEnabled(True)
        self.searchEdit.setEnabled(ok)
        self.btnSearch.setEnabled(ok)
        self.btnMenuView.setEnabled(True)
        self.tabs.setEnabled(ok)

    def _update_mode_button_text(self):
        try:
            self.btnMode.setText("Bildmodus" if self.image_mode else "Textmodus")
        except Exception:
            pass

    def on_mode_changed(self, _idx:int):
        # legacy (modeCombo removed in V2.6)
        checked = bool(getattr(self, 'image_mode', True))
        self.on_toggle_mode(checked)

    def on_toggle_mode(self, checked: bool):
        # checked=True => Bildmodus
        self.image_mode = bool(checked)
        try:
            self._param.SetBool("ImageMode", self.image_mode)
        except Exception:
            pass
        # apply and reload
        self.apply_nav_mode()
        self.on_reload_tree()


    # -------------------------
    # Visual Navigation (Left Grid)
    # -------------------------
    def _build_category_index(self, cats):
        self._cats_by_parent = {}
        self._cat_by_id = {}
        self._cat_parent = {}
        for c in cats:
            cid = int(c["id"])
            self._cat_by_id[cid] = c
            self._cat_parent[cid] = c.get("parent_id")
            self._cats_by_parent.setdefault(c["parent_id"], []).append(c)
        for pid, lst in self._cats_by_parent.items():
            lst.sort(key=lambda x: (x.get("sort", 0), (x.get("name") or "").lower()))

    def _path_to_root(self, cid):
        """Return full category path root->cid using parent pointers."""
        try:
            cid = int(cid) if cid is not None else None
        except Exception:
            cid = None
        if cid is None:
            return []
        path = []
        seen = set()
        while cid is not None and cid not in seen:
            seen.add(cid)
            path.append(cid)
            try:
                pid = self._cat_parent.get(cid)
            except Exception:
                pid = None
            try:
                cid = int(pid) if pid is not None else None
            except Exception:
                cid = None
            if cid in (0, "0", ""):
                cid = None
        path.reverse()
        return path

    def _render_breadcrumb_text(self, path_ids):
        """Textansicht: klickbarer Textpfad (Root > Sub)."""
        if hasattr(self, "breadcrumbText") and self.breadcrumbText is not None:
            try:
                parts = []
                for cid in path_ids:
                    c = self._cat_by_id.get(int(cid))
                    nm = (c.get("name") if c else "") or ""
                    nm = nm.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                    parts.append(f'<a href="cat:{int(cid)}" style="text-decoration:none;">{nm}</a>')
                self.breadcrumbText.setText(" &nbsp;&gt;&nbsp; ".join(parts) if parts else "–")
                return
            except Exception:
                pass
        # fallback: legacy label
        try:
            self.navText.setText("  >  ".join([(self._cat_by_id.get(int(cid)) or {}).get("name") or "" for cid in path_ids]) or "–")
        except Exception:
            pass

    def _clear_layout(self, lay):
        try:
            while lay.count():
                it = lay.takeAt(0)
                w = it.widget()
                if w is not None:
                    w.deleteLater()
        except Exception:
            pass

    def _render_breadcrumb_icons(self, path_ids):
        """Bildnavigation: Icons nebeneinander, klickbar."""
        if not hasattr(self, "breadcrumbIconLayout") or self.breadcrumbIconLayout is None:
            return
        lay = self.breadcrumbIconLayout
        self._clear_layout(lay)

        for i, cid in enumerate(path_ids):
            cid = int(cid)
            c = self._cat_by_id.get(cid)
            nm = (c.get("name") if c else "") or ""

            btn = QtWidgets.QToolButton()
            btn.setAutoRaise(True)
            btn.setToolTip(nm)
            btn.setCursor(QtGui.QCursor(QtCore.Qt.PointingHandCursor))
            btn.setIconSize(QtCore.QSize(int(getattr(self,'ROW2_COL2_ICON',64)), int(getattr(self,'ROW2_COL2_ICON',64))))
            btn.setFixedSize(int(getattr(self,'ROW2_COL2_ICON',64)), int(getattr(self,'ROW2_COL2_ICON',64)))
            btn.setStyleSheet("QToolButton{padding:0px; margin:0px; border:none;}")
            try:
                ic = qicon_from_category(cid, nm, int(getattr(self,'ROW2_COL2_ICON',64)))
                if ic is not None:
                    btn.setIcon(ic)
            except Exception:
                pass
            btn.clicked.connect(lambda _=False, _cid=cid: self.navigate_to_category(_cid))
            lay.addWidget(btn)

        lay.addStretch(1)

    def on_breadcrumb_link(self, link):
        """Handler für Klick in Textpfad."""
        try:
            if not link:
                return
            if isinstance(link, bytes):
                link = link.decode("utf-8", "ignore")
            if str(link).startswith("cat:"):
                cid = int(str(link).split(":", 1)[1])
                self.navigate_to_category(cid)
        except Exception:
            pass

    def _nav_set_header(self):
        """Update header row 2 (icon + breadcrumb) based on current selection and mode."""
        cid = None
        try:
            cid = getattr(self, "selected_category_id", None)
        except Exception:
            cid = None
        if cid is None and getattr(self, "nav_stack", None):
            try:
                cid = int(self.nav_stack[-1])
            except Exception:
                cid = None

        path_ids = self._path_to_root(cid) if cid is not None else []
        try:
            self.nav_stack = path_ids[:]
        except Exception:
            pass

        try:
            if hasattr(self, "breadcrumbStack") and self.breadcrumbStack is not None:
                self.breadcrumbStack.setCurrentIndex(1 if getattr(self, "image_mode", True) else 0)
        except Exception:
            pass

        if getattr(self, "image_mode", True):
            self._render_breadcrumb_icons(path_ids)
        else:
            self._render_breadcrumb_text(path_ids)

        # icon = current category
        try:
            if not path_ids:
                self.navIcon.clear()
                return
            cur = int(path_ids[-1])
            c = self._cat_by_id.get(cur)
            nm = (c.get("name") if c else "") or ""
            ic = qicon_from_category(cur, nm, int(getattr(self,'ROW2_COL1_ICON',64)))
            if ic is not None:
                self.navIcon.setPixmap(ic.pixmap(int(getattr(self,'ROW2_COL1_ICON',64)), int(getattr(self,'ROW2_COL1_ICON',64))))
            else:
                self.navIcon.clear()
        except Exception:
            try:
                self.navIcon.clear()
            except Exception:
                pass

    def navigate_to_category(self, cid):
        """Central navigation: set selected category, update left list, header + assets."""
        try:
            cid = int(cid)
        except Exception:
            return

        # Always clear assets immediately to avoid stale display
        try:
            if hasattr(self, "catalogGrid") and self.catalogGrid is not None:
                self.catalogGrid.clear()
        except Exception:
            pass
        try:
            if hasattr(self, "assetTable") and self.assetTable is not None:
                self.assetTable.setRowCount(0)
                self.assetTable.clearContents()
        except Exception:
            pass

        try:
            self.selected_category_id = cid
        except Exception:
            pass

        try:
            self.nav_stack = self._path_to_root(cid)
        except Exception:
            self.nav_stack = [cid]

        try:
            self.nav_show_level(cid)
        except Exception:
            pass
        try:
            self._nav_set_header()
        except Exception:
            pass

        try:
            self.load_catalog_grid(cid)
        except Exception:
            pass
        try:
            if "_reload_assets_for_selected_category" in globals():
                _reload_assets_for_selected_category(self)
            elif hasattr(self, "_reload_assets_for_selected_category"):
                self._reload_assets_for_selected_category()
        except Exception:
            pass

    def nav_show_level(self, parent_id):
        # Shows subcategories of parent_id (Assets erscheinen immer rechts in der Asset-Spalte)
        if not hasattr(self, "navCats"):
            return
        try:
            self._nav_building = True
            self.navCats.blockSignals(True)
        except Exception:
            pass
        self.navCats.clear()
        children = self._cats_by_parent.get(parent_id, [])
        for c in children:
            cid = int(c["id"])
            name = c.get("name") or ""
            it = QtWidgets.QListWidgetItem(name if not getattr(self, "image_mode", True) else "")
            it.setData(QtCore.Qt.UserRole, ("cat", cid))
            it.setToolTip(name)
            try:
                it.setIcon(qicon_from_category(cid, name, int(getattr(self,'CAT_NAV_ICON',96))))
            except Exception:
                pass
            self.navCats.addItem(it)
        try:
            # keep no auto-navigation when list is rebuilt
            self.navCats.setCurrentRow(-1)
        except Exception:
            pass
        try:
            self.navCats.blockSignals(False)
            self._nav_building = False
        except Exception:
            pass



    def nav_init(self):
        # Start at root children; do not show "Root"
        try:
            cats = fetch_categories()
            rid = get_root_category_id()
            self.nav_stack = []  # path does not include root
            if rid is not None:
                self.nav_show_level(rid)
            self._nav_set_header()
        except Exception:
            pass

    def on_nav_back(self):
        try:
            if not self.nav_stack:
                # already at top (root children)
                self.nav_init()
                return
            self.nav_stack.pop()
            if not self.nav_stack:
                self.nav_init()
                return
            cid = int(self.nav_stack[-1])
            self.selected_category_id = cid
            self.nav_show_level(cid)
            self._nav_set_header()
            self.load_catalog_grid(cid)
        except Exception:
            pass

    def on_catalog_item_click(self, item):

        # alias: Grid-Click -> gleiche Logik wie Navigation

        return self.on_nav_item_click(item)
        try:
            self.load_catalog_grid()
        except Exception:
            pass
    def on_catalog_item_doubleclick(self, item):
        """Double click: Kategorie = weiter; Asset = Import (wenn Doc offen) sonst Open FCStd."""
        try:
            kind, _id = item.data(QtCore.Qt.UserRole)
        except Exception:
            return
        if kind == 'cat':
            # gleich wie click
            try:
                return self.on_nav_item_click(item)
            except Exception:
                return
        if kind == 'asset':
            try:
                aid = int(_id)
            except Exception:
                return
            try:
                self._select_asset(aid)
            except Exception:
                pass
            try:
                self._load_asset_into_form(aid)
            except Exception:
                pass
            try:
                self.on_refresh_files()
            except Exception:
                pass
            try:
                if App.ActiveDocument:
                    self.on_import_selected()
                else:
                    self.on_open_fcstd()
            except Exception:
                try:
                    self.on_open_fcstd()
                except Exception:
                    pass

    def on_nav_selection_changed(self):
        """Fallback: update when selection changes (some Qt builds miss itemClicked)."""
        try:
            if getattr(self, "_nav_building", False):
                return
            if not hasattr(self, "navCats") or self.navCats is None:
                return
            item = self.navCats.currentItem()
            if item is None:
                return
            # Reuse the same handler
            self.on_nav_item_click(item)
        except Exception:
            pass

    def on_nav_item_click(self, item):
        """Single click in left navigation:
        - Kategorie: Kategorie wechseln + Assets (Spalte 2) neu laden
        - Asset (falls vorhanden): Asset selektieren und Form aktualisieren
        """
        if item is None:
            return
        # Ignore right-click presses (context menu)
        if getattr(self, "_nav_block_click", False):
            return
        try:
            data = item.data(QtCore.Qt.UserRole)
            # expected: ("cat", id) or ("asset", id)
            if not data or not isinstance(data, (tuple, list)) or len(data) < 2:
                return
            kind, _id = data[0], data[1]

            if kind == "cat":
                # Debounce duplicate signals (itemPressed + itemClicked)
                try:
                    cid = int(_id)
                except Exception:
                    return
                try:
                    now = time.time()
                    last_cid, last_t = getattr(self, "_last_nav_emit", (None, 0.0))
                    if last_cid == cid and (now - float(last_t)) < 0.20:
                        return
                    self._last_nav_emit = (cid, now)
                except Exception:
                    pass

                try:
                    self.navigate_to_category(cid)
                except Exception:
                    pass

            elif kind == "asset":
                aid = int(_id)
                try:
                    self._select_asset(aid)
                except Exception:
                    pass
                try:
                    self._load_asset_into_form(aid)
                except Exception:
                    pass
                try:
                    self.on_refresh_files()
                except Exception:
                    pass

        except Exception:
            # keep UI responsive; don't crash macro on click
            pass

    def on_nav_item_doubleclick(self, item):
        try:
            kind, _id = item.data(QtCore.Qt.UserRole)
            if kind == "asset":
                aid = int(_id)
                self._select_asset(aid)
                # default behavior: import best file into project (if any), else open FCStd
                self._import_best_file(aid, target_doc=self._get_project_doc())
            else:
                self.on_nav_item_click(item)
        except Exception as e:
            try:
                self.set_status(f"Import/Open error: {e}")
                App.Console.PrintError(traceback.format_exc() + "\n")
            except Exception:
                pass

    def on_nav_context_menu(self, pos):
        from sgk_library.ui.library_browser.context_menu import on_nav_context_menu
        return on_nav_context_menu(self, pos)

    def on_catalog_context_menu(self, pos):
        from sgk_library.ui.library_browser.context_menu import on_catalog_context_menu
        return on_catalog_context_menu(self, pos)

    def _after_category_db_change(self, target_category_id: int | None = None):
        """After any category DB write: refresh JSON cache + rebuild category index/tree + refresh UI."""
        # 1) refresh local json cache (cache_helper)
        try:
            cache_sync(force=True)
        except Exception:
            # fallback: delete cache files to force DB reads
            try:
                if os.path.exists(CACHE_CATEGORIES_PATH):
                    os.remove(CACHE_CATEGORIES_PATH)
                if os.path.exists(CACHE_META_PATH):
                    os.remove(CACHE_META_PATH)
            except Exception:
                pass

        # 2) rebuild internal category index/tree (ensures breadcrumb/nav uses fresh names)
        try:
            self.load_category_tree()
        except Exception:
            # at least refresh the current visual level
            try:
                if self.nav_stack:
                    self.nav_show_level(int(self.nav_stack[-1]))
            except Exception:
                pass

        # 3) navigate/refresh to target category (or keep current)
        try:
            if target_category_id is not None:
                self.navigate_to_category(int(target_category_id))
            else:
                cid = getattr(self, "selected_category_id", None)
                if cid:
                    self.navigate_to_category(int(cid))
                else:
                    rid = None
                    try:
                        rid = get_root_category_id()
                    except Exception:
                        rid = None
                    if rid is not None:
                        self.navigate_to_category(int(rid))
        except Exception:
            # fallback refresh
            try:
                self._nav_set_header()
                self.load_catalog_grid()
            except Exception:
                pass

    def _create_category_dialog(self, parent_id: int | None, title: str = "Neue Kategorie"):
        if not self.connected:
            self.set_status("Nicht verbunden.")
            return None

        dlg = QtWidgets.QDialog(self)
        dlg.setWindowTitle(title)
        lay = QtWidgets.QVBoxLayout(dlg)
        lay.addWidget(QtWidgets.QLabel("Name:"))
        ed = QtWidgets.QLineEdit("")
        lay.addWidget(ed)

        btns = QtWidgets.QHBoxLayout()
        btn_ok = QtWidgets.QPushButton("Erstellen")
        btn_cancel = QtWidgets.QPushButton("Abbrechen")
        btns.addWidget(btn_ok)
        btns.addWidget(btn_cancel)
        btns.addStretch(1)
        lay.addLayout(btns)
        btn_cancel.clicked.connect(dlg.reject)
        btn_ok.clicked.connect(dlg.accept)

        if dlg.exec_() != QtWidgets.QDialog.Accepted:
            return None

        name = ed.text().strip()
        if not name:
            QtWidgets.QMessageBox.warning(self, "Ungültig", "Kategorie-Name darf nicht leer sein.")
            return None

        try:
            new_id = create_category(parent_id, name)
            self.set_status("Kategorie erstellt.")
        except Exception as e:
            self.set_status(self._friendly_db_error(e))
            return None

        # refresh everything and jump into the new category
        self._after_category_db_change(int(new_id))
        return int(new_id)
    def _get_categories_list(self):
        try:
            if cache_enabled():
                cats = cache_get_categories() or []
                if cats:
                    return cats
        except Exception:
            pass
        try:
            return fetch_categories_from_db()
        except Exception:
            return []

    def _get_category_by_id(self, category_id: int):
        cid = int(category_id)
        for c in self._get_categories_list():
            try:
                if int(c.get("id")) == cid:
                    return c
            except Exception:
                continue
        return None

    def _get_category_subtree_ids(self, root_id: int):
        cid = int(root_id)
        cats = self._get_categories_list()
        children = {}
        for c in cats:
            try:
                pid = c.get("parent_id")
                pid = int(pid) if pid is not None else None
                children.setdefault(pid, []).append(int(c.get("id")))
            except Exception:
                continue
        out = []
        stack = [cid]
        seen = set()
        while stack:
            x = stack.pop()
            if x in seen:
                continue
            seen.add(x)
            out.append(x)
            for ch in children.get(x, []):
                if ch not in seen:
                    stack.append(ch)
        return out

    def _subtree_pretty_list(self, root_id: int):
        """Return list of strings for confirmation dialog (tree-like)."""
        cid = int(root_id)
        cats = self._get_categories_list()
        by_id = {}
        children = {}
        for c in cats:
            try:
                i = int(c.get("id"))
                by_id[i] = c
                pid = c.get("parent_id")
                pid = int(pid) if pid is not None else None
                children.setdefault(pid, []).append(i)
            except Exception:
                continue
        for pid, lst in list(children.items()):
            def _k(i):
                cc = by_id.get(i, {})
                return (int(cc.get("sort") or 0), str(cc.get("name") or "").lower())
            lst.sort(key=_k)

        lines = []
        def walk(n, depth=0):
            c = by_id.get(n, {})
            name = str(c.get("name") or f"ID {n}")
            lines.append("  " * depth + f"• {name} (ID {n})")
            for ch in children.get(n, []):
                walk(ch, depth+1)
        walk(cid, 0)
        return lines

    def _edit_category(self, category_id: int):
        if not self.connected:
            self.set_status("Nicht verbunden.")
            return
        cid = int(category_id)
        c = self._get_category_by_id(cid) or {}
        current = str(c.get("name") or "").strip()

        dlg = QtWidgets.QDialog(self)
        dlg.setWindowTitle("Kategorie umbenennen")
        lay = QtWidgets.QVBoxLayout(dlg)
        lay.addWidget(QtWidgets.QLabel("Neuer Name:"))
        ed = QtWidgets.QLineEdit(current)
        ed.selectAll()
        lay.addWidget(ed)
        btns = QtWidgets.QHBoxLayout()
        btn_save = QtWidgets.QPushButton("Speichern")
        btn_cancel = QtWidgets.QPushButton("Abbrechen")
        btns.addWidget(btn_save)
        btns.addWidget(btn_cancel)
        btns.addStretch(1)
        lay.addLayout(btns)
        btn_cancel.clicked.connect(dlg.reject)
        btn_save.clicked.connect(dlg.accept)

        if dlg.exec_() != QtWidgets.QDialog.Accepted:
            return
        new_name = ed.text().strip()
        if not new_name:
            QtWidgets.QMessageBox.warning(self, "Ungültig", "Kategorie-Name darf nicht leer sein.")
            return
        try:
            update_category_name(cid, new_name)
            try:
                cache_sync(force=True)
            except Exception:
                pass
            self.set_status("Kategorie umbenannt.")
        except Exception as e:
            self.set_status(self._friendly_db_error(e))
            return
        # refresh internal caches + UI
        self._after_category_db_change(cid)

    def _edit_category_sort(self, category_id: int):
        if not self.connected:
            self.set_status("Nicht verbunden.")
            return
        cid = int(category_id)
        c = self._get_category_by_id(cid) or {}
        current = int(c.get("sort") or 0)

        dlg = QtWidgets.QDialog(self)
        dlg.setWindowTitle("Kategorie Sortierung")
        lay = QtWidgets.QVBoxLayout(dlg)
        lay.addWidget(QtWidgets.QLabel("Sort-Index (z.B. 100, 200, 300 …):"))
        sp = QtWidgets.QSpinBox()
        sp.setRange(-1000000, 1000000)
        sp.setValue(current)
        lay.addWidget(sp)
        btns = QtWidgets.QHBoxLayout()
        btn_save = QtWidgets.QPushButton("Speichern")
        btn_cancel = QtWidgets.QPushButton("Abbrechen")
        btns.addWidget(btn_save)
        btns.addWidget(btn_cancel)
        btns.addStretch(1)
        lay.addLayout(btns)
        btn_cancel.clicked.connect(dlg.reject)
        btn_save.clicked.connect(dlg.accept)

        if dlg.exec_() != QtWidgets.QDialog.Accepted:
            return

        try:
            update_category_sort(cid, int(sp.value()))
            try:
                cache_sync(force=True)
            except Exception:
                pass
            self.set_status("Sortierung gespeichert.")
        except Exception as e:
            self.set_status(self._friendly_db_error(e))
            return
        self._after_category_db_change()
    def _delete_category_image(self, category_id: int):
        if not self.connected:
            self.set_status("Nicht verbunden.")
            return
        cid = int(category_id)
        try:
            update_category_image(cid, None)
            self.set_status("Kategorie-Bild gelöscht.")
        except Exception as e:
            self.set_status(self._friendly_db_error(e))
            return

        self._after_category_db_change()

    def _replace_category_image(self, category_id: int):
        if not self.connected:
            self.set_status("Nicht verbunden.")
            return
        cid = int(category_id)

        fn, _flt = QtWidgets.QFileDialog.getOpenFileName(
            self,
            "Kategorie-Bild wählen",
            "",
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        if not fn:
            return
        try:
            img = QtGui.QImage(fn)
            if img.isNull():
                raise RuntimeError("Bild konnte nicht geladen werden.")
            target = QtCore.QSize(256, 256)
            img = img.scaled(target, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
            ba = QtCore.QByteArray()
            buf = QtCore.QBuffer(ba)
            buf.open(QtCore.QIODevice.WriteOnly)
            img.save(buf, "PNG")
            update_category_image(cid, bytes(ba))
            self.set_status("Kategorie-Bild gespeichert.")
        except Exception as e:
            self.set_status(self._friendly_db_error(e))
            return

        self._after_category_db_change()

    def _delete_category(self, category_id: int):
        if not self.connected:
            self.set_status("Nicht verbunden.")
            return
        cid = int(category_id)
        subtree = self._get_category_subtree_ids(cid)
        try:
            ac = count_assets_in_category_ids(subtree)
        except Exception as e:
            self.set_status(self._friendly_db_error(e))
            return

        if ac > 0:
            QtWidgets.QMessageBox.warning(
                self,
                "Nicht möglich",
                "Kategorie kann nicht gelöscht werden, weil sie (oder Unterkategorien) Assets enthält."
            )
            return

        lines = self._subtree_pretty_list(cid)
        msg = QtWidgets.QMessageBox(self)
        msg.setWindowTitle("Kategorie löschen")
        msg.setIcon(QtWidgets.QMessageBox.Warning)
        msg.setText("Diese Kategorien werden gelöscht:\n\n" + "\n".join(lines))
        msg.setInformativeText("Dies kann nicht rückgängig gemacht werden.")
        btn_ok = msg.addButton("OK löschen", QtWidgets.QMessageBox.DestructiveRole)
        msg.addButton("Abbrechen", QtWidgets.QMessageBox.RejectRole)
        msg.exec_()
        if msg.clickedButton() != btn_ok:
            return

        parent_id = None
        try:
            c = self._get_category_by_id(cid) or {}
            parent_id = c.get("parent_id")
            parent_id = int(parent_id) if parent_id is not None else None
        except Exception:
            parent_id = None

        try:
            delete_category_ids(list(subtree))
            self.set_status("Kategorie(n) gelöscht.")
        except Exception as e:
            self.set_status(self._friendly_db_error(e))
            return

        # refresh caches + UI; go to parent (or root)
        target = parent_id
        if target is None:
            try:
                target = get_root_category_id()
            except Exception:
                target = None
        self._after_category_db_change(target)

    def apply_nav_mode(self):
        # Apply navigation view mode (Bild/Text) without relying on the old QTreeWidget.
        try:
            self._apply_nav_view_mode()
            self._apply_nav_view_mode()
        except Exception:
            pass

        # Refresh current level view
        try:
            if hasattr(self, "nav_stack") and self.nav_stack:
                cid = int(self.nav_stack[-1])
            else:
                cid = get_root_category_id() or None
            if cid is not None:
                self.selected_category_id = cid
                self.nav_show_level(cid)
                self._nav_set_header()
                try:
                    self.load_catalog_grid()
                except Exception:
                    pass
        except Exception:
            pass

    def _friendly_db_error(self, e: Exception) -> str:
        msg = str(e)
        if "auth_gssapi_client" in msg:
            return (
                "DB Login fehlgeschlagen: Server verlangt Auth-Plugin 'auth_gssapi_client' (GSSAPI/Kerberos).\n"
                "Das kann PyMySQL in FreeCAD auf Windows nicht.\n\n"
                "Lösung (serverseitig): Einen FreeCAD-User anlegen mit kompatiblem Plugin (z.B. mysql_native_password)\n"
                "und diesen User hier im Panel verwenden."
            )
        return "DB Fehler:\n" + msg

    def _get_project_doc(self):
        doc = App.ActiveDocument
        if not doc:
            return None
        # Preview doc nicht als Projekt zählen
        if doc.Name == getattr(PreviewManager, "PREVIEW_DOC_NAME", "__SGK_PREVIEW__"):
            return None
        if doc.Name.startswith("__SGK_PREVIEW__"):
            return None
        return doc

    def _set_tab(self, name: str):
        for i in range(self.tabs.count()):
            if self.tabs.tabText(i) == name:
                self.tabs.setCurrentIndex(i)
                break

    # ---------- settings / connect ----------
    def on_settings(self):
        dlg = DbSettingsDialog(self)
        if dlg.exec_() == QtWidgets.QDialog.Accepted:
            dlg.apply()
            self.set_status("Einstellungen übernommen. Jetzt 'Verbinden & Laden'.")






    def _img_pref_int(self, key: str, default_val: int) -> int:
        try:
            return int(_prefs.GetInt(str(key), int(default_val)))
        except Exception:
            try:
                return int(default_val)
            except Exception:
                return 0


    def _thumb_gen_px(self) -> int:
        try:
            s = int(getattr(self, "THUMB_GEN_SIZE", 0) or 0)
        except Exception:
            s = 0
        if s <= 0:
            try:
                s = int(_prefs.GetInt("ThumbGenSize", 768))
            except Exception:
                s = 768
        try:
            s = max(128, min(2048, int(s)))
        except Exception:
            s = 768
        return int(s)

    def _load_image_size_prefs(self):
        # 3 Fixwerte pro Bereich (Dialog)
        self.CAT_NAV_ICON = self._img_pref_int("CatNavIconSize", 96)
        self.ASSET_ICON = self._img_pref_int("AssetGridIconSize", 192)
        self.ROW2_COL1_ICON = self._img_pref_int("Row2Col1IconSize", 64)
        self.ROW2_COL2_ICON = self._img_pref_int("Row2Col2IconSize", 64)

        # Thumbnail-Generierung (PNG)
        self.THUMB_GEN_SIZE = self._img_pref_int("ThumbGenSize", 768)
        try:
            self.THUMB_GEN_SIZE = max(128, min(2048, int(self.THUMB_GEN_SIZE)))
        except Exception:
            self.THUMB_GEN_SIZE = 768

        # Asset Hover Vorschau
        try:
            self.ASSET_HOVER_ENABLED = bool(_prefs.GetBool("AssetHoverEnabled", True))
        except Exception:
            self.ASSET_HOVER_ENABLED = True
        self.ASSET_HOVER_SIZE = self._img_pref_int("AssetHoverImageSize", 1024)
        try:
            self.ASSET_HOVER_SIZE = max(256, min(2048, int(self.ASSET_HOVER_SIZE)))
        except Exception:
            self.ASSET_HOVER_SIZE = 1024
        try:
            self.ASSET_HOVER_SHOW_TEXT = bool(_prefs.GetBool("AssetHoverShowText", True))
        except Exception:
            self.ASSET_HOVER_SHOW_TEXT = True
        self.ASSET_HOVER_FONT_PT = self._img_pref_int("AssetHoverFontPt", 10)
        try:
            self.ASSET_HOVER_FONT_PT = max(7, min(18, int(self.ASSET_HOVER_FONT_PT)))
        except Exception:
            self.ASSET_HOVER_FONT_PT = 10
        self.ASSET_HOVER_MAX_CHARS = self._img_pref_int("AssetHoverMaxChars", 600)
        try:
            self.ASSET_HOVER_MAX_CHARS = max(80, min(4000, int(self.ASSET_HOVER_MAX_CHARS)))
        except Exception:
            self.ASSET_HOVER_MAX_CHARS = 600

        # Hover Modus (0=Ganzbild, 1=Lupe)
        self.ASSET_HOVER_MODE = self._img_pref_int("AssetHoverMode", 0)
        try:
            self.ASSET_HOVER_MODE = 1 if int(self.ASSET_HOVER_MODE) == 1 else 0
        except Exception:
            self.ASSET_HOVER_MODE = 0

        # Lupe Settings
        self.ASSET_HOVER_LENS_SIZE = self._img_pref_int("AssetHoverLensSize", 320)
        try:
            self.ASSET_HOVER_LENS_SIZE = int(self.ASSET_HOVER_LENS_SIZE)
        except Exception:
            self.ASSET_HOVER_LENS_SIZE = 320
        if self.ASSET_HOVER_LENS_SIZE not in (240, 320, 400):
            try:
                self.ASSET_HOVER_LENS_SIZE = min([240, 320, 400], key=lambda x: abs(int(x) - int(self.ASSET_HOVER_LENS_SIZE)))
            except Exception:
                self.ASSET_HOVER_LENS_SIZE = 320

        self.ASSET_HOVER_LENS_ZOOM = self._img_pref_int("AssetHoverLensZoom", 3)
        try:
            self.ASSET_HOVER_LENS_ZOOM = int(self.ASSET_HOVER_LENS_ZOOM)
        except Exception:
            self.ASSET_HOVER_LENS_ZOOM = 3
        if self.ASSET_HOVER_LENS_ZOOM not in (2, 3, 4):
            try:
                self.ASSET_HOVER_LENS_ZOOM = min([2, 3, 4], key=lambda x: abs(int(x) - int(self.ASSET_HOVER_LENS_ZOOM)))
            except Exception:
                self.ASSET_HOVER_LENS_ZOOM = 3

        # Lupe Quelle (0=Thumbnail, 1=Original Bilddatei)
        self.ASSET_HOVER_LENS_SOURCE = self._img_pref_int("AssetHoverLensSource", 0)
        try:
            self.ASSET_HOVER_LENS_SOURCE = 1 if int(self.ASSET_HOVER_LENS_SOURCE) == 1 else 0
        except Exception:
            self.ASSET_HOVER_LENS_SOURCE = 0


        # legacy alias (used in a few fallbacks)
        try:
            self.CAT_ICON = int(self.CAT_NAV_ICON)
        except Exception:
            pass

    def apply_image_sizes(self, refresh: bool = True):
        """Apply icon/pixmap sizes to UI widgets."""
        try:
            self._load_image_size_prefs()
        except Exception:
            pass

        # Hover Popup Einstellungen anwenden
        try:
            if hasattr(self, "_assetHover") and self._assetHover is not None:
                self._assetHover.set_text_font_pt(int(getattr(self, "ASSET_HOVER_FONT_PT", 10) or 10))
                self._assetHover.set_show_text(bool(getattr(self, "ASSET_HOVER_SHOW_TEXT", True)))
        except Exception:
            pass

        # Row2 / Spalte 1 (current category icon)
        try:
            if hasattr(self, "currentCatIcon") and self.currentCatIcon is not None:
                s = int(getattr(self, "ROW2_COL1_ICON", 64) or 64)
                self.currentCatIcon.setFixedSize(s, s)
        except Exception:
            pass

        # Navigation + Asset Grid sizing depends on mode; reuse existing mode applier
        try:
            self._apply_nav_view_mode()
        except Exception:
            pass

        # Breadcrumb icons sizes
        try:
            self._nav_set_header()
        except Exception:
            pass

        if refresh:
            # redraw current level + assets
            try:
                cid = None
                if hasattr(self, "nav_stack") and self.nav_stack:
                    cid = int(self.nav_stack[-1])
                else:
                    cid = getattr(self, "selected_category_id", None)
                    cid = int(cid) if cid is not None else None
                if cid is None:
                    try:
                        cid = get_root_category_id()
                    except Exception:
                        cid = None
                if cid is not None:
                    try:
                        self.nav_show_level(cid)
                    except Exception:
                        pass
                    try:
                        self.load_catalog_grid(cid)
                    except Exception:
                        pass
            except Exception:
                pass

    def on_image_sizes(self):
        dlg = ImageSizeSettingsDialog(self)
        if dlg.exec_() == QtWidgets.QDialog.Accepted:
            dlg.apply()
            self.apply_image_sizes(refresh=True)
            self.set_status("Bildgrössen übernommen.")

    def _current_category_id_for_upload(self):
        """Return the currently active category (visual nav / tree), without falling back to Root unless needed."""
        # 1) visual navigation sets selected_category_id
        cid = getattr(self, "selected_category_id", None)
        if cid:
            try:
                return int(cid)
            except Exception:
                pass

        # 2) visual navigation stack (last selected)
        st = getattr(self, "nav_stack", None)
        if st and len(st) > 0:
            try:
                return int(st[-1])
            except Exception:
                pass

        # 3) tree selection (classic)
        try:
            it = self.tree.currentItem()
            if it and it.data(0, QtCore.Qt.UserRole) == "cat":
                return int(it.data(0, QtCore.Qt.UserRole + 1))
        except Exception:
            pass

        # 4) fallback root
        try:
            rid = get_root_category_id()
            return int(rid) if rid is not None else None
        except Exception:
            return None
    def on_cache_toggle(self):
        try:
            set_cache_enabled(self.actCacheEnable.isChecked())
            self.set_status("Cache " + ("aktiviert." if cache_enabled() else "deaktiviert."))
        except Exception as e:
            self.set_status("Cache Fehler: %s" % e)

    def on_cache_sync(self):
        if not getattr(self, "connected", False):
            self.set_status("Nicht verbunden.")
            return
        try:
            changed = cache_sync(force=True)
            self.set_status("Cache synchronisiert." if changed else "Cache bereits aktuell.")
            try:
                self.load_category_tree()
                self.nav_init()
                self.load_catalog_grid()
            except Exception:
                pass
        except Exception as e:
            self.set_status("Cache Sync Fehler: %s" % e)
    def on_connect_and_load(self):
        try:
            con = DB.connect()
            con.close()
            self.set_connected(True)
            try:
                cache_sync(force=False)
            except Exception:
                pass
            self.set_status("Verbunden. Lade Daten…")
            try:
                ensure_project_tables()
            except Exception:
                pass
            self._load_psets_dropdown()
            self.on_reload_tree()
            try:
                rid = get_root_category_id()
                if rid is not None:
                    self.nav_show_level(int(rid))
                self._nav_set_header(None)
                try:
                    self.load_catalog_grid()
                except Exception:
                    pass
            except Exception:
                pass
            self.set_status("OK. Daten geladen.")
        except Exception as e:
            self.set_connected(False)
            self.set_status(self._friendly_db_error(e))
    def on_reload_tree(self):
        if not self.connected:
            return
        try:
            self.load_category_tree()
        except Exception as e:
            self.set_status(f"Fehler: {e}")

    def load_category_tree(self):
        self.tree.clear()
        self.category_map = {}

        try:
            cats = fetch_categories()
            self.categories_by_id = {c['id']: c for c in cats}
            try:
                self._build_category_index(cats)
            except Exception:
                pass
            # Assets basic: id, name, category_id
            q = "SELECT id, name, category_id, description FROM asset ORDER BY name"
            with DB.connect().cursor() as cur:
                cur.execute(q)
                assets = cur.fetchall()
        except Exception as e:
            self.set_status(self._friendly_db_error(e))
            return

        # category structure
        self._cat_parent = {}
        by_parent = {}
        by_id = {}
        for c in cats:
            by_id[c["id"]] = c
            try:
                self._cat_parent[int(c["id"])] = c["parent_id"]
            except Exception:
                pass
            by_parent.setdefault(c["parent_id"], []).append(c)

        def add_children(parent_item, parent_id):
            items = sorted(by_parent.get(parent_id, []), key=lambda x: (x["sort"], x["name"].lower()))
            for c in items:
                it = QtWidgets.QTreeWidgetItem([c["name"] if not getattr(self, "image_mode", True) else ""])
                it.setData(0, QtCore.Qt.UserRole, "cat")
                it.setData(0, QtCore.Qt.UserRole + 1, int(c["id"]))
                # Icon: Kategorie-Bild (DB) oder generiertes Text-Icon
                try:
                    if self.image_mode:
                        it.setIcon(0, qicon_from_category(int(c["id"]), c["name"], 256))
                    else:
                        it.setIcon(0, QtGui.QIcon())
                except Exception:
                    pass
                if parent_item is None:
                    self.tree.addTopLevelItem(it)
                else:
                    parent_item.addChild(it)
                self.category_map[int(c["id"])] = it
                add_children(it, c["id"])

        # Root nicht anzeigen: Start ab Root-Kindern
        try:
            rid = get_root_category_id()
        except Exception:
            rid = None
        if rid is not None:
            add_children(None, rid)
        else:
            add_children(None, None)
        self.tree.expandToDepth(1)

        # init visual navigation (Root is not shown)
        try:
            rid = get_root_category_id()
            self.nav_stack = []
            if rid is not None:
                self.nav_show_level(int(rid))
            self._nav_set_header(None)
        except Exception:
            pass

        # filter term
        term = (self.searchEdit.text() or "").strip().lower()

        # if "Unterkategorien berücksichtigen" is off, we still show all assets under their direct category;
        # filter by selecting category in tree will control view (we'll just keep full tree)
        for (aid, aname, cat_id, adesc) in assets:
            if term and term not in (aname or "").lower():
                continue

            cat_id = int(cat_id) if cat_id is not None else None
            parent = self.category_map.get(cat_id)
            if parent is None:
                parent = self.tree.invisibleRootItem()

            node = QtWidgets.QTreeWidgetItem([str(aname)])
            node.setData(0, QtCore.Qt.UserRole, "asset")
            node.setData(0, QtCore.Qt.UserRole + 1, int(aid))
            # Icon: Asset-Thumbnail (wenn vorhanden)
            try:
                ico = qicon_from_thumb(int(aid), 256 if self.image_mode else 48)
                if ico:
                    if self.image_mode and ico:
                        node.setIcon(0, ico)
                    else:
                        node.setIcon(0, QtGui.QIcon())
            except Exception:
                pass
            # Tooltip: ungekürzte Beschreibung (gelber Hintergrund via global stylesheet)
            try:
                if adesc:
                    node.setToolTip(0, str(adesc))
            except Exception:
                pass

            try:
                ic = qicon_from_thumb(int(aid), 256 if self.image_mode else 48)
                if ic:
                    if self.image_mode and ic:
                        node.setIcon(0, ic)
                    else:
                        node.setIcon(0, QtGui.QIcon())
            except Exception:
                pass
            parent.addChild(node)

        # select Root category if exists
        try:
            rid = get_root_category_id()
        except Exception:
            rid = None
        if rid and rid in self.category_map:
            self.tree.blockSignals(True)
            try:
                self.tree.setCurrentItem(self.category_map[rid])
            finally:
                self.tree.blockSignals(False)

    # ---------- selection ----------
    def on_tree_selection_changed(self):
        if not self.connected:
            return
        it = self.tree.currentItem()
        if not it:
            return
        kind = it.data(0, QtCore.Qt.UserRole)
        _id = it.data(0, QtCore.Qt.UserRole + 1)

        # One-click: only select (fill forms / file list). NO auto-preview, NO tab switch.
        if kind == "asset":
            asset_id = int(_id)
            self._select_asset(asset_id, open_tab=None)
        else:
            self.current_asset_id = None
            self.current_files = []
            self.filesList.clear()

    def on_tree_double_clicked(self, it, col):
        if not it or it.data(0, QtCore.Qt.UserRole) != "asset":
            return
        asset_id = int(it.data(0, QtCore.Qt.UserRole + 1))
        self._doubleclick_action(asset_id)

    def _doubleclick_action(self, asset_id: int):
        # Entscheiden: Projekt existiert?
        proj = self._get_project_doc()

        msg = QtWidgets.QMessageBox(self)
        msg.setWindowTitle("Aktion wählen")
        msg.setIcon(QtWidgets.QMessageBox.Question)
        msg.setText("Was möchtest du mit diesem Asset machen?")

        btn_import = None
        if proj is not None:
            btn_import = msg.addButton("In bestehendes Projekt importieren", QtWidgets.QMessageBox.AcceptRole)

        btn_new = msg.addButton("Neues Projekt starten & importieren", QtWidgets.QMessageBox.AcceptRole)
        btn_open = msg.addButton("Nur öffnen (FCStd)", QtWidgets.QMessageBox.ActionRole)
        btn_cancel = msg.addButton("Abbrechen", QtWidgets.QMessageBox.RejectRole)

        msg.exec_()
        clicked = msg.clickedButton()

        if clicked == btn_cancel:
            return

        self._select_asset(asset_id, open_tab="Dateien")

        if btn_import and clicked == btn_import:
            self._import_best_file(asset_id, target_doc=proj)
            return

        if clicked == btn_new:
            newdoc = App.newDocument("Project")
            Gui.ActiveDocument = Gui.getDocument(newdoc.Name)
            self._import_best_file(asset_id, target_doc=newdoc)
            return

        if clicked == btn_open:
            self._open_fcstd_from_asset(asset_id)
            return

    # ---------- context menu ----------
    def on_tree_context_menu(self, pos):
        from sgk_library.ui.library_browser.context_menu import on_tree_context_menu
        return on_tree_context_menu(self, pos)

    def _select_asset(self, asset_id: int, open_tab: str | None = None):
        self.current_asset_id = asset_id
        self._load_asset_into_form(asset_id)
        self._load_psets_dropdown()
        self.on_pset_selected()
        self.on_refresh_files()
        if open_tab:
            self._set_tab(open_tab)

    def _preview_asset(self, asset_id: int):
        self.set_status("Vorschau-Tab ist deaktiviert.")
        return

    def _open_fcstd_from_asset(self, asset_id: int):
        files = fetch_files(int(asset_id))
        fc = None
        for (role, filename, blob, sha) in files:
            if str(role).lower() == "fcstd":
                fc = (role, filename, blob, sha)
                break
        if not fc:
            raise RuntimeError("Keine FCStd-Datei vorhanden.")
        path = os.path.normpath(write_blob_to_cache(fc[0], fc[1], fc[2], fc[3]))
        if not os.path.exists(path):
            raise RuntimeError("Cache-Datei nicht geschrieben: " + path)
        open_fcstd(path)

    def _import_best_file(self, asset_id: int, target_doc=None):
        if target_doc is None:
            target_doc = self._get_project_doc() or App.ActiveDocument or App.newDocument("Project")

        files = fetch_files(int(asset_id))
        if not files:
            raise RuntimeError("Keine Dateien vorhanden.")

        pref = ["step", "stp", "stl", "dxf"]
        chosen = None
        for want in pref:
            for (role, filename, blob, sha) in files:
                if str(role).lower() == want:
                    chosen = (role, filename, blob, sha)
                    break
            if chosen:
                break

        if chosen:
            role, filename, blob, sha = chosen
            path = os.path.normpath(write_blob_to_cache(role, filename, blob, sha))
            if not os.path.exists(path):
                raise RuntimeError("Cache-Datei nicht geschrieben: " + path)
            prev = App.ActiveDocument
            try:
                try:
                    App.setActiveDocument(target_doc.Name)
                except Exception:
                    pass
                import_into_active(path)
            finally:
                if prev:
                    try:
                        App.setActiveDocument(prev.Name)
                    except Exception:
                        pass
            return

        self._open_fcstd_from_asset(int(asset_id))

    def on_new_category(self):
        if not self.connected:
            return

        # Parent = current navigation category
        try:
            if hasattr(self, "nav_stack") and self.nav_stack:
                parent_id = int(self.nav_stack[-1])
            else:
                parent_id = get_root_category_id()
        except Exception:
            parent_id = None

        name, ok = QtWidgets.QInputDialog.getText(self, "Neue Kategorie", "Name:")
        if not ok or not name.strip():
            return

        try:
            create_category(parent_id, name.strip())
            self.set_status(f"Kategorie angelegt: {name.strip()}")
            # reload categories and stay in same level
            try:
                self.load_category_tree()
            except Exception:
                pass
            try:
                if parent_id is not None:
                    self.nav_show_level(int(parent_id))
                    self._nav_set_header()
                    self.load_catalog_grid()
            except Exception:
                pass
        except Exception as e:
            self.set_status(self._friendly_db_error(e))

    def on_upload(self):
        if not self.connected:
            return

        # Determine selected category
        cat_id = self._current_category_id_for_upload()
        if cat_id is None:
            self.set_status("Keine Kategorie gewählt (und Root nicht gefunden).")
            return

        name, ok = QtWidgets.QInputDialog.getText(self, "Upload", "Asset Name:")
        if not ok or not name.strip():
            return

        category_text, _ = QtWidgets.QInputDialog.getText(self, "Upload", "Kategorie-Text (optional):")
        tags, _ = QtWidgets.QInputDialog.getText(self, "Upload", "Tags (optional, z.B. a;b;c):")
        description, _ = QtWidgets.QInputDialog.getMultiLineText(self, "Upload", "Beschreibung (optional):", "")
        params, _ = QtWidgets.QInputDialog.getMultiLineText(self, "Upload", "Params JSON/Text (optional):", "")

        home = os.path.expanduser("~")

        fcstd_path, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "FCStd wählen (Pflicht)", home, "FreeCAD (*.FCStd)"
        )
        if not fcstd_path:
            self.set_status("Upload abgebrochen: keine FCStd gewählt.")
            return

        step_path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "STEP wählen (optional)", home, "STEP (*.step *.stp)")
        stl_path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "STL wählen (optional)", home, "STL (*.stl)")
        dxf_path, _ = QtWidgets.QFileDialog.getOpenFileName(self, "DXF wählen (optional)", home, "DXF (*.dxf)")

        auto_thumb = QtWidgets.QMessageBox.question(
            self, "Thumbnail", "Thumbnail automatisch erzeugen?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.Yes
        ) == QtWidgets.QMessageBox.Yes

        try:
            asset_id = insert_asset(
                name=name.strip(),
                category_text=category_text.strip() if category_text else None,
                tags=tags.strip() if tags else None,
                description=description.strip() if description else None,
                params_text=params.strip() if params else None,
                category_id=cat_id
            )

            insert_asset_file(asset_id, "fcstd", fcstd_path)
            if step_path:
                insert_asset_file(asset_id, "step", step_path)
            if stl_path:
                insert_asset_file(asset_id, "stl", stl_path)
            if dxf_path:
                insert_asset_file(asset_id, "dxf", dxf_path)

            if auto_thumb:
                try:
                    self.preview.load_fcstd(fcstd_path)
                    png = self.preview.render_thumb_png_bytes(self._thumb_gen_px(), self._thumb_gen_px(), view_mode='Front')
                    upsert_thumb(asset_id, png)
                    with open(thumb_cache_path(asset_id), "wb") as f:
                        f.write(png)
                except Exception:
                    pass

            self.set_status(f"Upload OK: asset_id={asset_id}")
            self.on_reload_tree()
        except Exception as e:
            self.set_status(self._friendly_db_error(e))

    # ---------- Stammdaten ----------
    def _load_asset_into_form(self, asset_id: int):
        try:
            row = get_asset(asset_id)
        except Exception as e:
            self.set_status(self._friendly_db_error(e))
            return
        if not row:
            return
        self.edName.setText(row[1] or "")
        self.edArticle.setText(row[7] or "")
        self.edManu.setText(row[8] or "")
        self.edUnit.setText(row[9] or "pcs")
        self.edPurchase.setValue(float(row[10] or 0))
        self.edSell.setValue(float(row[11] or 0))
        self.edFactor.setValue(float(row[12] or 0))
        self.edTime.setValue(int(row[13] or 0))
        self.edTags.setText(row[3] or "")
        self.edDesc.setPlainText(row[4] or "")

    def on_save_asset(self):
        if self.current_asset_id is None:
            self.set_status("Kein Asset ausgewählt.")
            return
        try:
            update_asset(self.current_asset_id, {
                "name": self.edName.text().strip(),
                "article_no": self.edArticle.text().strip() or None,
                "manufacturer": self.edManu.text().strip() or None,
                "unit": self.edUnit.text().strip() or "pcs",
                "purchase_net": float(self.edPurchase.value()),
                "sell_net": float(self.edSell.value()),
                "factor_sell": float(self.edFactor.value()),
                "time_minutes": int(self.edTime.value()),
                "tags": self.edTags.text().strip() or None,
                "description": self.edDesc.toPlainText().strip() or None,
            })
            self.set_status("Stammdaten gespeichert.")
            self.on_reload_tree()
        except Exception as e:
            self.set_status(self._friendly_db_error(e))

    def on_delete_asset(self):
        if self.current_asset_id is None:
            return
        self._delete_asset_confirm(self.current_asset_id)

    def _delete_asset_confirm(self, asset_id: int):
        if QtWidgets.QMessageBox.question(
            self, "Delete", f"Asset {asset_id} wirklich löschen?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No
        ) != QtWidgets.QMessageBox.Yes:
            return
        try:
            delete_asset(asset_id)
            self.current_asset_id = None
            self.filesList.clear()
            self.tblPset.setRowCount(0)
            self.set_status("Asset gelöscht.")
            self.on_reload_tree()
        except Exception as e:
            self.set_status(self._friendly_db_error(e))

    # ---------- Psets ----------
    def _load_psets_dropdown(self):
        try:
            rows = list_psets()
        except Exception:
            rows = []
        self.cbPset.blockSignals(True)
        try:
            self.cbPset.clear()
            self.cbPset.addItem("-- Pset wählen --", None)
            for (pid, name, label) in rows:
                self.cbPset.addItem(f"{label} ({name})", int(pid))
        finally:
            self.cbPset.blockSignals(False)

        # Dropdown-Breite nach Inhalt + Style-Padding (damit nicht zu schmal)
        try:
            fm = self.cbPset.fontMetrics()
            maxw = 0
            for i in range(self.cbPset.count()):
                try:
                    t = self.cbPset.itemText(i)
                except Exception:
                    t = ""
                if t:
                    maxw = max(maxw, int(fm.horizontalAdvance(t)))
            # Style-Padding: Pfeil/Innenabstand + etwas Luft
            w_min = int(fm.horizontalAdvance('X' * 12)) + 60
            w = max(w_min, maxw + 52)  # Pfeil/Insets/Padding
            w = min(max(w, 140), 300)  # clamp (kompakt, aber lesbar)
            self.cbPset.setFixedWidth(int(w) + 5)  # +5px Luft
            try:
                self.cbPset.view().setTextElideMode(QtCore.Qt.ElideRight)
            except Exception:
                pass
        except Exception:
            pass

    def on_pset_assign(self):
        if self.current_asset_id is None:
            return
        pid = self.cbPset.currentData()
        if pid is None:
            return
        try:
            cur = set(get_asset_psets(self.current_asset_id))
            cur.add(int(pid))
            set_asset_psets(self.current_asset_id, sorted(cur))
            self.set_status("Pset zugewiesen.")
            self.on_pset_selected()
        except Exception as e:
            self.set_status(self._friendly_db_error(e))

    def on_pset_unassign(self):
        if self.current_asset_id is None:
            return
        pid = self.cbPset.currentData()
        if pid is None:
            return
        try:
            cur = set(get_asset_psets(self.current_asset_id))
            if int(pid) in cur:
                cur.remove(int(pid))
                set_asset_psets(self.current_asset_id, sorted(cur))
            self.tblPset.setRowCount(0)
            self.set_status("Pset entfernt.")
        except Exception as e:
            self.set_status(self._friendly_db_error(e))

    def on_pset_selected(self):
        if self.current_asset_id is None:
            self.tblPset.setRowCount(0)
            return
        pid = self.cbPset.currentData()
        if pid is None:
            self.tblPset.setRowCount(0)
            return
        try:
            assigned = set(get_asset_psets(self.current_asset_id))
            if int(pid) not in assigned:
                self.tblPset.setRowCount(0)
                self.set_status("Hinweis: Dieses Pset ist dem Asset noch nicht zugewiesen.")
                return

            fields = list_pset_fields(int(pid))
            values = get_asset_values(self.current_asset_id)

            self.tblPset.setRowCount(0)
            for (fid, fname, flabel, ftype, funit) in fields:
                fid = int(fid)
                row = self.tblPset.rowCount()
                self.tblPset.insertRow(row)

                self.tblPset.setItem(row, 0, QtWidgets.QTableWidgetItem(flabel))
                self.tblPset.setItem(row, 1, QtWidgets.QTableWidgetItem(ftype))
                self.tblPset.setItem(row, 2, QtWidgets.QTableWidgetItem(funit or ""))

                it = QtWidgets.QTableWidgetItem("")
                it.setData(QtCore.Qt.UserRole, (fid, ftype))
                v = values.get(fid, {})
                if ftype == "text":
                    it.setText(v.get("text") or "")
                elif ftype == "number":
                    it.setText("" if v.get("number") is None else str(v.get("number")))
                elif ftype == "money":
                    it.setText("" if v.get("money") is None else str(v.get("money")))
                elif ftype == "bool":
                    it.setText("" if v.get("bool") is None else str(int(v.get("bool"))))
                elif ftype == "date":
                    it.setText("" if v.get("date") is None else str(v.get("date")))
                self.tblPset.setItem(row, 3, it)

            self.set_status(f"Pset geladen: {self.cbPset.currentText()}")
        except Exception as e:
            self.set_status(self._friendly_db_error(e))

    def on_pset_save_values(self):
        if self.current_asset_id is None:
            return
        try:
            for row in range(self.tblPset.rowCount()):
                it = self.tblPset.item(row, 3)
                if not it:
                    continue
                meta = it.data(QtCore.Qt.UserRole)
                if not meta:
                    continue
                fid, ftype = meta
                txt = it.text().strip()

                if txt == "":
                    upsert_asset_value(self.current_asset_id, int(fid), ftype, None)
                    continue

                if ftype == "text":
                    upsert_asset_value(self.current_asset_id, int(fid), ftype, txt)
                elif ftype == "number":
                    upsert_asset_value(self.current_asset_id, int(fid), ftype, float(txt.replace(",", ".")))
                elif ftype == "money":
                    upsert_asset_value(self.current_asset_id, int(fid), ftype, float(txt.replace(",", ".")))
                elif ftype == "bool":
                    upsert_asset_value(self.current_asset_id, int(fid), ftype, 1 if txt.lower() in ("1","true","ja","yes","y") else 0)
                elif ftype == "date":
                    upsert_asset_value(self.current_asset_id, int(fid), ftype, txt)

            self.set_status("Pset-Werte gespeichert.")
        except Exception as e:
            self.set_status(self._friendly_db_error(e))

    # ---------- files/actions ----------


    def _update_nav_header(self):
        if not hasattr(self, "navText"):
            return
        it = self.tree.currentItem()
        if not it:
            self.navText.setText("–")
            try:
                self.navIcon.clear()
            except Exception:
                pass
            return
        kind, _id = it.data(0, QtCore.Qt.UserRole)
        if kind != "cat":
            return
        name = it.toolTip(0) or it.text(0) or "–"
        self.navText.setText(name)
        try:
            ic = it.icon(0)
            if ic is not None and (not ic.isNull()):
                self.navIcon.setPixmap(ic.pixmap(40, 40))
            else:
                self.navIcon.clear()
        except Exception:
            try:
                self.navIcon.clear()
            except Exception:
                pass


    def _selected_category_name_icon(self):
        # returns (name, icon) for current selected category
        it = self.tree.currentItem()
        if not it:
            return ("–", None)
        kind, _id = it.data(0, QtCore.Qt.UserRole)
        if kind != "cat":
            # if asset selected, use its parent cat if possible
            return ("–", None)
        name = it.toolTip(0) or it.text(0) or "–"
        icon = it.icon(0) if not it.icon(0).isNull() else None
        return (name, icon)

    def load_catalog_grid(self, cat_id=None):
        # Immer zuerst leeren, damit bei leeren Kategorien kein alter Inhalt stehen bleibt
        try:
            if hasattr(self, "catalogGrid") and self.catalogGrid is not None:
                self.catalogGrid.clear()
        except Exception:
            pass

        if not getattr(self, "connected", False):
            return
        # only if catalog tab exists
        if not hasattr(self, "catalogGrid"):
            return

        # Determine selected category
        cat_id = self.selected_category_id if cat_id is None else int(cat_id)
        name, icon = self._selected_category_name_icon()
        # Header (Icon + Breadcrumb) aktualisieren
        try:
            self._nav_set_header()
        except Exception:
            pass

        self.catalogGrid.clear()

        term = self.searchEdit.text().strip() or "%"
        try:
            rows = fetch_assets_simple(
                category_id=cat_id,
                include_children=self.actChildren.isChecked(),
                term=term, field=self.cbFilterField.currentText(),
                limit=1000
            )
        except Exception as e:
            self.set_status(self._friendly_db_error(e))
            return

        for (aid, nm, desc) in rows:
            aid = int(aid)
            item = QtWidgets.QListWidgetItem("")
            # show only image; text via tooltip
            if not bool(getattr(self, "ASSET_HOVER_ENABLED", True)):
                item.setToolTip((nm or "") + ("\n\n" + desc if desc else ""))
            else:
                item.setToolTip("")
            item.setData(QtCore.Qt.UserRole, ("asset", aid))
            # icon from thumb
            try:
                icon2 = qicon_from_thumb(aid, size=int(getattr(self,'ASSET_ICON',192) or 192))
            except Exception:
                icon2 = None
            if icon2 is not None:
                item.setIcon(icon2)
            else:
                # fallback: small text icon
                pix = QtGui.QPixmap(int(getattr(self,'ASSET_ICON',192)), int(getattr(self,'ASSET_ICON',192)))
                pix.fill(QtGui.QColor("#f2f2f2"))
                p = QtGui.QPainter(pix)
                p.drawRect(0,0,int(getattr(self,'ASSET_ICON',192))-1,int(getattr(self,'ASSET_ICON',192))-1)
                p.drawText(pix.rect(), QtCore.Qt.AlignCenter, (nm or "")[:3])
                p.end()
                item.setIcon(QtGui.QIcon(pix))
            self.catalogGrid.addItem(item)

    def on_catalog_back(self):
        # select parent category in tree
        try:
            cid = self.selected_category_id
            if cid is None:
                return
            pid = None
            if hasattr(self, "_cat_parent"):
                pid = self._cat_parent.get(int(cid))
            if pid is None:
                return
            # root should not be displayed; if parent is root, go to root children selection
            # Try to select parent item if present
            if pid in getattr(self, "category_map", {}):
                self.tree.setCurrentItem(self.category_map[pid])
            else:
                # fallback: reload tree and try again
                self.on_reload_tree()
                if pid in getattr(self, "category_map", {}):
                    self.tree.setCurrentItem(self.category_map[pid])
        except Exception:
            pass

    def on_catalog_asset_click(self, item):
        try:
            aid = int(item.data(QtCore.Qt.UserRole))
            # load forms/files for this asset without auto-preview
            self._select_asset(aid)
            self._load_asset_into_form(aid)
            self.on_refresh_files()
        except Exception:
            pass

    def on_catalog_asset_doubleclick(self, item):
        # Doppelklick = Import (oder neues Projekt wenn kein Dokument)
        try:
            aid = int(item.data(QtCore.Qt.UserRole))
            self._select_asset(aid)
            # if no active document -> new
            doc = App.ActiveDocument
            if doc is None:
                App.newDocument()
            # import preferred file: STEP else FCStd else STL/DXF
            pref = None
            for (role, filename, blob, sha) in self.current_files:
                r = str(role).lower()
                if r in ("step", "stp"):
                    pref = (role, filename, blob, sha); break
            if pref is None:
                for (role, filename, blob, sha) in self.current_files:
                    if str(role).lower() == "fcstd":
                        pref = (role, filename, blob, sha); break
            if pref is None and self.current_files:
                pref = self.current_files[0]
            if not pref:
                self.set_status("Keine Datei für Import vorhanden.")
                return
            path = write_blob_to_cache(pref[0], pref[1], pref[2], pref[3])
            import_into_active(path)
            self.set_status("Import OK.")
        except Exception as e:
            try:
                self.set_status(f"Import error: {e}")
            except Exception:
                pass


    def on_refresh_files(self):
        if self.current_asset_id is None:
            self.current_files = []
            self.filesList.clear()
            return
        try:
            files = fetch_files(self.current_asset_id)
        except Exception as e:
            self.set_status(self._friendly_db_error(e))
            return
        self.current_files = files
        self.filesList.clear()
        for (role, filename, _blob, _sha) in files:
            self.filesList.addItem(f"{role}  |  {filename}")

    def _get_selected_file(self):
        idx = self.filesList.currentRow()
        if idx < 0 or idx >= len(self.current_files):
            return None
        return self.current_files[idx]

    def on_open_fcstd(self):
        if self.current_asset_id is None:
            try:
                it = self.tree.currentItem()
                if it and it.data(0, QtCore.Qt.UserRole) == "asset":
                    self.current_asset_id = int(it.data(0, QtCore.Qt.UserRole + 1))
            except Exception:
                pass
            if self.current_asset_id is None:
                self.set_status("Kein Asset ausgewählt.")
                return
        try:
            self._open_fcstd_from_asset(self.current_asset_id)
            self.set_status("FCStd geöffnet.")
        except Exception as e:
            self.set_status(f"Open error: {e}")
            try:
                App.Console.PrintError(traceback.format_exc() + "\n")
            except Exception:
                pass

    def on_import_selected(self):
        # Importiert ins aktuelle Projekt-Dokument (niemals ins Preview-Dokument)
        if self.current_asset_id is None:
            # fallback: wenn Tree oder Katalog selektiert ist
            try:
                it = self.tree.currentItem()
                if it and it.data(0, QtCore.Qt.UserRole) == "asset":
                    self.current_asset_id = int(it.data(0, QtCore.Qt.UserRole + 1))
            except Exception:
                pass
            if self.current_asset_id is None:
                self.set_status("Kein Asset ausgewählt.")
                return
        try:
            self.on_refresh_files()

            # Ziel: Projekt-Dokument (nicht __SGK_PREVIEW__)
            target = self._get_project_doc()
            if target is None:
                target = App.ActiveDocument
            if target is None:
                target = App.newDocument("Project")

            sel = self._get_selected_file()
            if sel:
                role, filename, blob, sha = sel
                path = os.path.normpath(write_blob_to_cache(role, filename, blob, sha))
                if not os.path.exists(path):
                    raise RuntimeError("Cache-Datei nicht geschrieben: " + path)
                import_into_doc(path, target)
                try:
                    Gui.ActiveDocument = Gui.getDocument(target.Name)
                    Gui.SendMsgToActiveView("ViewFit")
                except Exception:
                    pass
                self.set_status(f"Import OK -> {target.Name}")
                return

            # wenn keine Datei ausgewählt: bestes Format wählen
            self._import_best_file(self.current_asset_id, target_doc=target)
            try:
                Gui.ActiveDocument = Gui.getDocument(target.Name)
                Gui.SendMsgToActiveView("ViewFit")
            except Exception:
                pass
            self.set_status(f"Import OK -> {target.Name}")
        except Exception as e:
            self.set_status(f"Import error: {e}")
            try:
                App.Console.PrintError(traceback.format_exc() + "\n")
            except Exception:
                pass

    def on_generate_thumb(self):
        if self.current_asset_id is None:
            self.set_status("Kein Asset ausgewählt.")
            return
        try:
            # Ensure preview shows the selected asset (load FCStd from DB if needed)
            if getattr(self.preview, "current_asset_id", None) != int(self.current_asset_id):
                self.on_refresh_files()
                fc = None
                for (role, filename, blob, sha) in self.current_files:
                    if str(role).lower() == "fcstd":
                        fc = (role, filename, blob, sha)
                        break
                if not fc:
                    self.set_status("Keine FCStd-Datei vorhanden (Thumb benötigt FCStd).")
                    return
                path = os.path.normpath(write_blob_to_cache(fc[0], fc[1], fc[2], fc[3]))
                self.preview.load_fcstd(path, asset_id=self.current_asset_id)

            png = self.preview.render_thumb_png_bytes(self._thumb_gen_px(), self._thumb_gen_px(), view_mode='Front')
            upsert_thumb(self.current_asset_id, png)
            try:
                with open(thumb_cache_path(self.current_asset_id), "wb") as f:
                    f.write(png)
            except Exception:
                pass

            # Update icons in UI
            try:
                icon = QtGui.QIcon(QtGui.QPixmap.fromImage(QtGui.QImage.fromData(png)))
                # table (falls vorhanden)
                if hasattr(self, "table"):
                    sel = self.table.selectionModel().selectedRows()
                    if sel:
                        row = sel[0].row()
                        it = self.table.item(row, 0)
                        if it:
                            it.setIcon(icon)
                # nav/catalog items
                self._refresh_nav_icons_for_asset(self.current_asset_id)
            except Exception:
                pass

            self.set_status(f"Thumbnail gespeichert (Asset {self.current_asset_id}).")
        except Exception as e:
            self.set_status(f"Thumb error: {e}")
            try:
                App.Console.PrintError(traceback.format_exc() + "\n")
            except Exception:
                pass



    def _refresh_nav_icons_for_asset(self, asset_id: int):
        """Best-effort: refresh thumbnail/icon on nav/catalog items."""
        try:
            icon = qicon_from_thumb(int(asset_id), size=128) if 'qicon_from_thumb' in globals() else None
        except Exception:
            icon = None
        if icon is None:
            return
        try:
            # Navigation list items
            if hasattr(self, "navList"):
                for i in range(self.navList.count()):
                    it = self.navList.item(i)
                    if not it:
                        continue
                    try:
                        data = it.data(QtCore.Qt.UserRole)
                    except Exception:
                        data = None
                    if isinstance(data, dict) and data.get("type") == "asset" and int(data.get("id", -1)) == int(asset_id):
                        it.setIcon(icon)
            # Catalog grid items
            if hasattr(self, "catalogList"):
                for i in range(self.catalogList.count()):
                    it = self.catalogList.item(i)
                    if not it:
                        continue
                    try:
                        data = it.data(QtCore.Qt.UserRole)
                    except Exception:
                        data = None
                    if isinstance(data, dict) and data.get("type") == "asset" and int(data.get("id", -1)) == int(asset_id):
                        it.setIcon(icon)
        except Exception:
            pass


    # -------- Asset hover thumbnail (assets only) --------


    # -------- Thumbnail actions (Assets only) --------
    def _thumb_set_bytes(self, asset_id: int, png_bytes: bytes):
        try:
            upsert_thumb(int(asset_id), png_bytes)
        except Exception as e:
            self.set_status(self._friendly_db_error(e))
            return
        try:
            with open(thumb_cache_path(int(asset_id)), "wb") as f:
                f.write(png_bytes)
        except Exception:
            pass
        try:
            self._refresh_nav_icons_for_asset(int(asset_id))
        except Exception:
            pass

    def _thumb_regen_from_asset(self, asset_id: int):
        try:
            if getattr(self.preview, "current_asset_id", None) != int(asset_id):
                self._select_asset(int(asset_id))
                self.on_refresh_files()
                fc = None
                for (role, filename, blob, sha) in self.current_files:
                    if str(role).lower() == "fcstd":
                        fc = (role, filename, blob, sha)
                        break
                if not fc:
                    self.set_status("Keine FCStd-Datei vorhanden (Thumb benötigt FCStd).")
                    return
                path = os.path.normpath(write_blob_to_cache(fc[0], fc[1], fc[2], fc[3]))
                self.preview.load_fcstd(path, asset_id=asset_id)

            png = self.preview.render_thumb_png_bytes(self._thumb_gen_px(), self._thumb_gen_px(), view_mode="Front")
            self._thumb_set_bytes(asset_id, png)
            self.set_status(f"Thumbnail neu erzeugt (Asset {asset_id}).")
        except Exception as e:
            self.set_status(f"Thumb error: {e}")

    def _thumb_replace_from_file(self, asset_id: int):
        home = os.path.expanduser("~")
        fn, _ = QtWidgets.QFileDialog.getOpenFileName(
            self, "Thumbnail wählen", home,
            "Images (*.png *.jpg *.jpeg *.bmp *.gif)"
        )
        if not fn:
            return
        img = QtGui.QImage(fn)
        if img.isNull():
            self.set_status("Bild konnte nicht geladen werden.")
            return
        ba = QtCore.QByteArray()
        buf = QtCore.QBuffer(ba)
        buf.open(QtCore.QIODevice.WriteOnly)
        img.save(buf, "PNG")
        self._thumb_set_bytes(asset_id, bytes(ba))
        self.set_status(f"Thumbnail ersetzt (Asset {asset_id}).")

    def _thumb_edit(self, asset_id: int):
        try:
            row = fetch_thumb(int(asset_id))
            img = QtGui.QImage.fromData(row[1]) if row and row[1] else QtGui.QImage()
        except Exception:
            img = QtGui.QImage()

        if img.isNull():
            cp = thumb_cache_path(int(asset_id))
            img = QtGui.QImage(cp) if os.path.exists(cp) else QtGui.QImage()

        if img.isNull():
            self.set_status("Kein Thumbnail vorhanden zum Bearbeiten.")
            return

        dlg = ThumbnailEditDialog(self, img)
        if dlg.exec_() == QtWidgets.QDialog.Accepted:
            self._thumb_set_bytes(asset_id, dlg.result_png_bytes())
            self.set_status(f"Thumbnail gespeichert (Asset {asset_id}).")

    def _thumb_delete(self, asset_id: int):
        if QtWidgets.QMessageBox.question(
            self, "Thumbnail entfernen", "Thumbnail wirklich löschen?",
            QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No,
            QtWidgets.QMessageBox.No
        ) != QtWidgets.QMessageBox.Yes:
            return
        try:
            delete_thumb(int(asset_id))
        except Exception as e:
            self.set_status(self._friendly_db_error(e))
            return
        try:
            cp = thumb_cache_path(int(asset_id))
            if os.path.exists(cp):
                os.remove(cp)
        except Exception:
            pass
        self._refresh_nav_icons_for_asset(int(asset_id))
        self.set_status(f"Thumbnail gelöscht (Asset {asset_id}).")
    def _get_asset_thumb_pixmap(self, asset_id: int, size: int = 256, allow_upscale: bool = True):
        """Return scaled QPixmap for an asset thumbnail.

        - Master thumbnail is stored as thumb_{id}.png (original bytes from DB).
        - Derived UI icon sizes are cached on disk as thumb_{id}_{size}.png (handled by qicon_from_thumb).
        - For hover/loupe we DO NOT upscale beyond the stored master resolution unless allow_upscale=True.
        """
        try:
            asset_id = int(asset_id)
        except Exception:
            return QtGui.QPixmap()

        try:
            size = int(size or 0)
        except Exception:
            size = 0
        if size <= 0:
            size = 256

        # init in-memory caches
        try:
            if not hasattr(self, "_thumb_src_cache"):
                self._thumb_src_cache = {}
            if not hasattr(self, "_thumb_scaled_cache"):
                self._thumb_scaled_cache = {}
        except Exception:
            pass

        # load master pixmap once
        src = None
        try:
            src = self._thumb_src_cache.get(asset_id)
        except Exception:
            src = None

        if src is None or (hasattr(src, "isNull") and src.isNull()):
            cp = thumb_cache_path(asset_id)
            try:
                if not os.path.exists(cp):
                    row = fetch_thumb(asset_id)
                    if row and row[1]:
                        with open(cp, "wb") as f:
                            f.write(row[1])
            except Exception:
                pass
            try:
                if os.path.exists(cp):
                    src = QtGui.QPixmap(cp)
            except Exception:
                src = None
            try:
                self._thumb_src_cache[asset_id] = src
            except Exception:
                pass

        if src is None or src.isNull():
            return QtGui.QPixmap()

        # choose target (avoid upscaling if requested)
        try:
            max_dim = int(max(src.width(), src.height()))
        except Exception:
            max_dim = size
        target = size
        if not bool(allow_upscale):
            try:
                target = int(min(int(size), int(max_dim)))
            except Exception:
                target = size

        # in-memory cache of scaled result
        key = (asset_id, int(target), bool(allow_upscale))
        try:
            pix_cached = self._thumb_scaled_cache.get(key)
            if pix_cached is not None and not pix_cached.isNull():
                return pix_cached
        except Exception:
            pass

        try:
            if int(target) == int(max_dim):
                pix = QtGui.QPixmap(src)
            else:
                pix = src.scaled(int(target), int(target), QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
            try:
                self._thumb_scaled_cache[key] = pix
            except Exception:
                pass
            return pix
        except Exception:
            return QtGui.QPixmap()


    def _get_asset_original_image_pixmap(self, asset_id: int, size: int = 1024, allow_upscale: bool = False):
        """Try to load an original IMAGE file for the asset from asset_file (role/mimetype),
        and return a scaled QPixmap.

        Falls back to empty pixmap if no image file exists.
        """
        try:
            asset_id = int(asset_id)
        except Exception:
            return QtGui.QPixmap()

        try:
            size = int(size or 0)
        except Exception:
            size = 0
        if size <= 0:
            size = 1024

        # init caches
        try:
            if not hasattr(self, "_orig_img_src_cache"):
                self._orig_img_src_cache = {}
            if not hasattr(self, "_orig_img_scaled_cache"):
                self._orig_img_scaled_cache = {}
        except Exception:
            pass

        # load source once
        src_pix = None
        try:
            src_pix = self._orig_img_src_cache.get(asset_id)
        except Exception:
            src_pix = None

        if src_pix is None or (hasattr(src_pix, "isNull") and src_pix.isNull()):
            src_pix = QtGui.QPixmap()
            try:
                rows = fetch_files(int(asset_id))  # (file_role, filename, bytes_blob, sha256)
            except Exception:
                rows = []
            # pick first image-like file
            for r in (rows or []):
                try:
                    role = (r[0] or "").lower()
                except Exception:
                    role = ""
                try:
                    fn = (r[1] or "")
                except Exception:
                    fn = ""
                try:
                    b = r[2]
                except Exception:
                    b = None
                if not b:
                    continue

                # quick role hint
                role_hint = role in ("image", "preview", "thumbsource", "thumbnail", "picture", "photo")
                # extension/mime hint
                ext = os.path.splitext(fn)[1].lower()
                ext_hint = ext in (".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp", ".tif", ".tiff")
                if not (role_hint or ext_hint):
                    # attempt load anyway (some files lack proper role)
                    pass

                try:
                    pix = QtGui.QPixmap()
                    ok = pix.loadFromData(b)
                    if ok and not pix.isNull():
                        src_pix = pix
                        break
                except Exception:
                    continue

            try:
                self._orig_img_src_cache[asset_id] = src_pix
            except Exception:
                pass

        if src_pix is None or src_pix.isNull():
            return QtGui.QPixmap()

        # avoid upscaling if requested
        try:
            max_dim = int(max(src_pix.width(), src_pix.height()))
        except Exception:
            max_dim = size
        target = int(size)
        if not bool(allow_upscale):
            try:
                target = int(min(int(size), int(max_dim)))
            except Exception:
                target = int(size)

        key = (asset_id, int(target), bool(allow_upscale))
        try:
            cached = self._orig_img_scaled_cache.get(key)
            if cached is not None and not cached.isNull():
                return cached
        except Exception:
            pass

        try:
            if int(target) == int(max_dim):
                pix_out = QtGui.QPixmap(src_pix)
            else:
                pix_out = src_pix.scaled(int(target), int(target), QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
            try:
                self._orig_img_scaled_cache[key] = pix_out
            except Exception:
                pass
            return pix_out
        except Exception:
            return QtGui.QPixmap()

    def _get_asset_hover_text(self, asset_id: int):
        # Prefer cached meta if available, else DB
        try:
            # try local cache dicts used by the panel (if present)
            if hasattr(self, "cache_assets_by_id") and int(asset_id) in self.cache_assets_by_id:
                a = self.cache_assets_by_id[int(asset_id)]
                name = a.get("name") or ""
                desc = a.get("description") or ""
                tags = a.get("tags") or ""
                parts = [name]
                if tags:
                    parts.append("Tags: " + tags)
                if desc:
                    parts.append(desc)
                return "\n".join(parts).strip()
        except Exception:
            pass
        try:
            row = get_asset(int(asset_id))
            if not row:
                return f"Asset {asset_id}"
            # expected ordering: id, name, category, tags, description, ...
            name = row[1] or ""
            tags = row[3] or ""
            desc = row[4] or ""
            parts = [name]
            if tags:
                parts.append("Tags: " + str(tags))
            if desc:
                parts.append(str(desc))
            return "\n".join(parts).strip()
        except Exception:
            return f"Asset {asset_id}"

    def _show_asset_popup_dialog(self, asset_id: int):
        try:
            pix = self._get_asset_thumb_pixmap(asset_id, size=512, allow_upscale=False)
            txt = self._get_asset_hover_text(asset_id)
            dlg = QtWidgets.QDialog(self)
            dlg.setWindowTitle("Vorschau")
            dlg.setModal(False)
            lay = QtWidgets.QVBoxLayout(dlg)
            img = QtWidgets.QLabel()
            img.setAlignment(QtCore.Qt.AlignCenter)
            if pix and not pix.isNull():
                img.setPixmap(pix)
            lay.addWidget(img)
            lab = QtWidgets.QLabel(txt)
            lab.setWordWrap(True)
            lay.addWidget(lab)
            dlg.resize(560, 640)
            dlg.show()
        except Exception:
            pass

    def _asset_id_from_list_item(self, item):
        try:
            data = item.data(QtCore.Qt.UserRole)
            if isinstance(data, tuple) and len(data) == 2:
                if data[0] == "asset":
                    return int(data[1])
                return None
            if isinstance(data, int):
                return int(data)
        except Exception:
            pass
        return None

    def _asset_icon_rect_in_viewport(self, item):
        """Approximate the icon rectangle (square) within a QListWidget item (icon mode)."""
        try:
            r = self.catalogGrid.visualItemRect(item)
        except Exception:
            return None
        try:
            icon_sz = int(getattr(self, "ASSET_GRID_ICON", getattr(self, "ASSET_ICON", 192)) or 192)
        except Exception:
            icon_sz = 192
        try:
            icon_sz = max(24, min(512, int(icon_sz)))
        except Exception:
            pass

        # icon is usually centered at the top of the item; text is below
        x = int(r.x() + max(0, (r.width() - icon_sz) // 2))
        y = int(r.y() + 2)
        # ensure within item rect
        if y + icon_sz > r.bottom():
            icon_sz = max(16, int(r.height()) - 4)
        return QtCore.QRect(x, y, int(icon_sz), int(icon_sz))

    def eventFilter(self, obj, event):
        try:
            if event.type() == QtCore.QEvent.MouseMove:
                # Navigation list hover (categories only -> no popup)
                if hasattr(self, "navCats") and obj is self.navCats.viewport():
                    self._assetHover.hide_popup()
                    return False

                # Catalog grid hover (assets)
                if hasattr(self, "catalogGrid") and obj is self.catalogGrid.viewport():
                    # optional hover preview
                    if not bool(getattr(self, "ASSET_HOVER_ENABLED", True)) or not hasattr(self, "_assetHover") or self._assetHover is None:
                        try:
                            self._assetHover.hide_popup()
                        except Exception:
                            pass
                        return False

                    item = self.catalogGrid.itemAt(event.pos())
                    if item:
                        aid = self._asset_id_from_list_item(item)
                        if aid is not None:
                            try:
                                hs = int(getattr(self, "ASSET_HOVER_SIZE", 1024) or 1024)
                            except Exception:
                                hs = 1024
                            try:
                                mc = int(getattr(self, "ASSET_HOVER_MAX_CHARS", 600) or 600)
                            except Exception:
                                mc = 600
                            show_text = bool(getattr(self, "ASSET_HOVER_SHOW_TEXT", True))
                            try:
                                fp = int(getattr(self, "ASSET_HOVER_FONT_PT", 10) or 10)
                            except Exception:
                                fp = 10

                            try:
                                mode = int(getattr(self, "ASSET_HOVER_MODE", 0) or 0)
                            except Exception:
                                mode = 0

                            if mode == 1:
                                # --- Lupe (Ausschnitt) ---
                                try:
                                    lens_sz = int(getattr(self, "ASSET_HOVER_LENS_SIZE", 320) or 320)
                                except Exception:
                                    lens_sz = 320
                                try:
                                    zoom = int(getattr(self, "ASSET_HOVER_LENS_ZOOM", 3) or 3)
                                except Exception:
                                    zoom = 3
                                if zoom < 1:
                                    zoom = 3

                                # Cache source pixmap + text per asset
                                if getattr(self, "_hover_last_aid", None) != int(aid) or getattr(self, "_hover_src_pix", None) is None:
                                    self._hover_last_aid = int(aid)
                                    pref_src = 0
                                    try:
                                        pref_src = int(getattr(self, "ASSET_HOVER_LENS_SOURCE", 0) or 0)
                                    except Exception:
                                        pref_src = 0
                                    if pref_src == 1:
                                        try:
                                            self._hover_src_pix = self._get_asset_original_image_pixmap(int(aid), size=hs, allow_upscale=False)
                                        except Exception:
                                            self._hover_src_pix = QtGui.QPixmap()
                                        if self._hover_src_pix is None or self._hover_src_pix.isNull():
                                            try:
                                                self._hover_src_pix = self._get_asset_thumb_pixmap(int(aid), size=hs, allow_upscale=False)
                                            except Exception:
                                                self._hover_src_pix = QtGui.QPixmap()
                                    else:
                                        try:
                                            self._hover_src_pix = self._get_asset_thumb_pixmap(int(aid), size=hs, allow_upscale=False)
                                        except Exception:
                                            self._hover_src_pix = QtGui.QPixmap()
                                    txt = self._get_asset_hover_text(int(aid)) if show_text else ""
                                    if txt and len(txt) > mc:
                                        txt = txt[:mc].rstrip() + "…"
                                    self._hover_txt_cache = txt
                                    try:
                                        self._assetHover.set_text_font_pt(fp)
                                        self._assetHover.set_show_text(show_text)
                                    except Exception:
                                        pass
                                else:
                                    txt = getattr(self, "_hover_txt_cache", "") if show_text else ""

                                src = getattr(self, "_hover_src_pix", None)
                                if src is None or src.isNull():
                                    # fallback: show nothing
                                    try:
                                        self._assetHover.hide_popup()
                                    except Exception:
                                        pass
                                    return False

                                # Determine pointer inside icon rect (viewport coords)
                                try:
                                    pos_vp = event.pos()
                                except Exception:
                                    pos_vp = QtCore.QPoint(0, 0)

                                ir = None
                                try:
                                    ir = self._asset_icon_rect_in_viewport(item)
                                except Exception:
                                    ir = None

                                if ir and ir.width() > 2 and ir.height() > 2:
                                    u = (float(pos_vp.x() - ir.left()) / float(ir.width()))
                                    v = (float(pos_vp.y() - ir.top()) / float(ir.height()))
                                    if u < 0.0: u = 0.0
                                    if u > 1.0: u = 1.0
                                    if v < 0.0: v = 0.0
                                    if v > 1.0: v = 1.0
                                else:
                                    u, v = 0.5, 0.5

                                sw = max(1, int(src.width()))
                                sh = max(1, int(src.height()))
                                sx = int(u * (sw - 1))
                                sy = int(v * (sh - 1))

                                crop_sz = int(max(32, int(lens_sz / float(max(1, zoom)))))
                                crop_sz = max(16, min(int(crop_sz), int(min(sw, sh))))

                                half = int(crop_sz // 2)
                                x0 = int(max(0, min(sw - crop_sz, sx - half)))
                                y0 = int(max(0, min(sh - crop_sz, sy - half)))

                                try:
                                    crop = src.copy(int(x0), int(y0), int(crop_sz), int(crop_sz))
                                except Exception:
                                    crop = src

                                try:
                                    disp = crop.scaled(int(lens_sz), int(lens_sz),
                                                       QtCore.Qt.KeepAspectRatio,
                                                       QtCore.Qt.SmoothTransformation)
                                except Exception:
                                    disp = crop

                                try:
                                    gp = self.catalogGrid.viewport().mapToGlobal(pos_vp)
                                except Exception:
                                    gp = self.catalogGrid.mapToGlobal(pos_vp)

                                # show/update every move so lens follows pointer
                                self._assetHover.show_asset(disp, txt, gp)
                                return False

                            # --- Ganzbild (Default) ---
                            # Update popup content only when asset changes
                            if getattr(self, "_hover_last_aid", None) != int(aid):
                                self._hover_last_aid = int(aid)
                                pix = self._get_asset_thumb_pixmap(int(aid), size=hs, allow_upscale=False)
                                txt = self._get_asset_hover_text(int(aid)) if show_text else ""
                                if txt and len(txt) > mc:
                                    txt = txt[:mc].rstrip() + "…"
                                try:
                                    self._assetHover.set_text_font_pt(fp)
                                    self._assetHover.set_show_text(show_text)
                                except Exception:
                                    pass
                                try:
                                    gp = self.catalogGrid.viewport().mapToGlobal(event.pos())
                                except Exception:
                                    gp = self.catalogGrid.mapToGlobal(event.pos())
                                self._assetHover.show_asset(pix, txt, gp)
                            else:
                                # same asset: just follow cursor
                                try:
                                    gp = self.catalogGrid.viewport().mapToGlobal(event.pos())
                                    self._assetHover.move(QtCore.QPoint(gp.x() + 18, gp.y() + 18))
                                except Exception:
                                    pass
                            return False

                    # no item -> hide
                    try:
                        self._hover_last_aid = None
                        self._hover_src_pix = None
                        self._assetHover.hide_popup()
                    except Exception:
                        pass
                    return False

            if event.type() in (QtCore.QEvent.Leave, QtCore.QEvent.HoverLeave):
                if hasattr(self, "_assetHover"):
                    self._assetHover.hide_popup()
                return False
        except Exception:
            return False
        return super().eventFilter(obj, event)

    def _on_nav_item_clicked_for_popup(self, item):
        try:
            data = item.data(QtCore.Qt.UserRole)
            if isinstance(data, dict) and data.get("type") == "asset":
                # single click shows preview popup (optional)
                self._show_asset_popup_dialog(int(data.get("id")))
        except Exception:
            pass

    def _on_catalog_item_clicked_for_popup(self, item):
        try:
            data = item.data(QtCore.Qt.UserRole)
            if isinstance(data, dict) and data.get("type") == "asset":
                self._show_asset_popup_dialog(int(data.get("id")))
        except Exception:
            pass
    def _move_asset_dialog(self, asset_id: int):
        try:
            cats = fetch_categories()
        except Exception as e:
            self.set_status(self._friendly_db_error(e))
            return

        by_id = {c["id"]: c for c in cats}

        def path(cid):
            parts = []
            while cid is not None and cid in by_id:
                parts.append(by_id[cid]["name"])
                cid = by_id[cid]["parent_id"]
            return " / ".join(reversed(parts)) if parts else "—"

        d = QtWidgets.QDialog(self)
        d.setWindowTitle("Kategorie ändern")
        v = QtWidgets.QVBoxLayout(d)
        cb = QtWidgets.QComboBox()
        for cid in sorted(by_id.keys()):
            cb.addItem(path(cid), cid)
        v.addWidget(cb)
        bb = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        v.addWidget(bb)
        bb.accepted.connect(d.accept)
        bb.rejected.connect(d.reject)

        if d.exec_() != QtWidgets.QDialog.Accepted:
            return

        new_cid = int(cb.currentData())
        try:
            update_asset(asset_id, {"category_id": new_cid})
            self.set_status("Kategorie geändert.")
            self.on_reload_tree()
        except Exception as e:
            self.set_status(self._friendly_db_error(e))

    def _copy_asset_dialog(self, asset_id: int):
        # Ask new name
        name, ok = QtWidgets.QInputDialog.getText(self, "Copy asset", "Neuer Asset-Name:")
        if not ok or not name.strip():
            return
        try:
            new_id = self._copy_asset_full(asset_id, name.strip())
            self.set_status(f"Asset kopiert: new_id={new_id}")
            self.on_reload_tree()
        except Exception as e:
            self.set_status(self._friendly_db_error(e))

    def _copy_asset_full(self, src_asset_id: int, new_name: str):
        """
        Kopiert Asset inkl. Dateien, Thumbnail, Psets, Pset-Werte.
        """
        with DB.connect().cursor() as cur:
            # copy asset row
            q = """
            INSERT INTO asset
              (name, category, tags, description, params_json, category_id,
               article_no, manufacturer, unit, purchase_net, sell_net, factor_sell, time_minutes)
            SELECT
              %s, category, tags, description, params_json, category_id,
              article_no, manufacturer, unit, purchase_net, sell_net, factor_sell, time_minutes
            FROM asset
            WHERE id=%s
            """
            cur.execute(q, (new_name, src_asset_id))
            new_id = int(cur.lastrowid)

            # files
            cur.execute("""
            INSERT INTO asset_file
              (asset_id, file_role, filename, mime_type, bytes_blob, sha256, size_bytes)
            SELECT
              %s, file_role, filename, mime_type, bytes_blob, sha256, size_bytes
            FROM asset_file
            WHERE asset_id=%s
            """, (new_id, src_asset_id))

            # thumb
            cur.execute("""
            INSERT INTO asset_thumb (asset_id, mime_type, bytes_blob)
            SELECT %s, mime_type, bytes_blob
            FROM asset_thumb
            WHERE asset_id=%s
            """, (new_id, src_asset_id))

            # psets
            cur.execute("""
            INSERT INTO asset_pset (asset_id, pset_id)
            SELECT %s, pset_id
            FROM asset_pset
            WHERE asset_id=%s
            """, (new_id, src_asset_id))

            # pset values
            cur.execute("""
            INSERT INTO asset_pset_value
              (asset_id, field_id, value_text, value_number, value_money, value_bool, value_date)
            SELECT
              %s, field_id, value_text, value_number, value_money, value_bool, value_date
            FROM asset_pset_value
            WHERE asset_id=%s
            """, (new_id, src_asset_id))

        return new_id


# -----------------------------
# Show inside FreeCAD ComboView as an extra tab (very robust)
# -----------------------------
_SGK_PANEL_REF = None  # Referenz halten (Qt sonst evtl. garbage-collected)

def _find_combo_tabwidget(mw):
    """
    Robust: findet das QTabWidget der linken ComboView (Model/Tasks),
    unabhängig von Sprache/Objektnamen/Version.
    """
    # 1) Direkte Suche nach TabWidgets im MainWindow
    tabs = mw.findChildren(QtWidgets.QTabWidget)
    for tab in tabs:
        try:
            texts = [tab.tabText(i).strip().lower() for i in range(tab.count())]
        except Exception:
            continue
        if (("model" in texts and "tasks" in texts) or
            ("modell" in texts and "aufgaben" in texts) or
            ("model" in texts and "aufgaben" in texts) or
            ("modell" in texts and "tasks" in texts)):
            return tab

    # 2) Suche über DockWidgets (Fallback)
    docks = mw.findChildren(QtWidgets.QDockWidget)
    for d in docks:
        w = d.widget()
        if not w:
            continue
        tab = w.findChild(QtWidgets.QTabWidget)
        if not tab:
            continue
        try:
            texts = [tab.tabText(i).strip().lower() for i in range(tab.count())]
        except Exception:
            continue
        if (("model" in texts and "tasks" in texts) or ("modell" in texts and "aufgaben" in texts)):
            return tab

    # 3) Letzter Fallback: irgendein TabWidget mit >=2 Tabs (typisch ComboView)
    for tab in tabs:
        try:
            if tab.count() >= 2:
                return tab
        except Exception:
            pass
    return None


def show_dock_fallback():
    """Nur wenn wirklich kein ComboView-TabWidget auffindbar ist."""
    mw = Gui.getMainWindow()
    dock = QtWidgets.QDockWidget("Library", mw)
    dock.setObjectName("SGKLibraryDockFallback")
    panel = SGKLibraryPanel()
    dock.setWidget(panel)
    mw.addDockWidget(QtCore.Qt.LeftDockWidgetArea, dock)
    dock.setVisible(True)
    dock.show()
    dock.raise_()
    return panel



# -----------------------------
# Project UI / Actions
# -----------------------------
def _project_form_clear(self):
    self.current_project_id = None
    try:
        self.edProjectName.setText("")
    except Exception:
        pass
    try:
        self.edProjectNo.setText("")
    except Exception:
        pass
    try:
        self.edCustomer.setText("")
    except Exception:
        pass
    try:
        self.edAddress.setText("")
    except Exception:
        pass
    try:
        self.edContact.setText("")
    except Exception:
        pass
    try:
        self.edEmail.setText("")
    except Exception:
        pass
    try:
        self.edPhone.setText("")
    except Exception:
        pass
    try:
        self.cbCurrency.setCurrentIndex(0)
    except Exception:
        pass
    try:
        self.edProjectDesc.setPlainText("")
    except Exception:
        pass
    try:
        self.edNotes.setPlainText("")
    except Exception:
        pass
    try:
        self.cbStatus.setCurrentText("draft")
    except Exception:
        pass
    try:
        if hasattr(self, "projectItems") and self.projectItems is not None:
            self.projectItems.setRowCount(0)
    except Exception:
        pass

def _project_form_load(self, project_id: int):
    """Load project data from DB into the Project tab fields."""
    row = get_project(int(project_id))
    if not row:
        return

    # get_project() returns:
    # 0:id 1:name 2:project_no 3:customer 4:address 5:contact 6:email 7:phone 8:currency 9:notes 10:description 11:status
    self.current_project_id = int(row[0])

    def _s(i):
        try:
            v = row[i]
            return "" if v is None else str(v)
        except Exception:
            return ""

    # --- Project tab widgets in V4.x ---
    # (These are the real widgets; older aliases like pName/pCustomer are not used here.)
    try:
        self.edProjectName.setText(_s(1))
    except Exception:
        pass
    try:
        self.edProjectNo.setText(_s(2))
    except Exception:
        pass
    try:
        self.edCustomer.setText(_s(3))
    except Exception:
        pass
    try:
        self.edAddress.setText(_s(4))
    except Exception:
        pass
    try:
        self.edContact.setText(_s(5))
    except Exception:
        pass
    try:
        self.edEmail.setText(_s(6))
    except Exception:
        pass
    try:
        self.edPhone.setText(_s(7))
    except Exception:
        pass
    try:
        cur = _s(8)
        if cur:
            self.cbCurrency.setCurrentText(cur)
    except Exception:
        pass
    try:
        self.edNotes.setPlainText(_s(9))
    except Exception:
        pass
    try:
        self.edProjectDesc.setPlainText(_s(10))
    except Exception:
        pass
    try:
        st = _s(11) or "draft"
        self.cbStatus.setCurrentText(st)
    except Exception:
        pass

    # Load project items into hidden table (Materialliste window uses this table)
    try:
        if hasattr(self, "projectItems") and self.projectItems is not None:
            self.projectItems.setRowCount(0)
            items = fetch_project_items(self.current_project_id)
            for it in items:
                # (id, asset_id, title, qty, unit, length_m, remark, ...)
                (pid, asset_id, title, qty, unit, length_m, remark, *_rest) = it
                r = self.projectItems.rowCount()
                self.projectItems.insertRow(r)
                self.projectItems.setItem(r, 0, QtWidgets.QTableWidgetItem(str(pid)))
                self.projectItems.setItem(r, 1, QtWidgets.QTableWidgetItem("" if asset_id is None else str(asset_id)))
                self.projectItems.setItem(r, 2, QtWidgets.QTableWidgetItem(title or ""))
                self.projectItems.setItem(r, 3, QtWidgets.QTableWidgetItem("" if qty is None else str(qty)))
                self.projectItems.setItem(r, 4, QtWidgets.QTableWidgetItem(unit or ""))
                self.projectItems.setItem(r, 5, QtWidgets.QTableWidgetItem(remark or ""))
    except Exception:
        pass

def on_project_new(self):
    if not self.connected:
        self.set_status("Bitte zuerst DB verbinden.")
        return

    dlg = QtWidgets.QDialog(self)
    dlg.setWindowTitle("Neues Projekt")
    dlg.resize(520, 340)
    L = QtWidgets.QVBoxLayout(dlg)
    form = QtWidgets.QFormLayout()
    edName = QtWidgets.QLineEdit()
    edCust = QtWidgets.QLineEdit()
    edEmail = QtWidgets.QLineEdit()
    edPhone = QtWidgets.QLineEdit()
    edAddr = QtWidgets.QPlainTextEdit()
    edDesc = QtWidgets.QPlainTextEdit()
    cbStatus = QtWidgets.QComboBox()
    cbStatus.addItems(["draft", "offert", "ordered", "done", "archived"])
    form.addRow("Projektname*", edName)
    form.addRow("Kunde", edCust)
    form.addRow("E-Mail", edEmail)
    form.addRow("Telefon", edPhone)
    form.addRow("Adresse", edAddr)
    form.addRow("Beschreibung", edDesc)
    form.addRow("Status", cbStatus)
    L.addLayout(form)
    btns = QtWidgets.QHBoxLayout()
    bOk = QtWidgets.QPushButton("Anlegen")
    bCancel = QtWidgets.QPushButton("Abbrechen")
    btns.addStretch(1)
    btns.addWidget(bOk)
    btns.addWidget(bCancel)
    L.addLayout(btns)
    bCancel.clicked.connect(dlg.reject)
    bOk.clicked.connect(dlg.accept)

    if dlg.exec_() != QtWidgets.QDialog.Accepted:
        return
    name = edName.text().strip()
    if not name:
        self.set_status("Projektname fehlt.")
        return
    try:
        pid = insert_project(
            name=name,
            customer=edCust.text().strip() or None,
            email=edEmail.text().strip() or None,
            phone=edPhone.text().strip() or None,
            address=edAddr.toPlainText().strip() or None,
            description=edDesc.toPlainText().strip() or None,
            status=cbStatus.currentText()
        )
        self._project_form_load(pid)
        self.tabs.setCurrentWidget(self.projectTab)
        self.set_status(f"Projekt angelegt (ID {pid}).")
    except Exception as e:
        self.set_status(self._friendly_db_error(e))

def on_project_open(self):
    if not self.connected:
        self.set_status("Bitte zuerst DB verbinden.")
        return

    dlg = QtWidgets.QDialog(self)
    dlg.setWindowTitle("Projekt importieren / öffnen")
    dlg.resize(640, 420)
    L = QtWidgets.QVBoxLayout(dlg)

    top = QtWidgets.QHBoxLayout()
    edSearch = QtWidgets.QLineEdit()
    edSearch.setPlaceholderText("Suche (Projektname oder Kunde)…")
    btnSearch = QtWidgets.QPushButton("Suchen")
    top.addWidget(edSearch, 1)
    top.addWidget(btnSearch)
    L.addLayout(top)

    tbl = QtWidgets.QTableWidget(0, 5)
    tbl.setHorizontalHeaderLabels(["ID", "Projekt", "Kunde", "Status", "Updated"])
    tbl.horizontalHeader().setStretchLastSection(True)
    tbl.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
    tbl.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
    L.addWidget(tbl, 1)

    btns = QtWidgets.QHBoxLayout()
    bOpen = QtWidgets.QPushButton("Öffnen")
    bCancel = QtWidgets.QPushButton("Abbrechen")
    btns.addStretch(1)
    btns.addWidget(bOpen)
    btns.addWidget(bCancel)
    L.addLayout(btns)
    bCancel.clicked.connect(dlg.reject)

    def load_list():
        try:
            rows = fetch_projects(edSearch.text().strip(), 200)
        except Exception:
            rows = []
        tbl.setRowCount(0)
        for r in rows:
            pid, name, project_no, cust, status, upd = r
            row = tbl.rowCount()
            tbl.insertRow(row)
            for col, val in enumerate([pid, name, cust, status, str(upd)]):
                tbl.setItem(row, col, QtWidgets.QTableWidgetItem("" if val is None else str(val)))

    btnSearch.clicked.connect(load_list)
    edSearch.returnPressed.connect(load_list)

    def do_open():
        sel = tbl.selectionModel().selectedRows()
        if not sel:
            return
        pid = int(tbl.item(sel[0].row(), 0).text())
        dlg.accept()
        try:
            self._project_form_load(pid)
            self.tabs.setCurrentWidget(self.projectTab)
            self.set_status(f"Projekt geöffnet (ID {pid}).")
        except Exception as e:
            self.set_status(self._friendly_db_error(e))

    bOpen.clicked.connect(do_open)
    tbl.doubleClicked.connect(lambda _idx: do_open())

    load_list()
    dlg.exec_()

def on_project_reload(self):
    if self.current_project_id is None:
        self.set_status("Kein Projekt aktiv.")
        return
    try:
        self._project_form_load(self.current_project_id)
        self.set_status("Projekt neu geladen.")
    except Exception as e:
        self.set_status(self._friendly_db_error(e))

def on_project_save(self):
    if self.current_project_id is None:
        self.set_status("Kein Projekt aktiv.")
        return
    try:
        update_project(self.current_project_id, {
            "name": self.edProjectName.text().strip(),
            "project_no": (self.edProjectNo.text().strip() or None),
            "customer": (self.edCustomer.text().strip() or None),
            "address": (self.edAddress.text().strip() or None),
            "contact": (self.edContact.text().strip() or None),
            "email": (self.edEmail.text().strip() or None),
            "phone": (self.edPhone.text().strip() or None),
            "currency": (self.cbCurrency.currentText().strip() or None),
            "notes": (self.edNotes.toPlainText().strip() or None),
            "description": (self.edProjectDesc.toPlainText().strip() or None),
            "status": (self.cbStatus.currentText() or "draft"),
        })
        self.set_status("Projekt gespeichert.")
    except Exception as e:
        self.set_status(self._friendly_db_error(e))

def on_project_materiallist(self):
    """Open separate Materialliste window for current project's items table."""
    try:
        dlg = getattr(self, "_matDlg", None)
        if dlg and dlg.isVisible():
            try:
                dlg.raise_()
                dlg.activateWindow()
            except Exception:
                pass
            return
    except Exception:
        pass

    dlg = QtWidgets.QDialog(self)
    dlg.setWindowTitle("Materialliste")
    try:
        dlg.resize(920, 620)
    except Exception:
        pass
    L = QtWidgets.QVBoxLayout(dlg)

    # Re-parent the existing table into the dialog (keeps existing fill logic intact)
    tbl = None
    try:
        tbl = self.projectItems
        tbl.setParent(dlg)
        tbl.show()
        L.addWidget(tbl, 1)
    except Exception:
        tbl = QtWidgets.QTableWidget(0, 6, dlg)
        tbl.setHorizontalHeaderLabels(["Pos", "Asset", "Titel", "Menge", "Einheit", "Bemerkung"])
        tbl.horizontalHeader().setStretchLastSection(True)
        tbl.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        L.addWidget(tbl, 1)

    bRow = QtWidgets.QHBoxLayout()
    bClose = QtWidgets.QPushButton("Schliessen")
    try:
        bClose.setSizePolicy(QtWidgets.QSizePolicy.Fixed, QtWidgets.QSizePolicy.Preferred)
        bClose.setFixedWidth(int(bClose.sizeHint().width()) + 8)
    except Exception:
        pass
    bRow.addStretch(1)
    bRow.addWidget(bClose)
    L.addLayout(bRow)
    bClose.clicked.connect(dlg.accept)

    def _on_close(*_a):
        try:
            # move table back under project tab and keep it hidden
            self.projectItems.setParent(self.projectTab)
            self.projectItems.hide()
        except Exception:
            pass
        try:
            self._matDlg = None
        except Exception:
            pass

    try:
        dlg.finished.connect(_on_close)
    except Exception:
        pass

    self._matDlg = dlg
    dlg.show()

# Bind project functions onto SGKLibraryPanel (monkey patch)
# (keeps file robust even if class layout differs)
# -----------------------------
try:
    SGKLibraryPanel._project_form_clear = _project_form_clear
    SGKLibraryPanel._project_form_load = _project_form_load
    SGKLibraryPanel.on_project_new = on_project_new
    SGKLibraryPanel.on_project_open = on_project_open
    SGKLibraryPanel.on_project_reload = on_project_reload
    SGKLibraryPanel.on_project_save = on_project_save
    SGKLibraryPanel.on_project_materiallist = on_project_materiallist
except Exception:
    pass

def show_in_combo_view():
    global _SGK_PANEL_REF
    mw = Gui.getMainWindow()

    tab = _find_combo_tabwidget(mw)
    if tab is None:
        App.Console.PrintMessage("ComboView-TabWidget nicht gefunden, fallback auf Dock links.")
        _SGK_PANEL_REF = show_dock_fallback()
        return

    # Falls Tab schon existiert -> aktivieren
    for i in range(tab.count()):
        if tab.tabText(i).strip().lower() == "library":
            tab.setCurrentIndex(i)
            try:
                tab.widget(i).show()
            except Exception:
                pass
            return

    panel = SGKLibraryPanel()
    _SGK_PANEL_REF = panel  # Referenz halten
    tab.addTab(panel, "Library")
    tab.setCurrentWidget(panel)


# Start in ComboView (Tab)

# --- Fix: bind module-level handlers onto SGKLibraryPanel if not inside class ---
try:
    if hasattr(SGKLibraryPanel, 'on_catalog_item_click') and not hasattr(SGKLibraryPanel, 'on_catalog_item_doubleclick'):
        SGKLibraryPanel.on_catalog_item_doubleclick = on_catalog_item_doubleclick
except Exception:
    pass

# show_in_combo_view()  # disabled: call via run_library_browser()
# App.Console.PrintMessage("SGK Library loaded (V4.05 Projekt: Felder/Dropdown Breite wie Stammdaten; Buttons textbreit).\n")  # disabled: call via run_library_browser()

def run_library_browser():
    """Entry point for SGK Library Browser (ported from V4.10 macro)."""
    try:
        show_in_combo_view()
        try:
            import FreeCAD as App
            App.Console.PrintMessage('SGK Library Browser loaded (V4.10 port).\n')
        except Exception:
            pass
    except Exception as e:
        try:
            import FreeCAD as App
            App.Console.PrintError(f'SGK Library: LibraryBrowser fehlgeschlagen: {e}\n')
        except Exception:
            raise


if __name__ == '__main__':
    run_library_browser()
