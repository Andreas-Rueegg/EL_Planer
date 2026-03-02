# -*- coding: utf-8 -*-
"""Schema/page model helpers for SGK ELEKTRO.

Model:
- Tree: SGK_Schemas -> SchemaNNN -> Dokument
- Pages are stored inside schema document JSON (no Page objects in tree)
"""

from __future__ import annotations

import json
import os
import re
import uuid
import copy

SCHEMA_ROOT_NAME = "SGK_Schemas"
SCHEMA_NAME_RE = re.compile(r"^Schema(\d{3})$")
PAGE_NAME_RE = re.compile(r"^(?:Page|Pages)(\d{1,3})$")

PAGE_FORMAT_MM = {
    "A0": (841.0, 1189.0),
    "A1": (594.0, 841.0),
    "A2": (420.0, 594.0),
    "A3": (297.0, 420.0),
    "A4": (210.0, 297.0),
}

DEFAULT_FORMAT = "A4"
DEFAULT_ORIENTATION = "portrait"


def _icon_path(filename):
    try:
        import sgk_library

        base = os.path.normpath(os.path.join(os.path.dirname(sgk_library.__file__), "..", "Resources", "icons"))
        path = os.path.join(base, filename)
        return path if os.path.isfile(path) else ""
    except Exception:
        return ""


def _ensure_prop(obj, prop_type, name, group, desc):
    if obj and not hasattr(obj, name):
        obj.addProperty(prop_type, name, group, desc)


def _ensure_doc_props(doc):
    if not doc:
        return
    _ensure_prop(doc, "App::PropertyString", "SGK_active_schema", "SGK", "Active schema GUID")
    _ensure_prop(doc, "App::PropertyInteger", "SGK_active_page_no", "SGK", "Active page number")
    # Backward compatibility with old string-based page tracking.
    _ensure_prop(doc, "App::PropertyString", "SGK_active_page", "SGK", "Active page (legacy)")


def _normalize_format(page_format):
    fmt = str(page_format or DEFAULT_FORMAT).upper()
    return fmt if fmt in PAGE_FORMAT_MM else DEFAULT_FORMAT


def _normalize_orientation(orientation):
    o = str(orientation or DEFAULT_ORIENTATION).strip().lower()
    return "landscape" if o.startswith("land") else "portrait"


def _size_for(page_format, orientation):
    w, h = PAGE_FORMAT_MM[_normalize_format(page_format)]
    if _normalize_orientation(orientation) == "landscape":
        return h, w
    return w, h


def _page_name(page_no):
    return "Page%03d" % int(page_no)


def _as_page_dict(page_no, title="", page_format=DEFAULT_FORMAT, orientation=DEFAULT_ORIENTATION, template=None):
    fmt = _normalize_format(page_format)
    ori = _normalize_orientation(orientation)
    w_mm, h_mm = _size_for(fmt, ori)
    return {
        "no": int(page_no),
        "name": _page_name(page_no),
        "title": str(title or ""),
        "format": fmt,
        "orientation": ori,
        "template": str(template or fmt),
        "titleblock_id": 0,
        "tb_detached": 0,
        "tb_vars": {},
        "w_mm": float(w_mm),
        "h_mm": float(h_mm),
    }


def _normalize_pages(raw_pages):
    normalized = []
    for idx, item in enumerate(raw_pages or [], start=1):
        # Keep original payload keys (e.g. future symbol/items data) intact.
        page = dict(item) if isinstance(item, dict) else {}
        title = page.get("title", "")
        fmt = page.get("format", page.get("template", DEFAULT_FORMAT))

        orientation = page.get("orientation")
        if not orientation:
            w = float(page.get("w_mm", 0) or 0)
            h = float(page.get("h_mm", 0) or 0)
            orientation = "landscape" if (w > 0 and h > 0 and w > h) else DEFAULT_ORIENTATION

        fmt = _normalize_format(fmt)
        ori = _normalize_orientation(orientation)
        w_mm, h_mm = _size_for(fmt, ori)
        template = str(page.get("template", fmt) or fmt)
        try:
            titleblock_id = int(page.get("titleblock_id", 0) or 0)
        except Exception:
            titleblock_id = 0
        tb_detached = 1 if int(page.get("tb_detached", 0) or 0) else 0
        tb_vars = page.get("tb_vars", {})
        if not isinstance(tb_vars, dict):
            tb_vars = {}

        page.update(
            {
                "no": idx,
                "name": _page_name(idx),
                "title": str(title or ""),
                "format": fmt,
                "orientation": ori,
                "template": template,
                "titleblock_id": max(0, titleblock_id),
                "tb_detached": tb_detached,
                "tb_vars": dict(tb_vars),
                "w_mm": float(w_mm),
                "h_mm": float(h_mm),
            }
        )
        normalized.append(page)
    return normalized


def _default_pages():
    return [_as_page_dict(1)]


def _load_pages(schema_doc):
    if not schema_doc:
        return _default_pages()
    raw = getattr(schema_doc, "SGK_pages_json", "") or ""
    if not raw:
        return _default_pages()
    try:
        data = json.loads(raw)
        if isinstance(data, list):
            pages = _normalize_pages(data)
            return pages if pages else _default_pages()
    except Exception:
        pass
    return _default_pages()


def _save_pages(schema_doc, pages):
    if not schema_doc:
        return
    normalized = _normalize_pages(pages)
    payload = []
    for page in normalized:
        entry = dict(page)
        entry.pop("name", None)
        payload.append(entry)
    schema_doc.SGK_pages_json = json.dumps(payload, ensure_ascii=True, separators=(",", ":"))


def get_active_doc():
    try:
        import FreeCADGui as Gui

        if Gui.ActiveDocument:
            return Gui.ActiveDocument.Document
    except Exception:
        pass
    try:
        import FreeCAD as App

        return App.ActiveDocument
    except Exception:
        return None


def get_schema_root(doc):
    if not doc:
        return None
    try:
        root = doc.getObject(SCHEMA_ROOT_NAME)
    except Exception:
        root = None
    if root:
        return root
    try:
        root = doc.addObject("App::DocumentObjectGroup", SCHEMA_ROOT_NAME)
        root.Label = SCHEMA_ROOT_NAME
        return root
    except Exception:
        return None


def _is_schema_obj(obj):
    return bool(getattr(obj, "SGK_schema_guid", "") or SCHEMA_NAME_RE.match(getattr(obj, "Name", "")))


def _schema_from_ancestors(obj, seen=None):
    if obj is None:
        return None
    if _is_schema_obj(obj):
        return obj
    seen = seen or set()
    key = getattr(obj, "Name", None)
    if key in seen:
        return None
    seen.add(key)
    for parent in getattr(obj, "InList", []) or []:
        schema = _schema_from_ancestors(parent, seen)
        if schema:
            return schema
    return None


def _iter_schemas(root):
    if not root:
        return []
    out = []
    for obj in getattr(root, "Group", []) or []:
        if _is_schema_obj(obj):
            out.append(obj)
    out.sort(key=lambda o: getattr(o, "Name", ""))
    return out


def list_schemas(doc):
    root = get_schema_root(doc)
    return _iter_schemas(root)


def copy_schema(doc, schema, name=None):
    if not (doc and schema):
        return None
    root = get_schema_root(doc)
    new_schema = create_schema_group(doc, root, name=name)
    if not new_schema:
        return None
    src_doc = ensure_schema_document(doc, schema)
    dst_doc = ensure_schema_document(doc, new_schema)
    if src_doc and dst_doc:
        try:
            dst_doc.SGK_pages_json = getattr(src_doc, "SGK_pages_json", "") or ""
            dst_doc.SGK_tb_master_template_id = getattr(src_doc, "SGK_tb_master_template_id", 0) or 0
            dst_doc.SGK_tb_master_vars_json = getattr(src_doc, "SGK_tb_master_vars_json", "") or ""
            dst_doc.SGK_schema_global_vars_json = getattr(src_doc, "SGK_schema_global_vars_json", "") or ""
            dst_doc.SGK_schema_visual_json = getattr(src_doc, "SGK_schema_visual_json", "") or ""
        except Exception:
            pass
    return new_schema


def delete_schema(doc, schema):
    if not (doc and schema):
        return False
    try:
        for child in list(getattr(schema, "Group", []) or []):
            try:
                doc.removeObject(child.Name)
            except Exception:
                pass
        doc.removeObject(schema.Name)
    except Exception:
        return False
    return True


def _ensure_schema_group_props(schema):
    if not schema:
        return
    _ensure_prop(schema, "App::PropertyString", "SGK_schema_guid", "SGK", "Schema GUID")
    _ensure_prop(schema, "App::PropertyString", "SGK_schema_name", "SGK", "Schema name")
    _ensure_prop(schema, "App::PropertyString", "SGK_schema_type", "SGK", "Schema type")
    if not (getattr(schema, "SGK_schema_guid", "") or "").strip():
        schema.SGK_schema_guid = str(uuid.uuid4())
    if not (getattr(schema, "SGK_schema_name", "") or "").strip():
        schema.SGK_schema_name = getattr(schema, "Name", "Schema")


class _SchemaGroupProxy:
    def __init__(self, obj):
        self.Type = "SGKSchemaGroupProxy"
        obj.Proxy = self

    def execute(self, obj):
        return

    def __getstate__(self):
        return None

    def __setstate__(self, _state):
        return None


class _SchemaGroupVP:
    def __init__(self, vobj):
        self.Object = vobj.Object
        vobj.Proxy = self

    def getIcon(self):
        return _icon_path("sgk_schema_tree.svg") or _icon_path("sgk_schema.svg")

    def doubleClicked(self, vobj):
        try:
            schema = _schema_from_ancestors(vobj.Object)
            doc = getattr(vobj.Object, "Document", None)
            if not (doc and schema):
                return False
            set_active_schema(doc, schema)
            from sgk_library.elektro.ui.schema_mdi_view import open_or_focus_schema_view

            open_or_focus_schema_view(schema=schema)
            return True
        except Exception:
            return False

    def __getstate__(self):
        return None

    def __setstate__(self, _state):
        return None


class _SchemaDocProxy:
    def __init__(self, obj):
        self.Type = "SGKSchemaDocumentProxy"
        obj.Proxy = self

    def execute(self, obj):
        return

    def __getstate__(self):
        return None

    def __setstate__(self, _state):
        return None


class _SchemaDocVP:
    def __init__(self, vobj):
        self.Object = vobj.Object
        vobj.Proxy = self

    def getIcon(self):
        return _icon_path("sgk_schema_doc.svg") or _icon_path("sgk_schema.svg")

    def doubleClicked(self, vobj):
        # Intentionally disabled: only schema double-click opens the MDI.
        return False

    def __getstate__(self):
        return None

    def __setstate__(self, _state):
        return None


def _attach_schema_group_visuals(schema):
    if not schema:
        return
    try:
        if hasattr(schema, "Proxy") and not isinstance(getattr(schema, "Proxy", None), _SchemaGroupProxy):
            _SchemaGroupProxy(schema)
    except Exception:
        pass
    try:
        vobj = getattr(schema, "ViewObject", None)
        if vobj and not isinstance(getattr(vobj, "Proxy", None), _SchemaGroupVP):
            _SchemaGroupVP(vobj)
    except Exception:
        pass


def _attach_schema_doc_visuals(schema_doc):
    if not schema_doc:
        return
    try:
        if hasattr(schema_doc, "Proxy") and not isinstance(getattr(schema_doc, "Proxy", None), _SchemaDocProxy):
            _SchemaDocProxy(schema_doc)
    except Exception:
        pass
    try:
        vobj = getattr(schema_doc, "ViewObject", None)
        if vobj and not isinstance(getattr(vobj, "Proxy", None), _SchemaDocVP):
            _SchemaDocVP(vobj)
    except Exception:
        pass


def _select_schema_in_gui(schema):
    try:
        import FreeCADGui as Gui

        doc_name = getattr(getattr(schema, "Document", None), "Name", "")
        if not doc_name:
            return
        Gui.Selection.clearSelection(doc_name)
        Gui.Selection.addSelection(doc_name, getattr(schema, "Name", ""))
    except Exception:
        pass


def next_schema_name(root_group):
    max_n = 0
    for obj in _iter_schemas(root_group):
        m = SCHEMA_NAME_RE.match(getattr(obj, "Name", ""))
        if m:
            max_n = max(max_n, int(m.group(1)))
    return "Schema%03d" % (max_n + 1)


def create_schema_group(doc, root_group, name=None):
    name = name or next_schema_name(root_group)
    try:
        schema = doc.addObject("App::DocumentObjectGroupPython", name)
    except Exception:
        try:
            schema = doc.addObject("App::DocumentObjectGroup", name)
        except Exception:
            return None

    _ensure_schema_group_props(schema)
    schema.SGK_schema_name = name
    schema.Label = name
    _attach_schema_group_visuals(schema)

    try:
        root_group.addObject(schema)
    except Exception:
        pass
    return schema


def _collect_legacy_pages(schema):
    legacy_objs = []
    pages_group = None

    for child in getattr(schema, "Group", []) or []:
        if getattr(child, "Name", "") == "Pages":
            pages_group = child
            continue
        if PAGE_NAME_RE.match(getattr(child, "Name", "")):
            legacy_objs.append(child)

    if pages_group:
        for child in getattr(pages_group, "Group", []) or []:
            if PAGE_NAME_RE.match(getattr(child, "Name", "")):
                legacy_objs.append(child)

    seen = set()
    unique = []
    for obj in legacy_objs:
        name = getattr(obj, "Name", "")
        if name in seen:
            continue
        seen.add(name)
        unique.append(obj)

    pages = []
    for idx, obj in enumerate(unique, start=1):
        page_no = int(getattr(obj, "SGK_page_no", 0) or 0)
        if page_no <= 0:
            m = PAGE_NAME_RE.match(getattr(obj, "Name", ""))
            page_no = int(m.group(1)) if m else idx

        w_mm = float(getattr(obj, "SGK_page_w_mm", 0) or 0)
        h_mm = float(getattr(obj, "SGK_page_h_mm", 0) or 0)
        fmt = getattr(obj, "SGK_page_template", DEFAULT_FORMAT) or DEFAULT_FORMAT
        ori = "landscape" if (w_mm > 0 and h_mm > 0 and w_mm > h_mm) else DEFAULT_ORIENTATION
        title = getattr(obj, "SGK_page_title", "") or ""
        pages.append(_as_page_dict(page_no, title=title, page_format=fmt, orientation=ori, template=fmt))

    pages = _normalize_pages(pages)
    to_delete = list(unique)
    if pages_group is not None:
        to_delete.append(pages_group)
    return pages, to_delete


def _cleanup_legacy_page_tree(doc, schema_doc, schema):
    legacy_pages, to_delete = _collect_legacy_pages(schema)
    if legacy_pages:
        current = _load_pages(schema_doc)
        if len(current) <= 1 and (current[0].get("title", "").strip() == ""):
            _save_pages(schema_doc, legacy_pages)
            try:
                schema_doc.SGK_active_page_no = 1
            except Exception:
                pass

    for obj in to_delete:
        try:
            doc.removeObject(obj.Name)
        except Exception:
            pass


def ensure_schema_document(doc, schema):
    if not (doc and schema):
        return None
    _ensure_schema_group_props(schema)
    _attach_schema_group_visuals(schema)

    schema_doc = None
    fallback = None
    for obj in getattr(schema, "Group", []) or []:
        kind = (getattr(obj, "SGK_doc_kind", "") or "").strip().lower()
        if kind == "schema_document":
            schema_doc = obj
            break

        name = (getattr(obj, "Name", "") or "").lower()
        label = (getattr(obj, "Label", "") or "").lower()
        has_pages_json = hasattr(obj, "SGK_pages_json")
        if has_pages_json or name.startswith("schemadocument") or label in ("dokument", "schema dokument"):
            fallback = fallback or obj

    if schema_doc is None:
        schema_doc = fallback

    if schema_doc is None:
        try:
            schema_doc = doc.addObject("App::FeaturePython", "SchemaDocument")
        except Exception:
            schema_doc = doc.addObject("App::Feature", "SchemaDocument")
        schema_doc.Label = "Dokument"
        try:
            schema.addObject(schema_doc)
        except Exception:
            pass

    _ensure_prop(schema_doc, "App::PropertyString", "SGK_doc_kind", "SGK", "Object kind")
    _ensure_prop(schema_doc, "App::PropertyString", "SGK_schema_guid", "SGK", "Schema GUID")
    _ensure_prop(schema_doc, "App::PropertyString", "SGK_pages_json", "SGK", "Pages JSON")
    _ensure_prop(schema_doc, "App::PropertyInteger", "SGK_active_page_no", "SGK", "Active page number")
    _ensure_prop(schema_doc, "App::PropertyInteger", "SGK_tb_master_template_id", "SGK", "Master titleblock template id")
    _ensure_prop(schema_doc, "App::PropertyString", "SGK_tb_master_vars_json", "SGK", "Master titleblock variables JSON")
    _ensure_prop(schema_doc, "App::PropertyString", "SGK_schema_global_vars_json", "SGK", "Schema global variables JSON")
    _ensure_prop(schema_doc, "App::PropertyString", "SGK_schema_visual_json", "SGK", "Schema visual settings JSON")
    _ensure_prop(schema_doc, "App::PropertyInteger", "SGK_backup_applied_no", "SGK", "Last applied local backup sequence")
    schema_doc.SGK_doc_kind = "schema_document"
    schema_doc.SGK_schema_guid = getattr(schema, "SGK_schema_guid", "")

    _attach_schema_doc_visuals(schema_doc)
    _cleanup_legacy_page_tree(doc, schema_doc, schema)

    pages = _load_pages(schema_doc)
    if int(getattr(schema_doc, "SGK_tb_master_template_id", 0) or 0) > 0 and pages:
        if int(pages[0].get("titleblock_id", 0) or 0) <= 0:
            pages[0]["titleblock_id"] = int(schema_doc.SGK_tb_master_template_id)
    _save_pages(schema_doc, pages)
    if int(getattr(schema_doc, "SGK_active_page_no", 0) or 0) <= 0:
        schema_doc.SGK_active_page_no = 1
    if not (getattr(schema_doc, "SGK_tb_master_vars_json", "") or "").strip():
        schema_doc.SGK_tb_master_vars_json = "{}"
    if not (getattr(schema_doc, "SGK_schema_global_vars_json", "") or "").strip():
        schema_doc.SGK_schema_global_vars_json = "{}"
    if not (getattr(schema_doc, "SGK_schema_visual_json", "") or "").strip():
        schema_doc.SGK_schema_visual_json = "{}"
    return schema_doc


def get_schema_visual_settings(doc, schema):
    """Return schema visual settings dict (JSON stored on schema document)."""
    schema_doc = ensure_schema_document(doc, schema)
    if not schema_doc:
        return {}
    raw = getattr(schema_doc, "SGK_schema_visual_json", "") or ""
    if not raw:
        return {}
    try:
        data = json.loads(raw)
        return dict(data) if isinstance(data, dict) else {}
    except Exception:
        return {}


def set_schema_visual_settings(doc, schema, values):
    """Persist schema visual settings dict to schema document."""
    schema_doc = ensure_schema_document(doc, schema)
    if not schema_doc:
        return
    payload = dict(values or {})
    schema_doc.SGK_schema_visual_json = json.dumps(payload, ensure_ascii=True, separators=(",", ":"))


def get_selected_schema(doc):
    if not doc:
        return None
    try:
        import FreeCADGui as Gui

        selected = Gui.Selection.getSelection(getattr(doc, "Name", "")) or Gui.Selection.getSelection()
    except Exception:
        selected = []

    root = get_schema_root(doc)
    schema_names = {getattr(s, "Name", "") for s in _iter_schemas(root)}
    for obj in selected:
        schema = _schema_from_ancestors(obj)
        if schema and getattr(schema, "Name", "") in schema_names:
            return schema
    return None


def get_schema_by_guid(doc, guid):
    if not (doc and guid):
        return None
    root = get_schema_root(doc)
    for schema in _iter_schemas(root):
        if getattr(schema, "SGK_schema_guid", "") == guid:
            return schema
    return None


def get_active_schema(doc, prefer_selection=True):
    if not doc:
        return None
    _ensure_doc_props(doc)

    if prefer_selection:
        selected = get_selected_schema(doc)
        if selected:
            set_active_schema(doc, selected)
            return selected

    guid = (getattr(doc, "SGK_active_schema", "") or "").strip()
    schema = get_schema_by_guid(doc, guid) if guid else None
    if schema:
        ensure_schema_document(doc, schema)
        return schema

    root = get_schema_root(doc)
    schemas = _iter_schemas(root)
    if schemas:
        set_active_schema(doc, schemas[0])
        return schemas[0]
    return None


def set_active_schema(doc, schema):
    if not (doc and schema):
        return None
    _ensure_doc_props(doc)
    _ensure_schema_group_props(schema)
    doc.SGK_active_schema = getattr(schema, "SGK_schema_guid", "")
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    page_no = int(getattr(schema_doc, "SGK_active_page_no", 0) or 0)
    if page_no <= 0 or page_no > len(pages):
        page_no = 1
    doc.SGK_active_page_no = page_no
    doc.SGK_active_page = _page_name(page_no)
    _select_schema_in_gui(schema)
    return schema


def list_pages(schema):
    if not schema:
        return []
    doc = getattr(schema, "Document", None)
    schema_doc = ensure_schema_document(doc, schema)
    return _load_pages(schema_doc)


def _resolve_page_no(page_ref):
    if page_ref is None:
        return None
    if isinstance(page_ref, dict):
        try:
            return int(page_ref.get("no"))
        except Exception:
            return None
    if isinstance(page_ref, int):
        return int(page_ref)
    if isinstance(page_ref, str):
        s = page_ref.strip()
        if s.isdigit():
            return int(s)
        m = PAGE_NAME_RE.match(s)
        if m:
            return int(m.group(1))
    try:
        no = int(getattr(page_ref, "SGK_page_no", 0) or 0)
        if no > 0:
            return no
    except Exception:
        pass
    m = PAGE_NAME_RE.match(getattr(page_ref, "Name", "") or "")
    if m:
        return int(m.group(1))
    return None


def get_active_page(doc, schema):
    if not (doc and schema):
        return None
    _ensure_doc_props(doc)
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    if not pages:
        pages = _default_pages()
        _save_pages(schema_doc, pages)

    page_no = int(getattr(schema_doc, "SGK_active_page_no", 0) or 0)
    if page_no <= 0:
        page_no = int(getattr(doc, "SGK_active_page_no", 0) or 0)
    if page_no <= 0 or page_no > len(pages):
        page_no = 1

    schema_doc.SGK_active_page_no = page_no
    doc.SGK_active_page_no = page_no
    doc.SGK_active_page = _page_name(page_no)
    return dict(pages[page_no - 1])


def set_active_page(doc, schema_or_page, page_ref=None):
    """Set active page.

    Supports:
    - set_active_page(doc, schema, page_ref)
    - set_active_page(doc, page_ref)  # schema resolved from active selection/state
    """
    if page_ref is None:
        schema = get_active_schema(doc, prefer_selection=True)
        page_ref = schema_or_page
    else:
        schema = schema_or_page

    if not (doc and schema):
        return None

    pages = list_pages(schema)
    if not pages:
        return None

    page_no = _resolve_page_no(page_ref)
    if page_no is None:
        page_no = 1
    page_no = max(1, min(int(page_no), len(pages)))

    schema_doc = ensure_schema_document(doc, schema)
    schema_doc.SGK_active_page_no = page_no

    _ensure_doc_props(doc)
    doc.SGK_active_page_no = page_no
    doc.SGK_active_page = _page_name(page_no)
    return dict(pages[page_no - 1])


def append_page(doc, schema, title=""):
    if not (doc and schema):
        return None
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    pages.append(_as_page_dict(len(pages) + 1, title=title))
    _save_pages(schema_doc, pages)
    return set_active_page(doc, schema, len(pages))


def insert_page(doc, schema, after_page_no=None, title=""):
    if not (doc and schema):
        return None
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    if not pages:
        pages = _default_pages()

    if after_page_no is None:
        current = get_active_page(doc, schema)
        after_page_no = current["no"] if current else len(pages)
    after_page_no = max(0, min(int(after_page_no), len(pages)))

    pages.insert(after_page_no, _as_page_dict(0, title=title))
    _save_pages(schema_doc, pages)
    return set_active_page(doc, schema, after_page_no + 1)


def copy_page(doc, schema, page_no=None, insert_after_no=None):
    if not (doc and schema):
        return None
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    if not pages:
        return None

    if page_no is None:
        current = get_active_page(doc, schema)
        page_no = current["no"] if current else 1
    page_no = max(1, min(int(page_no), len(pages)))

    src = copy.deepcopy(pages[page_no - 1])
    if insert_after_no is None:
        insert_after_no = page_no
    insert_after_no = max(0, min(int(insert_after_no), len(pages)))

    src.pop("no", None)
    src.pop("name", None)
    pages.insert(insert_after_no, src)
    _save_pages(schema_doc, pages)
    return set_active_page(doc, schema, insert_after_no + 1)


def move_page(doc, schema, from_page_no, to_page_no):
    if not (doc and schema):
        return None
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    if len(pages) <= 1:
        return get_active_page(doc, schema)

    src = max(1, min(int(from_page_no), len(pages)))
    dst = max(1, min(int(to_page_no), len(pages)))
    if src == dst:
        return set_active_page(doc, schema, src)

    item = pages.pop(src - 1)
    pages.insert(dst - 1, item)
    _save_pages(schema_doc, pages)
    return set_active_page(doc, schema, dst)


def reorder_pages(doc, schema, ordered_page_nos, active_page_no=None):
    """Reorder pages by list of old page numbers, then renumber to 1..N.

    `ordered_page_nos` must contain each existing page exactly once.
    """
    if not (doc and schema):
        return None
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    if not pages:
        return None

    try:
        wanted = [int(n) for n in ordered_page_nos]
    except Exception:
        return None
    if len(wanted) != len(pages):
        return None

    page_by_no = {int(p["no"]): p for p in pages}
    if set(wanted) != set(page_by_no.keys()):
        return None

    reordered = [page_by_no[n] for n in wanted]
    remap = {int(old_no): idx + 1 for idx, old_no in enumerate(wanted)}
    tracked = page_by_no.get(int(active_page_no or 0))
    _save_pages(schema_doc, reordered)
    try:
        for obj in getattr(doc, "Objects", []) or []:
            try:
                if hasattr(obj, "SGK_page_no"):
                    old_no = int(getattr(obj, "SGK_page_no", 0) or 0)
                    if old_no in remap:
                        obj.SGK_page_no = int(remap[old_no])
            except Exception:
                pass
            for attr in ("SGK_page", "SGK_page_name"):
                try:
                    if hasattr(obj, attr):
                        val = str(getattr(obj, attr) or "")
                        m = PAGE_NAME_RE.match(val)
                        if m:
                            old_no = int(m.group(1))
                            if old_no in remap:
                                setattr(obj, attr, _page_name(remap[old_no]))
                except Exception:
                    pass
    except Exception:
        pass

    if tracked in reordered:
        new_no = reordered.index(tracked) + 1
    else:
        new_no = 1
    return set_active_page(doc, schema, new_no)


def delete_page(doc, schema, page_no=None):
    if not (doc and schema):
        return None
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    if len(pages) <= 1:
        return get_active_page(doc, schema)

    if page_no is None:
        current = get_active_page(doc, schema)
        page_no = current["no"] if current else 1
    page_no = max(1, min(int(page_no), len(pages)))

    del pages[page_no - 1]
    _save_pages(schema_doc, pages)
    new_no = min(page_no, len(pages))
    return set_active_page(doc, schema, new_no)


def set_page_title(doc, schema, page_no, title):
    if not (doc and schema):
        return None
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    if not pages:
        return None
    page_no = max(1, min(int(page_no), len(pages)))
    pages[page_no - 1]["title"] = str(title or "")
    _save_pages(schema_doc, pages)
    return set_active_page(doc, schema, page_no)


def update_page_payload(doc, schema, page_no, updates, keep_active=True):
    if not (doc and schema):
        return None
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    if not pages:
        return None
    page_no = max(1, min(int(page_no), len(pages)))
    page = dict(pages[page_no - 1])
    for key, value in dict(updates or {}).items():
        page[key] = value
    pages[page_no - 1] = page
    _save_pages(schema_doc, pages)
    if keep_active:
        return set_active_page(doc, schema, page_no)
    return dict(page)


def set_page_size(doc, schema, page_no, page_format, orientation):
    if not (doc and schema):
        return None
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    if not pages:
        return None

    page_no = max(1, min(int(page_no), len(pages)))
    fmt = _normalize_format(page_format)
    ori = _normalize_orientation(orientation)
    w_mm, h_mm = _size_for(fmt, ori)

    page = pages[page_no - 1]
    page["format"] = fmt
    page["orientation"] = ori
    tmpl = str(page.get("template", "") or "")
    if tmpl.upper() in PAGE_FORMAT_MM:
        page["template"] = fmt
    elif not tmpl:
        page["template"] = fmt
    page["w_mm"] = float(w_mm)
    page["h_mm"] = float(h_mm)

    _save_pages(schema_doc, pages)
    return set_active_page(doc, schema, page_no)


def _load_master_tb_vars(schema_doc):
    raw = getattr(schema_doc, "SGK_tb_master_vars_json", "") or ""
    if not raw:
        return {}
    try:
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_master_tb_vars(schema_doc, values):
    schema_doc.SGK_tb_master_vars_json = json.dumps(dict(values or {}), ensure_ascii=True, separators=(",", ":"))


def _load_schema_global_vars(schema_doc):
    raw = getattr(schema_doc, "SGK_schema_global_vars_json", "") or ""
    if not raw:
        return {}
    try:
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_schema_global_vars(schema_doc, values):
    schema_doc.SGK_schema_global_vars_json = json.dumps(dict(values or {}), ensure_ascii=True, separators=(",", ":"))


def get_master_titleblock_id(schema):
    if not schema:
        return 0
    schema_doc = ensure_schema_document(getattr(schema, "Document", None), schema)
    try:
        return int(getattr(schema_doc, "SGK_tb_master_template_id", 0) or 0)
    except Exception:
        return 0


def get_master_template_variables(schema):
    if not schema:
        return {}
    schema_doc = ensure_schema_document(getattr(schema, "Document", None), schema)
    return _load_master_tb_vars(schema_doc)


def set_master_template_variables(doc, schema, values):
    if not (doc and schema):
        return {}
    schema_doc = ensure_schema_document(doc, schema)
    _save_master_tb_vars(schema_doc, values or {})
    return _load_master_tb_vars(schema_doc)


def get_schema_global_variables(schema):
    if not schema:
        return {}
    schema_doc = ensure_schema_document(getattr(schema, "Document", None), schema)
    return _load_schema_global_vars(schema_doc)


def set_schema_global_variables(doc, schema, values):
    if not (doc and schema):
        return {}
    schema_doc = ensure_schema_document(doc, schema)
    _save_schema_global_vars(schema_doc, values or {})
    return _load_schema_global_vars(schema_doc)


def assign_titleblock(doc, schema, template_id, mode="first", page_no=None):
    """Assign a titleblock template.

    mode:
    - first: assign to page 1
    - all: assign to all pages
    - current: assign to active/current page; page 1 is guaranteed to stay assigned
    """
    if not (doc and schema):
        return None
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    if not pages:
        pages = _default_pages()

    tid = max(0, int(template_id or 0))
    m = str(mode or "first").strip().lower()

    target_no = 1
    if page_no is None:
        current = get_active_page(doc, schema)
        target_no = int((current or {}).get("no", 1) or 1)
    else:
        target_no = max(1, min(int(page_no), len(pages)))

    if m == "all":
        for page in pages:
            page["titleblock_id"] = tid
            page["tb_detached"] = 0
            page["tb_vars"] = {}
    elif m == "current":
        idx = max(1, min(target_no, len(pages))) - 1
        pages[idx]["titleblock_id"] = tid
        pages[idx]["tb_detached"] = 0
        pages[idx]["tb_vars"] = {}
    else:
        pages[0]["titleblock_id"] = tid
        pages[0]["tb_detached"] = 0
        pages[0]["tb_vars"] = {}

    # Rule: page 1 must always have a template assignment if any template is assigned.
    if pages:
        first_tid = int(pages[0].get("titleblock_id", 0) or 0)
        if first_tid <= 0 and tid > 0:
            pages[0]["titleblock_id"] = tid

    schema_doc.SGK_tb_master_template_id = int(pages[0].get("titleblock_id", 0) or 0)
    _save_pages(schema_doc, pages)
    return set_active_page(doc, schema, target_no if m == "current" else 1)


def clear_titleblock(doc, schema, mode="current", page_no=None):
    """Remove template assignment from current page or all pages.

    mode:
    - current: remove only on active/current page
    - all: remove on all pages + clear master variables
    """
    if not (doc and schema):
        return None
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    if not pages:
        return None

    m = str(mode or "current").strip().lower()
    if page_no is None:
        current = get_active_page(doc, schema)
        target_no = int((current or {}).get("no", 1) or 1)
    else:
        target_no = max(1, min(int(page_no), len(pages)))

    if m == "all":
        for page in pages:
            page["titleblock_id"] = 0
            page["tb_detached"] = 0
            page["tb_vars"] = {}
        _save_master_tb_vars(schema_doc, {})
    else:
        idx = max(1, min(target_no, len(pages))) - 1
        pages[idx]["titleblock_id"] = 0
        pages[idx]["tb_detached"] = 0
        pages[idx]["tb_vars"] = {}

    schema_doc.SGK_tb_master_template_id = int((pages[0] or {}).get("titleblock_id", 0) or 0)
    _save_pages(schema_doc, pages)
    return set_active_page(doc, schema, target_no)


def get_page_template_id(doc, schema, page_no=None):
    if not (doc and schema):
        return 0
    if page_no is None:
        page = get_active_page(doc, schema)
    else:
        page = set_active_page(doc, schema, page_no)
    if not page:
        return 0
    try:
        return int(page.get("titleblock_id", 0) or 0)
    except Exception:
        return 0


def get_effective_page_variables(doc, schema, page_no=None):
    if not (doc and schema):
        return {"master": {}, "effective": {}, "detached": False, "page": {}}
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    if not pages:
        return {"master": {}, "effective": {}, "detached": False, "page": {}}

    if page_no is None:
        current = get_active_page(doc, schema)
        no = int((current or {}).get("no", 1) or 1)
    else:
        no = max(1, min(int(page_no), len(pages)))

    page = pages[no - 1]
    master = _load_master_tb_vars(schema_doc)
    page_vars = page.get("tb_vars", {}) or {}
    if not isinstance(page_vars, dict):
        page_vars = {}
    detached = bool(int(page.get("tb_detached", 0) or 0))
    effective = dict(page_vars if detached else master)
    return {"master": dict(master), "effective": effective, "detached": detached, "page": dict(page_vars)}


def set_page_template_detached(doc, schema, page_no, detached):
    if not (doc and schema):
        return None
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    if not pages:
        return None
    no = max(1, min(int(page_no), len(pages)))
    page = pages[no - 1]
    det = 1 if bool(detached) else 0
    if det and not isinstance(page.get("tb_vars"), dict):
        page["tb_vars"] = {}
    if det and not page.get("tb_vars"):
        page["tb_vars"] = _load_master_tb_vars(schema_doc)
    page["tb_detached"] = det
    _save_pages(schema_doc, pages)
    return set_active_page(doc, schema, no)


def set_page_template_variables(doc, schema, page_no, values, detached=None):
    if not (doc and schema):
        return None
    schema_doc = ensure_schema_document(doc, schema)
    pages = _load_pages(schema_doc)
    if not pages:
        return None
    no = max(1, min(int(page_no), len(pages)))
    page = pages[no - 1]
    val = dict(values or {})

    if detached is None:
        det = bool(int(page.get("tb_detached", 0) or 0))
    else:
        det = bool(detached)
        page["tb_detached"] = 1 if det else 0

    if det:
        page["tb_vars"] = val
        _save_pages(schema_doc, pages)
    else:
        _save_master_tb_vars(schema_doc, val)
        page["tb_vars"] = {}
        _save_pages(schema_doc, pages)
    return set_active_page(doc, schema, no)


def ensure_pages_group(doc, schema):
    """Compatibility shim for old API."""
    return ensure_schema_document(doc, schema)


def create_page(doc, pages_group, name=None, title=""):
    """Compatibility shim for old API."""
    schema = _schema_from_ancestors(pages_group) if pages_group is not None else None
    if schema is None:
        schema = get_active_schema(doc, prefer_selection=True)
    return append_page(doc, schema, title=title)
