# -*- coding: utf-8 -*-
"""Titleblock importer for SGK ELEKTRO.

Targets the concrete DB schema:
- sgk_elec_titleblock_template
- sgk_elec_titleblock_field
- sgk_elec_titleblock_import_log
"""

from __future__ import annotations

from pathlib import Path
import hashlib
import json
import re
from datetime import datetime
import xml.etree.ElementTree as ET


TEMPLATE_TABLE = "sgk_elec_titleblock_template"
FIELD_TABLE = "sgk_elec_titleblock_field"
IMPORT_LOG_TABLE = "sgk_elec_titleblock_import_log"
LOGO_TABLE = "sgk_elec_titleblock_logo"
REQUIRED_TABLES = (TEMPLATE_TABLE, FIELD_TABLE, IMPORT_LOG_TABLE)

_PREFERRED_LANGS = ("de", "en", "fr")
_VAR_RE = re.compile(r"%\{?([A-Za-z0-9_-]+)\}?")
_GRID_TOKEN_RE = re.compile(r"^\s*([trTR])?\s*([-+]?\d+(?:[.,]\d+)?)\s*(?:px|mm)?\s*(%)?\s*$")


def _row_first_value(row):
    if row is None:
        return None
    if isinstance(row, dict):
        for _k, v in row.items():
            return v
        return None
    return row[0] if len(row) else None


def _to_int(value, default=0):
    try:
        return int(value)
    except Exception:
        return int(default)


def _to_float(value, default=0.0):
    try:
        return float(str(value).strip().replace(",", "."))
    except Exception:
        return float(default)


def _to_bool_int(value):
    s = str(value or "").strip().lower()
    return 1 if s in ("1", "true", "yes", "on") else 0


def _normalize_hex_color(value):
    s = str(value or "").strip()
    if not s:
        return ""
    if not s.startswith("#"):
        s = "#" + s
    if len(s) == 4:
        s = "#" + s[1] * 2 + s[2] * 2 + s[3] * 2
    if len(s) != 7:
        return ""
    for ch in s[1:]:
        if ch.lower() not in "0123456789abcdef":
            return ""
    return s.lower()


def _clamp_bg_alpha(value, default=0):
    try:
        s = str(value or "").strip().replace(",", ".")
        if "." in s:
            f = float(s)
            if 0.0 <= f <= 1.0:
                return int(round(f * 100.0))
            return max(0, min(100, int(round(f))))
        return max(0, min(100, int(s)))
    except Exception:
        return int(default)


def _translation_map(node):
    out = {}
    if node is None:
        return out
    for tr in node.findall("translation"):
        lang = (tr.attrib.get("lang") or "").strip().lower()
        text = ("".join(tr.itertext()) or "").strip()
        if text:
            out[lang] = text
    return out


def _pick_localized_text(node):
    if node is None:
        return ""
    tmap = _translation_map(node)
    for lang in _PREFERRED_LANGS:
        txt = tmap.get(lang, "")
        if txt:
            return txt
    for txt in tmap.values():
        if txt:
            return txt
    return ("".join(node.itertext()) or "").strip()


def _extract_variables(text):
    if not text:
        return []
    seen = set()
    out = []
    for token in _VAR_RE.findall(text):
        if token in seen:
            continue
        seen.add(token)
        out.append(token)
    return out


def resolve_text_with_variables(text, values):
    """Replace %var and %{var} placeholders with values."""
    s = str(text or "")
    data = dict(values or {})

    def _sub(match):
        key = str(match.group(1) or "").strip()
        return str(data.get(key, ""))

    return _VAR_RE.sub(_sub, s)


def _parse_grid_tokens(spec):
    out = []
    for part in str(spec or "").split(";"):
        tok = part.strip()
        if not tok:
            continue
        m = _GRID_TOKEN_RE.match(tok)
        if not m:
            continue
        mode = (m.group(1) or "t").lower()
        try:
            val = float((m.group(2) or "0").replace(",", "."))
        except Exception:
            val = 0.0
        is_percent = bool(m.group(3))
        out.append({"mode": mode, "value": float(val), "is_percent": is_percent})
    return out


def _col_sizes_from_tokens(tokens, total_width):
    if not tokens:
        return []
    total = max(1.0, float(total_width or 600.0))
    fixed_sum = 0.0
    rel_weights = []
    sizes = [0.0] * len(tokens)
    has_percent = False

    for i, tk in enumerate(tokens):
        mode = str(tk.get("mode", "t")).lower()
        val = float(tk.get("value", 0.0) or 0.0)
        if mode == "r":
            rel_weights.append((i, max(0.0, val)))
            continue
        if bool(tk.get("is_percent")):
            has_percent = True
        # mode t: fixed segment
        size = (total * val / 100.0) if tk.get("is_percent") else val
        size = max(0.0, float(size))
        sizes[i] = size
        fixed_sum += size

    remain = max(0.0, total - fixed_sum)
    if rel_weights:
        w_sum = sum(w for _, w in rel_weights) or 1.0
        for i, w in rel_weights:
            sizes[i] = remain * (w / w_sum)
    elif sizes and has_percent:
        # keep the total exactly at "total" if percent-based cols were used
        diff = total - sum(sizes)
        if abs(diff) > 1e-6:
            sizes[-1] = max(0.0, sizes[-1] + diff)

    return [max(0.0, float(x)) for x in sizes]


def _row_sizes_from_tokens(tokens):
    if not tokens:
        return []
    total = max(1.0, 10.0 * float(len(tokens)))
    fixed_sum = 0.0
    rel_weights = []
    sizes = [0.0] * len(tokens)
    has_percent = False

    for i, tk in enumerate(tokens):
        mode = str(tk.get("mode", "t")).lower()
        val = float(tk.get("value", 0.0) or 0.0)
        if mode == "r":
            rel_weights.append((i, max(0.0, val)))
            continue
        if bool(tk.get("is_percent")):
            has_percent = True
        size = (total * val / 100.0) if tk.get("is_percent") else val
        size = max(0.0, float(size))
        sizes[i] = size
        fixed_sum += size

    remain = max(0.0, total - fixed_sum)
    if rel_weights:
        w_sum = sum(w for _, w in rel_weights) or 1.0
        for i, w in rel_weights:
            sizes[i] = remain * (w / w_sum)
    elif sizes and has_percent:
        diff = total - sum(sizes)
        if abs(diff) > 1e-6:
            sizes[-1] = max(0.0, sizes[-1] + diff)
    return [max(0.0, float(x)) for x in sizes]


def parse_template_layout(xml_source, fields=None, preview_width=600.0, default_row_unit=10.0, cols_spec=None, rows_spec=None):
    """Parse grid geometry from template XML.

    Returns dict with:
    - col_sizes (natural units)
    - row_sizes (natural units)
    - natural_width
    - natural_height
    """
    fields = list(fields or [])
    max_col = 1
    max_row = 1
    for f in fields:
        c = int(f.get("col_idx", 0) or 0)
        r = int(f.get("row_idx", 0) or 0)
        cs = max(1, int(f.get("colspan", 1) or 1))
        rs = max(1, int(f.get("rowspan", 1) or 1))
        max_col = max(max_col, c + cs)
        max_row = max(max_row, r + rs)

    col_sizes = []
    row_sizes = []
    try:
        root = ET.fromstring(str(xml_source or ""))
        grid = root.find(".//grid")
        if grid is not None:
            cols_txt = str(cols_spec if cols_spec is not None else grid.attrib.get("cols", ""))
            rows_txt = str(rows_spec if rows_spec is not None else grid.attrib.get("rows", ""))
            col_sizes = _col_sizes_from_tokens(_parse_grid_tokens(cols_txt), float(preview_width or 600.0))
            row_sizes = _row_sizes_from_tokens(_parse_grid_tokens(rows_txt))
    except Exception:
        col_sizes = []
        row_sizes = []
    if cols_spec is not None and not col_sizes:
        col_sizes = _col_sizes_from_tokens(_parse_grid_tokens(cols_spec), float(preview_width or 600.0))
    if rows_spec is not None and not row_sizes:
        row_sizes = _row_sizes_from_tokens(_parse_grid_tokens(rows_spec))

    if not col_sizes:
        col_sizes = [float(preview_width or 600.0) / float(max(1, max_col))] * int(max(1, max_col))
    if not row_sizes:
        row_sizes = [float(default_row_unit or 10.0)] * int(max(1, max_row))

    # Extend to cover all field row/col indices if template grid is shorter.
    if len(col_sizes) < max_col:
        fallback = sum(col_sizes) / float(max(1, len(col_sizes))) if col_sizes else float(preview_width or 600.0) / float(max_col)
        col_sizes.extend([float(fallback)] * int(max_col - len(col_sizes)))
    if len(row_sizes) < max_row:
        fallback = sum(row_sizes) / float(max(1, len(row_sizes))) if row_sizes else float(default_row_unit or 10.0)
        row_sizes.extend([float(fallback)] * int(max_row - len(row_sizes)))

    natural_width = sum(col_sizes) if col_sizes else float(preview_width or 600.0)
    natural_height = sum(row_sizes) if row_sizes else float(default_row_unit or 10.0) * float(max(1, max_row))

    return {
        "col_sizes": [float(x) for x in col_sizes],
        "row_sizes": [float(x) for x in row_sizes],
        "natural_width": float(max(1e-6, natural_width)),
        "natural_height": float(max(1e-6, natural_height)),
    }


def parse_grid_specs(xml_source):
    try:
        root = ET.fromstring(str(xml_source or ""))
        grid = root.find(".//grid")
        if grid is None:
            return "", ""
        return str(grid.attrib.get("cols", "") or ""), str(grid.attrib.get("rows", "") or "")
    except Exception:
        return "", ""


def _normalize_editor_settings_payload(data):
    row = dict(data or {})
    out = {}
    try:
        sx = float(row.get("mm_scale_x", 1.0) or 1.0)
    except Exception:
        sx = 1.0
    try:
        sy = float(row.get("mm_scale_y", 1.0) or 1.0)
    except Exception:
        sy = 1.0
    out["mm_scale_x"] = max(0.01, min(100.0, sx))
    out["mm_scale_y"] = max(0.01, min(100.0, sy))
    try:
        unit = str(row.get("grid_unit", "mm") or "mm").strip().lower()
    except Exception:
        unit = "mm"
    if unit not in ("mm", "px"):
        unit = "mm"
    out["grid_unit"] = unit
    try:
        step = float(row.get("grid_step", 5.0) or 5.0)
    except Exception:
        step = 5.0
    out["grid_step"] = max(0.01, min(1000.0, step))
    try:
        out["grid_color"] = str(row.get("grid_color", "#9fb3c8") or "#9fb3c8")
    except Exception:
        out["grid_color"] = "#9fb3c8"
    try:
        out["show_grid"] = int(row.get("show_grid", 1) or 1)
    except Exception:
        out["show_grid"] = 1
    try:
        out["page_bg_color"] = str(row.get("page_bg_color", "#ffffff") or "#ffffff")
    except Exception:
        out["page_bg_color"] = "#ffffff"
    try:
        out["page_bg_alpha"] = int(row.get("page_bg_alpha", 0) or 0)
    except Exception:
        out["page_bg_alpha"] = 0
    out["page_bg_alpha"] = max(0, min(100, int(out.get("page_bg_alpha", 0) or 0)))
    try:
        out["bg_image_path"] = str(row.get("bg_image_path", "") or "")
    except Exception:
        out["bg_image_path"] = ""
    try:
        out["left_drawer_width"] = float(row.get("left_drawer_width", 383.0) or 383.0)
    except Exception:
        out["left_drawer_width"] = 383.0
    out["left_drawer_width"] = max(220.0, float(out.get("left_drawer_width", 383.0) or 383.0))
    try:
        out["workspace_scale_ratio"] = str(row.get("workspace_scale_ratio", "1:50") or "1:50")
    except Exception:
        out["workspace_scale_ratio"] = "1:50"
    try:
        out["workspace_page_format"] = str(row.get("workspace_page_format", "A4") or "A4")
    except Exception:
        out["workspace_page_format"] = "A4"
    try:
        out["workspace_units"] = str(row.get("workspace_units", "metric") or "metric")
    except Exception:
        out["workspace_units"] = "metric"
    try:
        out["workspace_orientation"] = str(row.get("workspace_orientation", "landscape") or "landscape")
    except Exception:
        out["workspace_orientation"] = "landscape"

    try:
        out["frame_margin_left"] = float(row.get("frame_margin_left", 5.0) or 5.0)
    except Exception:
        out["frame_margin_left"] = 5.0
    try:
        out["frame_margin_right"] = float(row.get("frame_margin_right", 5.0) or 5.0)
    except Exception:
        out["frame_margin_right"] = 5.0
    try:
        out["frame_margin_top"] = float(row.get("frame_margin_top", 5.0) or 5.0)
    except Exception:
        out["frame_margin_top"] = 5.0
    try:
        out["frame_margin_bottom"] = float(row.get("frame_margin_bottom", 5.0) or 5.0)
    except Exception:
        out["frame_margin_bottom"] = 5.0
    try:
        out["frame_line_px"] = float(row.get("frame_line_px", 1.0) or 1.0)
    except Exception:
        out["frame_line_px"] = 1.0
    try:
        out["frame_band_top"] = float(row.get("frame_band_top", 0.0) or 0.0)
    except Exception:
        out["frame_band_top"] = 0.0
    try:
        out["frame_band_right"] = float(row.get("frame_band_right", 0.0) or 0.0)
    except Exception:
        out["frame_band_right"] = 0.0
    try:
        out["frame_band_left"] = float(row.get("frame_band_left", 0.0) or 0.0)
    except Exception:
        out["frame_band_left"] = 0.0
    try:
        out["frame_band_bottom"] = float(row.get("frame_band_bottom", 0.0) or 0.0)
    except Exception:
        out["frame_band_bottom"] = 0.0
    try:
        out["frame_cols"] = int(row.get("frame_cols", 0) or 0)
    except Exception:
        out["frame_cols"] = 0
    try:
        out["frame_rows"] = int(row.get("frame_rows", 0) or 0)
    except Exception:
        out["frame_rows"] = 0
    try:
        out["frame_letter_max_x"] = int(row.get("frame_letter_max_x", 0) or 0)
    except Exception:
        out["frame_letter_max_x"] = 0
    try:
        out["frame_letter_manual"] = int(row.get("frame_letter_manual", 0) or 0)
    except Exception:
        out["frame_letter_manual"] = 0
    try:
        out["frame_letter_list"] = str(row.get("frame_letter_list", "") or "")
    except Exception:
        out["frame_letter_list"] = ""
    try:
        out["template_inside_frame"] = int(row.get("template_inside_frame", 0) or 0)
    except Exception:
        out["template_inside_frame"] = 0
    try:
        out["sheet_grid_on"] = int(row.get("sheet_grid_on", 0) or 0)
    except Exception:
        out["sheet_grid_on"] = 0
    try:
        out["sheet_grid_count"] = int(row.get("sheet_grid_count", 0) or 0)
    except Exception:
        out["sheet_grid_count"] = 0
    try:
        out["sheet_grid_color"] = str(row.get("sheet_grid_color", "#9fb3c8") or "#9fb3c8")
    except Exception:
        out["sheet_grid_color"] = "#9fb3c8"
    try:
        out["sheet_grid_master_color"] = str(row.get("sheet_grid_master_color", "#111111") or "#111111")
    except Exception:
        out["sheet_grid_master_color"] = "#111111"
    try:
        out["sheet_grid_sub_color"] = str(row.get("sheet_grid_sub_color", out.get("sheet_grid_color", "#9fb3c8")) or "#9fb3c8")
    except Exception:
        out["sheet_grid_sub_color"] = str(out.get("sheet_grid_color", "#9fb3c8") or "#9fb3c8")
    try:
        out["sheet_grid_master_width"] = float(row.get("sheet_grid_master_width", 1.25) or 1.25)
    except Exception:
        out["sheet_grid_master_width"] = 1.25
    try:
        out["sheet_grid_sub_width"] = float(row.get("sheet_grid_sub_width", 1.0) or 1.0)
    except Exception:
        out["sheet_grid_sub_width"] = 1.0
    try:
        out["sheet_grid_snap"] = int(row.get("sheet_grid_snap", 1) or 1)
    except Exception:
        out["sheet_grid_snap"] = 1
    try:
        out["show_vars"] = int(row.get("show_vars", 0) or 0)
    except Exception:
        out["show_vars"] = 0
    try:
        out["view_state_enabled"] = int(row.get("view_state_enabled", 1) or 1)
    except Exception:
        out["view_state_enabled"] = 1
    raw_layers = row.get("layers", [])
    if isinstance(raw_layers, str):
        try:
            raw_layers = json.loads(raw_layers)
        except Exception:
            raw_layers = []
    layers_out = []
    if isinstance(raw_layers, (list, tuple)):
        for raw in raw_layers:
            if isinstance(raw, dict):
                lid = str(raw.get("id", "") or "").strip()
                name = str(raw.get("name", "") or "").strip()
                try:
                    visible = 1 if int(raw.get("visible", 1)) else 0
                except Exception:
                    visible = 1
                try:
                    locked = 1 if int(raw.get("locked", 0) or 0) else 0
                except Exception:
                    locked = 0
            else:
                lid = ""
                name = str(raw or "").strip()
                visible = 1
                locked = 0
            if not name:
                continue
            if not lid:
                lid = ""
            layers_out.append({"id": lid, "name": name, "visible": visible, "locked": locked})
    out["layers"] = layers_out
    try:
        out["active_layer_id"] = str(row.get("active_layer_id", "") or "").strip()
    except Exception:
        out["active_layer_id"] = ""
    try:
        out["line_default_w"] = float(row.get("line_default_w", 1.5) or 1.5)
    except Exception:
        out["line_default_w"] = 1.5
    try:
        out["line_default_color"] = str(row.get("line_default_color", "#1f3f5f") or "#1f3f5f")
    except Exception:
        out["line_default_color"] = "#1f3f5f"
    try:
        out["line_default_fill"] = str(row.get("line_default_fill", "") or "")
    except Exception:
        out["line_default_fill"] = ""
    try:
        out["line_default_style"] = str(row.get("line_default_style", "solid") or "solid")
    except Exception:
        out["line_default_style"] = "solid"
    try:
        out["line_default_arrow_start"] = str(row.get("line_default_arrow_start", "none") or "none")
    except Exception:
        out["line_default_arrow_start"] = "none"
    try:
        out["line_default_arrow_end"] = str(row.get("line_default_arrow_end", "none") or "none")
    except Exception:
        out["line_default_arrow_end"] = "none"
    raw_favs = row.get("line_favorite_colors", [])
    if not isinstance(raw_favs, (list, tuple)):
        raw_favs = []
    favs = []
    for col in raw_favs:
        try:
            val = str(col or "").strip()
        except Exception:
            val = ""
        if val:
            favs.append(val)
    out["line_favorite_colors"] = favs

    out["frame_margin_left"] = max(0.0, min(200.0, out.get("frame_margin_left", 5.0)))
    out["frame_margin_right"] = max(0.0, min(200.0, out.get("frame_margin_right", 5.0)))
    out["frame_margin_top"] = max(0.0, min(200.0, out.get("frame_margin_top", 5.0)))
    out["frame_margin_bottom"] = max(0.0, min(200.0, out.get("frame_margin_bottom", 5.0)))
    out["frame_line_px"] = max(0.1, min(12.0, out.get("frame_line_px", 1.0)))
    out["frame_band_top"] = max(0.0, min(200.0, out.get("frame_band_top", 0.0)))
    out["frame_band_right"] = max(0.0, min(200.0, out.get("frame_band_right", 0.0)))
    out["frame_band_left"] = max(0.0, min(200.0, out.get("frame_band_left", 0.0)))
    out["frame_band_bottom"] = max(0.0, min(200.0, out.get("frame_band_bottom", 0.0)))
    out["frame_cols"] = max(0, min(100, int(out.get("frame_cols", 0) or 0)))
    out["frame_rows"] = max(0, min(100, int(out.get("frame_rows", 0) or 0)))
    out["frame_letter_max_x"] = 1 if int(out.get("frame_letter_max_x", 0) or 0) else 0
    out["show_grid"] = 1 if int(out.get("show_grid", 1) or 1) else 0
    out["frame_letter_manual"] = 1 if int(out.get("frame_letter_manual", 0) or 0) else 0
    out["template_inside_frame"] = 1 if int(out.get("template_inside_frame", 0) or 0) else 0
    out["sheet_grid_on"] = 1 if int(out.get("sheet_grid_on", 0) or 0) else 0
    out["sheet_grid_count"] = max(0, min(20, int(out.get("sheet_grid_count", 0) or 0)))
    out["sheet_grid_master_width"] = max(0.1, min(6.0, float(out.get("sheet_grid_master_width", 1.25) or 1.25)))
    out["sheet_grid_sub_width"] = max(0.1, min(6.0, float(out.get("sheet_grid_sub_width", 1.0) or 1.0)))
    out["sheet_grid_snap"] = 1 if int(out.get("sheet_grid_snap", 1) or 1) else 0
    out["show_vars"] = 1 if int(out.get("show_vars", 0) or 0) else 0
    out["view_state_enabled"] = 1 if int(out.get("view_state_enabled", 1) or 1) else 0
    out["line_default_w"] = max(0.1, min(8.0, float(out.get("line_default_w", 1.5) or 1.5)))
    return out


def parse_template_editor_settings(xml_source):
    """Read optional editor calibration settings from template XML.

    Stored in <information><sgk_editor_settings_json>...</...>.
    """
    try:
        root = ET.fromstring(str(xml_source or ""))
    except Exception:
        return {}
    info = root.find(".//information")
    if info is None:
        return {}
    node = info.find("sgk_editor_settings_json")
    if node is None:
        return {}
    raw = "".join(node.itertext()) if node is not None else ""
    if not str(raw or "").strip():
        return {}
    try:
        data = json.loads(raw)
    except Exception:
        return {}
    if not isinstance(data, dict):
        return {}
    return _normalize_editor_settings_payload(data)


def field_marker_key(field):
    return (
        int(field.get("row_idx", 0) or 0),
        int(field.get("col_idx", 0) or 0),
        max(1, int(field.get("rowspan", 1) or 1)),
        max(1, int(field.get("colspan", 1) or 1)),
        str(field.get("field_name", "") or "").strip().lower(),
    )


def parse_template_field_markers(xml_source):
    """Read optional text placement markers from template XML.

    Supported attrs on <field>:
    - text_dx / text-dx / text_x / text-x / xoff
    - text_dy / text-dy / text_y / text-y / yoff
    - text_margin / text-margin
    - text_halign / text-halign
    - text_valign / text-valign
    """
    out = {}
    try:
        root = ET.fromstring(str(xml_source or ""))
    except Exception:
        return out

    for idx, field_el in enumerate(root.findall(".//grid/field")):
        attrs = dict(field_el.attrib or {})
        row = {
            "row_idx": _to_int(attrs.get("row"), 0),
            "col_idx": _to_int(attrs.get("col"), 0),
            "rowspan": max(1, _to_int(attrs.get("rowspan"), 1)),
            "colspan": max(1, _to_int(attrs.get("colspan"), 1)),
            "field_name": (attrs.get("name") or "field_%03d" % (idx + 1)).strip(),
        }
        key = field_marker_key(row)
        marker = {
            "text_dx_mm": _to_float(
                attrs.get("text_dx")
                or attrs.get("text-dx")
                or attrs.get("text_x")
                or attrs.get("text-x")
                or attrs.get("xoff")
                or 0.0,
                default=0.0,
            ),
            "text_dy_mm": _to_float(
                attrs.get("text_dy")
                or attrs.get("text-dy")
                or attrs.get("text_y")
                or attrs.get("text-y")
                or attrs.get("yoff")
                or 0.0,
                default=0.0,
            ),
            "text_margin_mm": _to_float(
                attrs.get("text_margin")
                or attrs.get("text-margin")
                or 0.0,
                default=0.0,
            ),
            "text_halign": str(
                attrs.get("text_halign")
                or attrs.get("text-halign")
                or ""
            ).strip().lower(),
            "text_valign": str(
                attrs.get("text_valign")
                or attrs.get("text-valign")
                or ""
            ).strip().lower(),
        }
        out.setdefault(key, []).append(marker)
    return out


def _normalize_shape_payload(shapes):
    def _normalize_grid_cells(cells, rows, cols):
        out_cells = []
        for raw in cells or []:
            cell = dict(raw or {})
            try:
                r = _to_int(cell.get("row", 0), 0)
                c = _to_int(cell.get("col", 0), 0)
            except Exception:
                continue
            if r < 0 or c < 0 or r >= rows or c >= cols:
                continue
            rs = max(1, _to_int(cell.get("rowspan", 1), 1))
            cs = max(1, _to_int(cell.get("colspan", 1), 1))
            merged = cell.get("merged_into")
            merged_out = None
            if isinstance(merged, (list, tuple)) and len(merged) >= 2:
                try:
                    mr = _to_int(merged[0], -1)
                    mc = _to_int(merged[1], -1)
                except Exception:
                    mr, mc = -1, -1
                if mr >= 0 and mc >= 0:
                    merged_out = [int(mr), int(mc)]
            border_in = dict(cell.get("border") or {})

            def _border_side(side):
                info = dict(border_in.get(side) or {})
                try:
                    bw = max(0.0, min(10.0, _to_float(info.get("w", 0.3), 0.3)))
                except Exception:
                    bw = 0.3
                col = _normalize_hex_color(info.get("color", "#1f3f5f") or "#1f3f5f") or "#1f3f5f"
                return {"w": float(bw), "color": col}

            out_cells.append(
                {
                    "row": int(r),
                    "col": int(c),
                    "rowspan": int(rs),
                    "colspan": int(cs),
                    "text": str(cell.get("text", "") or ""),
                    "var": str(cell.get("var", "") or ""),
                    "align_h": str(cell.get("align_h", "left") or "left").strip().lower(),
                    "align_v": str(cell.get("align_v", "center") or "center").strip().lower(),
                    "font_size": max(1, min(200, _to_int(cell.get("font_size", 8), 8))),
                    "font_family": str(cell.get("font_family", "") or ""),
                    "bold": 1 if _to_bool_int(cell.get("bold", 0)) else 0,
                    "italic": 1 if _to_bool_int(cell.get("italic", 0)) else 0,
                    "bg_color": _normalize_hex_color(cell.get("bg_color", "") or ""),
                    "text_color": _normalize_hex_color(cell.get("text_color", "") or ""),
                    "border": {
                        "top": _border_side("top"),
                        "right": _border_side("right"),
                        "bottom": _border_side("bottom"),
                        "left": _border_side("left"),
                    },
                    "merged_into": merged_out,
                }
            )
        return out_cells

    def _rel(v, default=0.0):
        n = _to_float(v, default)
        if n != n:
            return float(default)
        return max(-1000.0, min(1000.0, float(n)))

    out = []
    for raw in shapes or []:
        row = dict(raw or {})
        kind = str(row.get("type", "") or "").strip().lower()
        if kind not in ("line", "rect", "ellipse", "polygon", "text", "table", "image"):
            continue
        item = {"type": kind}
        shape_gid = str(row.get("shape_group_id", "") or "").strip()
        if shape_gid:
            item["shape_group_id"] = shape_gid
        if kind == "line":
            item["x1_rel"] = _rel(row.get("x1_rel", 0.0), 0.0)
            item["y1_rel"] = _rel(row.get("y1_rel", 0.0), 0.0)
            item["x2_rel"] = _rel(row.get("x2_rel", 1.0), 1.0)
            item["y2_rel"] = _rel(row.get("y2_rel", 1.0), 1.0)
        else:
            item["x_rel"] = _rel(row.get("x_rel", 0.0), 0.0)
            item["y_rel"] = _rel(row.get("y_rel", 0.0), 0.0)
            item["w_rel"] = max(0.001, abs(_rel(row.get("w_rel", 0.1), 0.1)))
            item["h_rel"] = max(0.001, abs(_rel(row.get("h_rel", 0.1), 0.1)))
            if kind == "table":
                item["rows"] = max(1, min(200, _to_int(row.get("rows", 3), 3)))
                item["cols"] = max(1, min(200, _to_int(row.get("cols", 4), 4)))
                grid_cells = _normalize_grid_cells(row.get("grid_cells") or [], item["rows"], item["cols"])
                if grid_cells:
                    item["grid_cells"] = grid_cells
            if kind == "polygon":
                item["sides"] = max(3, min(24, _to_int(row.get("sides", 5), 5)))
            if kind == "image":
                item["image_path"] = str(row.get("image_path", "") or "")
        item["stroke"] = _normalize_hex_color(row.get("stroke", "#1f3f5f") or "#1f3f5f") or "#1f3f5f"
        item["fill"] = _normalize_hex_color(row.get("fill", "") or "")
        item["line_w"] = max(0.1, min(5.0, _to_float(row.get("line_w", 0.3), 0.3)))
        item["line_style"] = str(row.get("line_style", "solid") or "solid").strip().lower()
        item["arrow_start"] = str(row.get("arrow_start", "none") or "none").strip().lower()
        item["arrow_end"] = str(row.get("arrow_end", "none") or "none").strip().lower()
        item["text"] = str(row.get("text", "") or "")
        item["font_size"] = max(1, min(96, _to_int(row.get("font_size", 8), 8)))
        item["font_family"] = str(row.get("font_family", "") or "")
        item["bold"] = 1 if _to_bool_int(row.get("bold", 0)) else 0
        item["italic"] = 1 if _to_bool_int(row.get("italic", 0)) else 0
        item["align_h"] = str(row.get("align_h", "left") or "left").strip().lower()
        item["align_v"] = str(row.get("align_v", "top") or "top").strip().lower()
        item["locked"] = 1 if _to_bool_int(row.get("locked", 0)) else 0
        if row.get("lock_override", None) is None:
            item["lock_override"] = 1 if item["locked"] else 0
        else:
            item["lock_override"] = 1 if _to_bool_int(row.get("lock_override", 0)) else 0
        item["visible"] = 1 if _to_bool_int(row.get("visible", 1)) else 0
        item["visible_override"] = 1 if _to_bool_int(row.get("visible_override", 0)) else 0
        try:
            item["rot"] = float(row.get("rot", 0.0) or 0.0)
        except Exception:
            item["rot"] = 0.0
        item["layer_id"] = str(row.get("layer_id", "") or "").strip()
        item["uid"] = str(row.get("uid", "") or "").strip()
        out.append(item)
    # Ensure stable UIDs for solver references.
    seen = set()
    seq = 0
    for row in out:
        uid = str(row.get("uid", "") or "").strip()
        if uid and uid not in seen:
            seen.add(uid)
            if uid.lower().startswith("s"):
                try:
                    seq = max(seq, int(uid[1:]))
                except Exception:
                    pass
            continue
        seq += 1
        uid = "s%04d" % int(seq)
        while uid in seen:
            seq += 1
            uid = "s%04d" % int(seq)
        row["uid"] = uid
        seen.add(uid)
    return out


def _normalize_constraint_payload(constraints, shape_rows=None):
    valid_uids = set()
    for row in shape_rows or []:
        uid = str((row or {}).get("uid", "") or "").strip()
        if uid:
            valid_uids.add(uid)
    out = []
    for raw in constraints or []:
        row = dict(raw or {})
        ctype = str(row.get("type", "") or "").strip().lower()
        if not ctype:
            continue
        item = {"type": ctype}
        ok = True
        for key in ("a", "b", "line", "ellipse", "ref", "target"):
            if key in row:
                val = str(row.get(key, "") or "").strip()
                if val and valid_uids and val not in valid_uids:
                    ok = False
                item[key] = val
        for key in ("a_node", "b_node"):
            if key in row:
                item[key] = str(row.get(key, "") or "").strip().lower()
        if "angle" in row:
            item["angle"] = _to_float(row.get("angle", 0.0), 0.0)
        if "dist" in row:
            item["dist"] = _to_float(row.get("dist", 0.0), 0.0)
        if ok:
            out.append(item)
    return out


def parse_template_shapes(xml_source):
    try:
        root = ET.fromstring(str(xml_source or ""))
    except Exception:
        return []
    info = root.find(".//information")
    if info is None:
        return []
    node = info.find("sgk_shapes_json")
    if node is None:
        return []
    raw = "".join(node.itertext()) if node is not None else ""
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except Exception:
        return []
    if not isinstance(data, list):
        return []
    return _normalize_shape_payload(data)


def parse_template_constraints(xml_source, shape_rows=None):
    try:
        root = ET.fromstring(str(xml_source or ""))
    except Exception:
        return []
    info = root.find(".//information")
    if info is None:
        return []
    node = info.find("sgk_constraints_json")
    if node is None:
        return []
    raw = "".join(node.itertext()) if node is not None else ""
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except Exception:
        return []
    if not isinstance(data, list):
        return []
    return _normalize_constraint_payload(data, shape_rows=shape_rows or [])


def _parse_field(field_el, idx):
    attrs = dict(field_el.attrib or {})

    value_text = _pick_localized_text(field_el.find("value"))
    label_text = _pick_localized_text(field_el.find("label"))

    field_name = (attrs.get("name") or "").strip()
    if not field_name:
        vars_in_value = _extract_variables(value_text)
        if vars_in_value:
            field_name = vars_in_value[0]
    if not field_name:
        field_name = "field_%03d" % (idx + 1)

    return {
        "field_name": field_name,
        "row_idx": _to_int(attrs.get("row"), 0),
        "col_idx": _to_int(attrs.get("col"), 0),
        "rowspan": max(1, _to_int(attrs.get("rowspan"), 1)),
        "colspan": max(1, _to_int(attrs.get("colspan"), 1)),
        "align_h": (attrs.get("align") or "left").strip() or "left",
        "align_v": (attrs.get("valign") or "center").strip() or "center",
        "hadjust": (attrs.get("hadjust") or "false").strip().lower() or "false",
        "fontsize": _to_int(attrs.get("fontsize"), 8),
        "font_family": (attrs.get("font-family") or attrs.get("fontfamily") or attrs.get("font") or "").strip(),
        "bold": _to_bool_int(attrs.get("bold")),
        "italic": _to_bool_int(attrs.get("italic")),
        "label_text": label_text,
        "default_value": value_text,
        "text_color": _normalize_hex_color(
            attrs.get("textcolor")
            or attrs.get("text-color")
            or attrs.get("text_color")
            or ""
        ),
        "bg_color": _normalize_hex_color(
            attrs.get("bgcolor")
            or attrs.get("bg-color")
            or attrs.get("background")
            or attrs.get("background-color")
            or attrs.get("fill")
            or ""
        ),
        "bg_alpha": _clamp_bg_alpha(
            attrs.get("bgalpha")
            or attrs.get("bg-alpha")
            or attrs.get("fill-opacity")
            or attrs.get("opacity")
            or 0
        ),
    }


def parse_titleblock_text(xml_text, source_name="<memory>"):
    root = ET.fromstring(xml_text)
    name = (root.attrib.get("name") or root.attrib.get("title") or Path(source_name).stem).strip() or Path(source_name).stem

    fields = []
    vars_seen = []
    vars_set = set()
    for idx, field_el in enumerate(root.findall(".//grid/field")):
        row = _parse_field(field_el, idx)
        fields.append(row)
        for token in _extract_variables(row.get("default_value", "")):
            if token in vars_set:
                continue
            vars_set.add(token)
            vars_seen.append(token)

    return {
        "name": name,
        "fields": fields,
        "variables": vars_seen,
    }


def parse_titleblock_file(path):
    p = Path(path)
    xml_text = p.read_text(encoding="utf-8", errors="replace")
    parsed = parse_titleblock_text(xml_text, source_name=p.name)
    parsed.update(
        {
            "path": str(p),
            "file": p.name,
            "source_file": p.name,
            "xml_source": xml_text,
            "xml_hash": hashlib.sha256(xml_text.encode("utf-8")).hexdigest(),
        }
    )
    return parsed


def scan_titleblock_folder(folder_path):
    folder = Path(folder_path)
    out = {"items": [], "errors": []}
    if not folder.is_dir():
        out["errors"].append("Ordner nicht gefunden: %s" % folder)
        return out

    for p in sorted(folder.glob("*.titleblock")):
        try:
            item = parse_titleblock_file(p)
            out["items"].append(
                {
                    "path": item["path"],
                    "file": item["file"],
                    "name": item["name"],
                    "xml_hash": item["xml_hash"],
                    "field_count": len(item.get("fields", [])),
                    "variables": list(item.get("variables", [])),
                }
            )
        except Exception as e:
            out["errors"].append("%s: %s" % (p.name, e))
    return out


def inspect_titleblock_tables(conn):
    with conn.cursor() as cur:
        cur.execute("SHOW TABLES LIKE 'sgk_elec_titleblock%'")
        rows = cur.fetchall() or []
        tables = []
        for row in rows:
            v = _row_first_value(row)
            if v:
                tables.append(str(v))

        counts = {}
        for table in tables:
            try:
                cur.execute("SELECT COUNT(*) AS n FROM `%s`" % table.replace("`", ""))
                row = cur.fetchone() or {}
                n = row.get("n") if isinstance(row, dict) else (row[0] if row else 0)
                counts[table] = int(n or 0)
            except Exception:
                counts[table] = None

    missing = [t for t in REQUIRED_TABLES if t not in tables]
    return {
        "tables_found": tables,
        "missing": missing,
        "counts": counts,
        "ok": not missing,
    }


def ensure_logo_table(conn):
    """Create logo management table if it does not exist."""
    sql = (
        "CREATE TABLE IF NOT EXISTS %s ("
        "id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,"
        "name VARCHAR(255) NOT NULL,"
        "mime_type VARCHAR(64) NOT NULL DEFAULT 'image/svg+xml',"
        "image_blob LONGBLOB NOT NULL,"
        "image_hash CHAR(64) NOT NULL,"
        "is_active TINYINT(1) NOT NULL DEFAULT 1,"
        "created_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP,"
        "updated_at TIMESTAMP NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,"
        "INDEX idx_titleblock_logo_name (name),"
        "INDEX idx_titleblock_logo_hash (image_hash)"
        ") ENGINE=InnoDB DEFAULT CHARSET=utf8mb4"
    ) % LOGO_TABLE
    with conn.cursor() as cur:
        cur.execute(sql)
    try:
        conn.commit()
    except Exception:
        pass


def ensure_field_style_columns(conn):
    """Ensure optional style columns on titleblock field table."""
    col_defs = (
        ("bg_color", "VARCHAR(16) NOT NULL DEFAULT ''"),
        ("bg_alpha", "TINYINT UNSIGNED NOT NULL DEFAULT 0"),
        ("text_color", "VARCHAR(16) NOT NULL DEFAULT ''"),
    )
    try:
        with conn.cursor() as cur:
            cur.execute("SHOW COLUMNS FROM `%s`" % FIELD_TABLE)
            rows = cur.fetchall() or []
            existing = set()
            for row in rows:
                if isinstance(row, dict):
                    existing.add(str(row.get("Field", "") or ""))
                elif row:
                    existing.add(str(row[0] or ""))
            for col_name, col_sql in col_defs:
                if col_name in existing:
                    continue
                try:
                    cur.execute("ALTER TABLE `%s` ADD COLUMN %s %s" % (FIELD_TABLE, col_name, col_sql))
                except Exception:
                    pass
    except Exception:
        return
    try:
        conn.commit()
    except Exception:
        pass


def list_templates(conn):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT id, name, source_file, xml_hash, created_at, updated_at "
            "FROM %s ORDER BY updated_at DESC, id DESC" % TEMPLATE_TABLE
        )
        rows = cur.fetchall() or []
    out = []
    for row in rows:
        if isinstance(row, dict):
            out.append(dict(row))
        else:
            out.append({"id": row[0], "name": row[1], "source_file": row[2], "xml_hash": row[3]})
    return out


def get_template(conn, template_id):
    with conn.cursor() as cur:
        cur.execute(
            "SELECT id, name, source_file, xml_source, xml_hash, created_at, updated_at "
            "FROM %s WHERE id=%%s LIMIT 1" % TEMPLATE_TABLE,
            (int(template_id),),
        )
        row = cur.fetchone()
    if not row:
        return None
    if isinstance(row, dict):
        return dict(row)
    return {"id": row[0], "name": row[1], "source_file": row[2], "xml_source": row[3], "xml_hash": row[4]}


def get_template_fields(conn, template_id):
    ensure_field_style_columns(conn)
    with conn.cursor() as cur:
        try:
            cur.execute(
                "SELECT id, template_id, field_name, row_idx, col_idx, rowspan, colspan, align_h, align_v, hadjust, "
                "fontsize, font_family, bold, italic, label_text, default_value, bg_color, bg_alpha, text_color "
                "FROM %s WHERE template_id=%%s ORDER BY row_idx, col_idx, id" % FIELD_TABLE,
                (int(template_id),),
            )
            has_style_cols = True
        except Exception:
            cur.execute(
                "SELECT id, template_id, field_name, row_idx, col_idx, rowspan, colspan, align_h, align_v, hadjust, "
                "fontsize, font_family, bold, italic, label_text, default_value "
                "FROM %s WHERE template_id=%%s ORDER BY row_idx, col_idx, id" % FIELD_TABLE,
                (int(template_id),),
            )
            has_style_cols = False
        rows = cur.fetchall() or []
    out = []
    for row in rows:
        if isinstance(row, dict):
            data = dict(row)
            if not has_style_cols:
                data.setdefault("bg_color", "")
                data.setdefault("bg_alpha", 0)
                data.setdefault("text_color", "")
            out.append(data)
        else:
            base = {
                "id": row[0],
                "template_id": row[1],
                "field_name": row[2],
                "row_idx": row[3],
                "col_idx": row[4],
                "rowspan": row[5],
                "colspan": row[6],
                "align_h": row[7],
                "align_v": row[8],
                "hadjust": row[9],
                "fontsize": row[10],
                "font_family": row[11],
                "bold": row[12],
                "italic": row[13],
                "label_text": row[14],
                "default_value": row[15],
                "bg_color": "",
                "bg_alpha": 0,
                "text_color": "",
            }
            if has_style_cols and len(row) >= 19:
                base["bg_color"] = row[16]
                base["bg_alpha"] = row[17]
                base["text_color"] = row[18]
            out.append(base)
    return out


def list_template_variables(conn, template_id):
    fields = get_template_fields(conn, template_id)
    seen = set()
    out = []
    for field in fields:
        text = field.get("default_value", "") or ""
        for token in _extract_variables(text):
            key = str(token).strip()
            if not key or key in seen:
                continue
            seen.add(key)
            out.append(key)
    return out


def template_height_mm(conn, template_id, default_mm=35.0):
    tpl = get_template(conn, template_id)
    if tpl is None:
        return float(default_mm)

    xml_source = tpl.get("xml_source") or ""
    try:
        layout = parse_template_layout(xml_source, fields=get_template_fields(conn, template_id), preview_width=600.0, default_row_unit=10.0)
        h = float(layout.get("natural_height", 0.0) or 0.0)
        if h > 0:
            return max(8.0, min(h, 140.0))
    except Exception:
        pass

    fields = get_template_fields(conn, template_id)
    if not fields:
        return float(default_mm)
    max_row = 1
    for f in fields:
        row = int(f.get("row_idx", 0) or 0)
        rowspan = int(f.get("rowspan", 1) or 1)
        max_row = max(max_row, row + max(1, rowspan))
    return max(8.0, min(float(max_row) * 10.0, 140.0))


def _build_simple_xml(name, fields, cols_spec=None, rows_spec=None, shapes=None, constraints=None, editor_settings=None):
    max_row = 1
    max_col = 1
    for field in fields:
        row = int(field.get("row_idx", 0) or 0)
        col = int(field.get("col_idx", 0) or 0)
        rowspan = int(field.get("rowspan", 1) or 1)
        colspan = int(field.get("colspan", 1) or 1)
        max_row = max(max_row, row + max(1, rowspan))
        max_col = max(max_col, col + max(1, colspan))

    if cols_spec:
        cols = str(cols_spec).strip()
    else:
        pct = 100.0 / float(max(1, max_col))
        cols = ";".join(["t%.6f%%" % pct for _ in range(max_col)]) + ";"
    if rows_spec:
        rows = str(rows_spec).strip()
    else:
        rows = ";".join(["10"] * max_row) + ";"
    if not cols.endswith(";"):
        cols += ";"
    if not rows.endswith(";"):
        rows += ";"
    root = ET.Element("titleblocktemplate", {"name": str(name or "Template")})
    info = ET.SubElement(root, "information")
    norm_shapes = _normalize_shape_payload(shapes or [])
    norm_constraints = _normalize_constraint_payload(constraints or [], shape_rows=norm_shapes)
    if norm_shapes:
        node = ET.SubElement(info, "sgk_shapes_json")
        node.text = json.dumps(norm_shapes, ensure_ascii=True, separators=(",", ":"))
    if norm_constraints:
        cnode = ET.SubElement(info, "sgk_constraints_json")
        cnode.text = json.dumps(norm_constraints, ensure_ascii=True, separators=(",", ":"))
    if isinstance(editor_settings, dict):
        settings = _normalize_editor_settings_payload(editor_settings)
        snode = ET.SubElement(info, "sgk_editor_settings_json")
        snode.text = json.dumps(settings, ensure_ascii=True, separators=(",", ":"))
    ET.SubElement(root, "logos")
    grid = ET.SubElement(root, "grid", {"cols": cols, "rows": rows})

    for field in fields:
        attrs = {
            "row": str(int(field.get("row_idx", 0) or 0)),
            "col": str(int(field.get("col_idx", 0) or 0)),
            "rowspan": str(max(1, int(field.get("rowspan", 1) or 1))),
            "colspan": str(max(1, int(field.get("colspan", 1) or 1))),
            "name": str(field.get("field_name", "") or ""),
            "align": str(field.get("align_h", "left") or "left"),
            "valign": str(field.get("align_v", "center") or "center"),
            "hadjust": str(field.get("hadjust", "false") or "false"),
            "fontsize": str(int(field.get("fontsize", 8) or 8)),
            "bold": str(int(field.get("bold", 0) or 0)),
            "italic": str(int(field.get("italic", 0) or 0)),
            "displaylabel": "false",
        }
        if str(field.get("font_family", "")).strip():
            attrs["font-family"] = str(field.get("font_family")).strip()
        bg_color = _normalize_hex_color(field.get("bg_color", ""))
        bg_alpha = _clamp_bg_alpha(field.get("bg_alpha", 0), default=0)
        if bg_color:
            attrs["bgcolor"] = bg_color
        if bg_alpha > 0:
            attrs["bgalpha"] = str(int(bg_alpha))
        text_color = _normalize_hex_color(field.get("text_color", "") or "")
        if text_color:
            attrs["textcolor"] = text_color
        text_dx = _to_float(field.get("text_dx_mm", 0.0), default=0.0)
        text_dy = _to_float(field.get("text_dy_mm", 0.0), default=0.0)
        text_margin = _to_float(field.get("text_margin_mm", 0.0), default=0.0)
        text_halign = str(field.get("text_halign", "") or "").strip().lower()
        text_valign = str(field.get("text_valign", "") or "").strip().lower()
        if abs(text_dx) > 1e-9:
            attrs["text_dx"] = str(text_dx)
        if abs(text_dy) > 1e-9:
            attrs["text_dy"] = str(text_dy)
        if abs(text_margin) > 1e-9:
            attrs["text_margin"] = str(text_margin)
        if text_halign in ("left", "center", "centre", "right"):
            attrs["text_halign"] = text_halign
        if text_valign in ("top", "center", "centre", "mid", "bottom"):
            attrs["text_valign"] = text_valign

        node = ET.SubElement(grid, "field", attrs)
        value_node = ET.SubElement(node, "value")
        tr_val = ET.SubElement(value_node, "translation", {"lang": "en"})
        tr_val.text = str(field.get("default_value", "") or "")
        label_node = ET.SubElement(node, "label")
        tr_lbl = ET.SubElement(label_node, "translation", {"lang": "en"})
        tr_lbl.text = str(field.get("label_text", "") or "")

    return ET.tostring(root, encoding="unicode")


def _normalize_field_payload(fields):
    out = []
    for idx, item in enumerate(fields or []):
        row = dict(item or {})
        row["field_name"] = str(row.get("field_name", "field_%03d" % (idx + 1)) or "field_%03d" % (idx + 1))
        row["row_idx"] = int(row.get("row_idx", 0) or 0)
        row["col_idx"] = int(row.get("col_idx", 0) or 0)
        row["rowspan"] = max(1, int(row.get("rowspan", 1) or 1))
        row["colspan"] = max(1, int(row.get("colspan", 1) or 1))
        row["align_h"] = str(row.get("align_h", "left") or "left")
        row["align_v"] = str(row.get("align_v", "center") or "center")
        row["hadjust"] = str(row.get("hadjust", "false") or "false")
        row["fontsize"] = max(1, int(row.get("fontsize", 8) or 8))
        row["font_family"] = str(row.get("font_family", "") or "")
        row["bold"] = int(1 if int(row.get("bold", 0) or 0) else 0)
        row["italic"] = int(1 if int(row.get("italic", 0) or 0) else 0)
        row["label_text"] = str(row.get("label_text", "") or "")
        row["default_value"] = str(row.get("default_value", "") or "")
        row["bg_color"] = _normalize_hex_color(row.get("bg_color", "") or "")
        row["bg_alpha"] = _clamp_bg_alpha(row.get("bg_alpha", 0), default=0)
        row["text_color"] = _normalize_hex_color(row.get("text_color", "") or "")
        row["text_dx_mm"] = _to_float(row.get("text_dx_mm", 0.0), default=0.0)
        row["text_dy_mm"] = _to_float(row.get("text_dy_mm", 0.0), default=0.0)
        row["text_margin_mm"] = _to_float(row.get("text_margin_mm", 0.0), default=0.0)
        row["text_halign"] = str(row.get("text_halign", "") or "").strip().lower()
        row["text_valign"] = str(row.get("text_valign", "") or "").strip().lower()
        out.append(row)
    return out


def _template_name_exists(cur, name):
    cur.execute("SELECT id FROM %s WHERE name=%%s LIMIT 1" % TEMPLATE_TABLE, (str(name or ""),))
    row = cur.fetchone()
    if isinstance(row, dict):
        return bool(row.get("id"))
    return bool(row[0]) if row else False


def _unique_template_name(cur, desired_name, fallback_name="Template"):
    base = str(desired_name or fallback_name or "Template").strip() or "Template"
    if not _template_name_exists(cur, base):
        return base
    for i in range(2, 5000):
        candidate = "%s_rev%d" % (base, i)
        if not _template_name_exists(cur, candidate):
            return candidate
    stamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    return "%s_rev_%s" % (base, stamp)


def _template_name_exists_other(cur, name, exclude_template_id):
    cur.execute(
        "SELECT id FROM %s WHERE name=%%s AND id<>%%s LIMIT 1" % TEMPLATE_TABLE,
        (str(name or ""), int(exclude_template_id or 0)),
    )
    row = cur.fetchone()
    if isinstance(row, dict):
        return bool(row.get("id"))
    return bool(row[0]) if row else False


def _unique_template_name_excluding(cur, desired_name, exclude_template_id, fallback_name="Template"):
    base = str(desired_name or fallback_name or "Template").strip() or "Template"
    if not _template_name_exists_other(cur, base, exclude_template_id):
        return base
    for i in range(2, 5000):
        candidate = "%s_rev%d" % (base, i)
        if not _template_name_exists_other(cur, candidate, exclude_template_id):
            return candidate
    stamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    return "%s_rev_%s" % (base, stamp)


def save_template_original(
    conn,
    template_id,
    name,
    fields,
    imported_from="TemplateEditor",
    cols_spec=None,
    rows_spec=None,
    shapes=None,
    constraints=None,
    editor_settings=None,
):
    """Overwrite an existing template row + fields in-place."""
    ensure_field_style_columns(conn)
    base = get_template(conn, template_id)
    if base is None:
        raise RuntimeError("Template nicht gefunden: %s" % template_id)

    norm_fields = _normalize_field_payload(fields)
    norm_shapes = _normalize_shape_payload(shapes or [])
    norm_constraints = _normalize_constraint_payload(constraints or [], shape_rows=norm_shapes)
    with conn.cursor() as cur:
        safe_name = _unique_template_name_excluding(
            cur,
            str(name or base.get("name", "Template")),
            exclude_template_id=int(template_id),
            fallback_name=str(base.get("name", "Template")),
        )
        xml_source = _build_simple_xml(
            safe_name,
            norm_fields,
            cols_spec=cols_spec,
            rows_spec=rows_spec,
            shapes=norm_shapes,
            constraints=norm_constraints,
            editor_settings=editor_settings,
        )
        xml_hash = hashlib.sha256(xml_source.encode("utf-8")).hexdigest()
        cur.execute(
            "UPDATE %s SET name=%%s, xml_source=%%s, xml_hash=%%s WHERE id=%%s" % TEMPLATE_TABLE,
            (safe_name, xml_source, xml_hash, int(template_id)),
        )
        _replace_fields(cur, int(template_id), norm_fields)
        _write_import_log(
            cur,
            int(template_id),
            imported_from,
            "mode=overwrite; fields=%s; shapes=%s; constraints=%s; payload=%s"
            % (
                len(norm_fields),
                len(norm_shapes),
                len(norm_constraints),
                json.dumps({"template_id": int(template_id)}, ensure_ascii=True),
            ),
        )
    try:
        conn.commit()
    except Exception:
        pass
    return {
        "template_id": int(template_id),
        "xml_hash": xml_hash,
        "field_count": len(norm_fields),
        "shape_count": len(norm_shapes),
        "constraint_count": len(norm_constraints),
        "name": safe_name,
    }


def save_template_revision(
    conn,
    base_template_id,
    new_name,
    fields,
    imported_from="TemplateEditor",
    cols_spec=None,
    rows_spec=None,
    shapes=None,
    constraints=None,
    editor_settings=None,
):
    ensure_field_style_columns(conn)
    base = get_template(conn, base_template_id)
    if base is None:
        raise RuntimeError("Template nicht gefunden: %s" % base_template_id)

    norm_fields = _normalize_field_payload(fields)
    norm_shapes = _normalize_shape_payload(shapes or [])
    norm_constraints = _normalize_constraint_payload(constraints or [], shape_rows=norm_shapes)
    stamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    source_file = "rev_%s_%s.titleblock" % (int(base_template_id), stamp)

    with conn.cursor() as cur:
        template_name = _unique_template_name(
            cur,
            str(new_name or base.get("name", "Template")),
            fallback_name=str(base.get("name", "Template")),
        )
        xml_source = _build_simple_xml(
            template_name,
            norm_fields,
            cols_spec=cols_spec,
            rows_spec=rows_spec,
            shapes=norm_shapes,
            constraints=norm_constraints,
            editor_settings=editor_settings,
        )
        xml_hash = hashlib.sha256(xml_source.encode("utf-8")).hexdigest()
        cur.execute(
            "INSERT INTO %s (name, source_file, xml_source, xml_hash) VALUES (%%s, %%s, %%s, %%s)" % TEMPLATE_TABLE,
            (template_name, source_file, xml_source, xml_hash),
        )
        new_id = int(getattr(cur, "lastrowid", 0) or 0)
        _replace_fields(cur, new_id, norm_fields)
        _write_import_log(
            cur,
            new_id,
            imported_from,
            "revision_from=%s; fields=%s; shapes=%s; constraints=%s; payload=%s"
            % (
                int(base_template_id),
                len(norm_fields),
                len(norm_shapes),
                len(norm_constraints),
                json.dumps({"base": int(base_template_id), "new_id": new_id}, ensure_ascii=True),
            ),
        )
    try:
        conn.commit()
    except Exception:
        pass
    return {
        "template_id": new_id,
        "xml_hash": xml_hash,
        "field_count": len(norm_fields),
        "shape_count": len(norm_shapes),
        "constraint_count": len(norm_constraints),
        "name": template_name,
    }


def delete_template(conn, template_id):
    tid = int(template_id or 0)
    if tid <= 0:
        return False
    with conn.cursor() as cur:
        cur.execute("DELETE FROM %s WHERE template_id=%%s" % FIELD_TABLE, (tid,))
        cur.execute("DELETE FROM %s WHERE template_id=%%s" % IMPORT_LOG_TABLE, (tid,))
        cur.execute("DELETE FROM %s WHERE id=%%s" % TEMPLATE_TABLE, (tid,))
    try:
        conn.commit()
    except Exception:
        pass
    return True


def rename_template(conn, template_id, new_name):
    tid = int(template_id or 0)
    if tid <= 0:
        raise RuntimeError("Ungueltige Template-ID")
    base = get_template(conn, tid)
    if base is None:
        raise RuntimeError("Template nicht gefunden")
    with conn.cursor() as cur:
        name = _unique_template_name_excluding(
            cur,
            str(new_name or base.get("name", "Template")),
            exclude_template_id=tid,
            fallback_name=str(base.get("name", "Template")),
        )
        cur.execute("UPDATE %s SET name=%%s WHERE id=%%s" % TEMPLATE_TABLE, (name, tid))
    try:
        conn.commit()
    except Exception:
        pass
    return {"template_id": tid, "name": name}


def create_template(
    conn,
    name,
    fields=None,
    imported_from="TemplateCreator",
    cols_spec=None,
    rows_spec=None,
    shapes=None,
    constraints=None,
    editor_settings=None,
):
    ensure_field_style_columns(conn)
    norm_fields = _normalize_field_payload(fields or [])
    norm_shapes = _normalize_shape_payload(shapes or [])
    norm_constraints = _normalize_constraint_payload(constraints or [], shape_rows=norm_shapes)
    with conn.cursor() as cur:
        safe_name = _unique_template_name(cur, str(name or "Template"), fallback_name="Template")
        xml_source = _build_simple_xml(
            safe_name,
            norm_fields,
            cols_spec=cols_spec,
            rows_spec=rows_spec,
            shapes=norm_shapes,
            constraints=norm_constraints,
            editor_settings=editor_settings,
        )
        xml_hash = hashlib.sha256(xml_source.encode("utf-8")).hexdigest()
        stamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        source_file = "new_%s.titleblock" % stamp
        cur.execute(
            "INSERT INTO %s (name, source_file, xml_source, xml_hash) VALUES (%%s, %%s, %%s, %%s)" % TEMPLATE_TABLE,
            (safe_name, source_file, xml_source, xml_hash),
        )
        new_id = int(getattr(cur, "lastrowid", 0) or 0)
        _replace_fields(cur, new_id, norm_fields)
        _write_import_log(
            cur,
            new_id,
            imported_from,
            "mode=create; fields=%s; shapes=%s; constraints=%s; payload=%s"
            % (
                len(norm_fields),
                len(norm_shapes),
                len(norm_constraints),
                json.dumps({"template_id": int(new_id)}, ensure_ascii=True),
            ),
        )
    try:
        conn.commit()
    except Exception:
        pass
    return {
        "template_id": new_id,
        "name": safe_name,
        "xml_hash": xml_hash,
        "field_count": len(norm_fields),
        "shape_count": len(norm_shapes),
        "constraint_count": len(norm_constraints),
    }


def _upsert_template(cur, name, source_file, xml_source, xml_hash):
    cur.execute(
        "SELECT id FROM %s WHERE xml_hash=%%s LIMIT 1" % TEMPLATE_TABLE,
        (xml_hash,),
    )
    row = cur.fetchone()
    template_id = row.get("id") if isinstance(row, dict) else (row[0] if row else None)

    if template_id is None:
        cur.execute(
            "SELECT id FROM %s WHERE source_file=%%s LIMIT 1" % TEMPLATE_TABLE,
            (source_file,),
        )
        row = cur.fetchone()
        template_id = row.get("id") if isinstance(row, dict) else (row[0] if row else None)

    if template_id is None:
        cur.execute(
            "INSERT INTO %s (name, source_file, xml_source, xml_hash) VALUES (%%s, %%s, %%s, %%s)" % TEMPLATE_TABLE,
            (name, source_file, xml_source, xml_hash),
        )
        return int(getattr(cur, "lastrowid", 0) or 0), "inserted"

    cur.execute(
        "UPDATE %s SET name=%%s, source_file=%%s, xml_source=%%s, xml_hash=%%s WHERE id=%%s" % TEMPLATE_TABLE,
        (name, source_file, xml_source, xml_hash, int(template_id)),
    )
    return int(template_id), "updated"


def _replace_fields(cur, template_id, fields):
    cur.execute(
        "DELETE FROM %s WHERE template_id=%%s" % FIELD_TABLE,
        (int(template_id),),
    )

    if not fields:
        return

    sql_with_style = (
        "INSERT INTO %s (template_id, field_name, row_idx, col_idx, rowspan, colspan, align_h, align_v, hadjust, "
        "fontsize, font_family, bold, italic, label_text, default_value, bg_color, bg_alpha, text_color) "
        "VALUES (%%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s)"
    ) % FIELD_TABLE
    sql_legacy = (
        "INSERT INTO %s (template_id, field_name, row_idx, col_idx, rowspan, colspan, align_h, align_v, hadjust, "
        "fontsize, font_family, bold, italic, label_text, default_value) "
        "VALUES (%%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s, %%s)"
    ) % FIELD_TABLE

    for item in fields:
        params = (
            int(template_id),
            item.get("field_name", ""),
            int(item.get("row_idx", 0)),
            int(item.get("col_idx", 0)),
            int(item.get("rowspan", 1)),
            int(item.get("colspan", 1)),
            item.get("align_h", "left"),
            item.get("align_v", "center"),
            item.get("hadjust", "false"),
            int(item.get("fontsize", 8)),
            item.get("font_family", ""),
            int(item.get("bold", 0)),
            int(item.get("italic", 0)),
            item.get("label_text", ""),
            item.get("default_value", ""),
            _normalize_hex_color(item.get("bg_color", "") or ""),
            _clamp_bg_alpha(item.get("bg_alpha", 0), default=0),
            _normalize_hex_color(item.get("text_color", "") or ""),
        )
        try:
            cur.execute(sql_with_style, params)
        except Exception:
            cur.execute(sql_legacy, params[:15])


def _write_import_log(cur, template_id, imported_from, note):
    cur.execute(
        "INSERT INTO %s (template_id, imported_from, note) VALUES (%%s, %%s, %%s)" % IMPORT_LOG_TABLE,
        (int(template_id), imported_from, note),
    )


def import_titleblock_file(cur, file_path, imported_from="LibraryManager"):
    parsed = parse_titleblock_file(file_path)
    template_id, mode = _upsert_template(
        cur,
        name=parsed["name"],
        source_file=parsed["source_file"],
        xml_source=parsed["xml_source"],
        xml_hash=parsed["xml_hash"],
    )
    _replace_fields(cur, template_id, parsed.get("fields", []))
    _write_import_log(
        cur,
        template_id,
        imported_from,
        "mode=%s; fields=%d; hash=%s" % (mode, len(parsed.get("fields", [])), parsed["xml_hash"]),
    )
    return {
        "file": parsed["file"],
        "status": "ok",
        "mode": mode,
        "template_id": template_id,
        "field_count": len(parsed.get("fields", [])),
    }


def import_titleblock_folder(conn, folder_path, imported_from="LibraryManager"):
    ensure_field_style_columns(conn)
    info = inspect_titleblock_tables(conn)
    if info.get("missing"):
        raise RuntimeError("Fehlende Tabellen: %s" % ", ".join(info["missing"]))

    folder = Path(folder_path)
    if not folder.is_dir():
        raise RuntimeError("Ordner nicht gefunden: %s" % folder)

    files = sorted(folder.glob("*.titleblock"))
    summary = {"ok": 0, "failed": 0, "results": []}

    with conn.cursor() as cur:
        for p in files:
            try:
                result = import_titleblock_file(cur, p, imported_from=imported_from)
                summary["ok"] += 1
                summary["results"].append(result)
            except Exception as e:
                summary["failed"] += 1
                summary["results"].append(
                    {
                        "file": p.name,
                        "status": "error",
                        "error": str(e),
                    }
                )
    try:
        conn.commit()
    except Exception:
        pass
    return summary
