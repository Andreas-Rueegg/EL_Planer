# -*- coding: utf-8 -*-
"""Multiline Tool V2 engine (calculation and matching logic)."""

from __future__ import annotations

import math

try:
    from PySide2 import QtCore, QtGui, QtWidgets
except Exception:
    from PySide6 import QtCore, QtGui, QtWidgets  # type: ignore


_ARROW_STYLE_KEYS = (
    "none",
    "dot",
    "circle",
    "square",
    "square_filled",
    "open",
    "arrow",
    "chevron",
    "chevron_filled",
    "cross",
    "slash",
    "flag",
)


class SGKMultilineV2Engine:
    def __init__(self, host):
        self.h = host

    def _quick_id(self, row, fallback_index=0):
        try:
            qk = str((row or {}).get("_ml_quick_id", "") or "").strip()
        except Exception:
            qk = ""
        if qk:
            return str(qk)
        try:
            qk = str((row or {}).get("_ml_quick_key", "") or "").strip()
        except Exception:
            qk = ""
        if qk:
            return str(qk)
        return str(self._line_map_name(row, fallback_index=fallback_index))

    def on_tool_selected(self):
        self.h._multiline_v2_orientation_mode = "horizontal"
        self.h._multiline_v2_vertical_reverse = False

    def _refresh_prestart_from_last_mouse(self):
        try:
            if str(getattr(self.h, "_shape_draw_mode", "select") or "select") != "multiline_v2":
                return
            if bool(getattr(self.h, "_shape_drag", None)) or bool(getattr(self.h, "_shape_drawing", None)):
                return
            pt = getattr(self.h, "_last_mouse_scene_pt", None)
            if pt is None:
                self.h._redraw_preview()
                return
            self.move_prestart(QtCore.QPointF(pt))
        except Exception:
            try:
                self.h._redraw_preview()
            except Exception:
                pass

    def handle_key_press(self, event):
        try:
            key = int(event.key())
        except Exception:
            return False
        if key == int(QtCore.Qt.Key_Shift):
            try:
                if bool(event.isAutoRepeat()):
                    return True
            except Exception:
                pass
            cur = str(getattr(self.h, "_multiline_v2_orientation_mode", "horizontal") or "horizontal").strip().lower()
            self.h._multiline_v2_orientation_mode = "vertical" if cur == "horizontal" else "horizontal"
            try:
                self.h._runtime_debug.emit("runtime.multiline_v2.orientation.toggle", str(self.h._multiline_v2_orientation_mode))
            except Exception:
                pass
            self._refresh_prestart_from_last_mouse()
            return True
        if key == int(QtCore.Qt.Key_Control):
            try:
                if bool(event.isAutoRepeat()):
                    return True
            except Exception:
                pass
            # In active corner ghost, Ctrl toggles corner side (manual flip).
            try:
                st = dict(getattr(self.h, "_shape_drawing", {}) or {})
                if str(st.get("tool", "") or "") == "multiline_v2":
                    segs = [list(s) for s in list(st.get("segments", []) or []) if isinstance(s, (list, tuple)) and s]
                    if len(segs) > 0:
                        try:
                            cur_seed = int(st.get("corner_normal_sign_seed", 0) or 0)
                        except Exception:
                            cur_seed = 0
                        if cur_seed not in (-1, 1):
                            try:
                                lk = dict(st.get("live_corner_anchor", {}) or {})
                                cur_seed = int(lk.get("normal_sign", 0) or 0)
                            except Exception:
                                cur_seed = 0
                        if cur_seed not in (-1, 1):
                            cur_seed = 1
                        new_seed = -int(cur_seed)
                        st["corner_normal_sign_seed"] = int(new_seed)
                        # Force fresh live reanchor with the new side seed.
                        st["live_corner_anchor"] = {"normal_sign": int(new_seed)}
                        self.h._shape_drawing = dict(st)
                        try:
                            self.h._runtime_debug.emit(
                                "runtime.multiline_v2.corner.side.toggle",
                                {"normal_sign": int(new_seed)},
                            )
                        except Exception:
                            pass
                        try:
                            self.h._redraw_preview()
                        except Exception:
                            pass
                        return True
            except Exception:
                pass
            try:
                now_flag = bool(getattr(self.h, "_multiline_v2_vertical_reverse", False))
            except Exception:
                now_flag = False
            self.h._multiline_v2_vertical_reverse = (not bool(now_flag))
            try:
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.vertical_order.toggle",
                    bool(self.h._multiline_v2_vertical_reverse),
                )
            except Exception:
                pass
            self._refresh_prestart_from_last_mouse()
            return True
        return False

    def orientation(self):
        try:
            mode = str(getattr(self.h, "_multiline_v2_orientation_mode", "horizontal") or "horizontal").strip().lower()
        except Exception:
            mode = "horizontal"
        if mode not in ("horizontal", "vertical"):
            mode = "horizontal"
        return str(mode)

    def _line_map_name(self, line_cfg, fallback_index=0):
        try:
            row = dict(line_cfg or {})
        except Exception:
            row = {}
        lbl = str(row.get("label", "") or "").strip()
        if lbl:
            return str(lbl)
        existing = str(row.get("_ml_map_name", "") or "").strip()
        if existing:
            return str(existing)
        try:
            _b = row.get("_ml_base_index", None)
            bi = int(_b) if _b is not None else int(fallback_index)
        except Exception:
            bi = int(fallback_index)
        return "LINE_{n}".format(n=int(bi) + 1)

    def _emit_mapping_rows(self, key, rows, extra=None):
        try:
            payload = {"rows": list(rows or [])}
            if isinstance(extra, dict):
                payload.update(dict(extra))
            self.h._runtime_debug.emit(str(key), payload)
        except Exception:
            pass

    def _lookup_index(self, idx_map, key, default=-1):
        try:
            if key in idx_map:
                val = idx_map.get(key, default)
                if val is None:
                    return int(default)
                return int(val)
        except Exception:
            pass
        return int(default)

    def config(self, cfg):
        try:
            raw_lines = list((cfg or {}).get("lines", []) or []) if isinstance(cfg, dict) else []
            raw_rows = []
            for i, r in enumerate(raw_lines):
                rr = dict(r or {})
                raw_rows.append(
                    {
                        "i": int(i),
                        "label": str(rr.get("label", "") or ""),
                        "base_index": rr.get("_ml_base_index", None),
                    }
                )
            self.h._runtime_debug.emit("runtime.multiline_v2.config.raw_lines", {"rows": raw_rows})
        except Exception:
            pass
        base = self.h._normalize_multiline_tool_config(cfg)
        try:
            ap_quick = getattr(self.h, "_multiline_v2_apply_quick_master", None)
            if callable(ap_quick):
                base = dict(ap_quick(base) or base)
        except Exception:
            pass
        out = dict(base or {})
        lines = []
        for bi, row in enumerate(list((base or {}).get("lines", []) or [])):
            rr = dict(row or {})
            # Stable identity across visual order flips (CTRL reverse).
            try:
                rr["_ml_base_index"] = int(rr.get("_ml_base_index", bi))
            except Exception:
                rr["_ml_base_index"] = int(bi)
            rr["active"] = bool(rr.get("active", True))
            rr["_ml_map_name"] = str(self._line_map_name(rr, fallback_index=bi))
            rr["_ml_quick_id"] = str(self._quick_id(rr, fallback_index=bi))
            lines.append(rr)
        try:
            norm_rows = []
            for i, r in enumerate(lines):
                norm_rows.append(
                    {
                        "i": int(i),
                        "label": str((r or {}).get("label", "") or ""),
                        "base_index": int((r or {}).get("_ml_base_index", i) if (r or {}).get("_ml_base_index", None) is not None else i),
                        "active": bool((r or {}).get("active", True)),
                        "quick_id": str((r or {}).get("_ml_quick_id", "") or ""),
                    }
                )
            self.h._runtime_debug.emit("runtime.multiline_v2.config.norm_lines", {"rows": norm_rows})
        except Exception:
            pass
        lines_active = [dict(r or {}) for r in list(lines or []) if bool((r or {}).get("active", True))]
        ordered = list(reversed(lines_active))
        try:
            orient = str(self.orientation() or "horizontal").strip().lower()
        except Exception:
            orient = "horizontal"
        try:
            rev_vertical = bool(getattr(self.h, "_multiline_v2_vertical_reverse", False))
        except Exception:
            rev_vertical = False
        if bool(rev_vertical):
            ordered = list(reversed(ordered))
        try:
            ordered_rows = []
            for i, r in enumerate(ordered):
                ordered_rows.append(
                    {
                        "i": int(i),
                        "label": str((r or {}).get("label", "") or ""),
                        "base_index": int((r or {}).get("_ml_base_index", i) if (r or {}).get("_ml_base_index", None) is not None else i),
                        "active": bool((r or {}).get("active", True)),
                        "quick_id": str((r or {}).get("_ml_quick_id", "") or ""),
                    }
                )
            self.h._runtime_debug.emit(
                "runtime.multiline_v2.config.ordered_lines",
                {"orientation": str(orient), "vertical_reverse": bool(rev_vertical), "rows": ordered_rows},
            )
        except Exception:
            pass
        out["lines"] = list(ordered)
        return out

    def offsets_mm(self, count, spacing_mm):
        n = max(1, int(count or 1))
        sp = float(spacing_mm or 0.0)
        return [float(i) * sp for i in range(n)]

    def sheet_snap(self, scene_pt, x_rel, y_rel):
        try:
            if not bool(getattr(self.h, "_sheet_grid_snap_enabled", True)):
                return (float(x_rel), float(y_rel))
            if not bool(getattr(self.h, "_sheet_grid_on", False)):
                return (float(x_rel), float(y_rel))
            xs = [float(v) for v in list(getattr(self.h, "_sheet_grid_snap_x_rel", []) or [])]
            ys = [float(v) for v in list(getattr(self.h, "_sheet_grid_snap_y_rel", []) or [])]
            if not xs or not ys:
                return (float(x_rel), float(y_rel))
            p = QtCore.QPointF(scene_pt)
            best = None
            best_d = 1e9
            for xr in xs:
                sx = self.h._rel_to_scene_point(float(xr), 0.0).x()
                dx = abs(float(p.x()) - float(sx))
                for yr in ys:
                    sy = self.h._rel_to_scene_point(0.0, float(yr)).y()
                    dy = abs(float(p.y()) - float(sy))
                    d = math.hypot(dx, dy)
                    if d < best_d:
                        best_d = float(d)
                        best = (float(xr), float(yr))
            return (float(best[0]), float(best[1])) if best is not None else (float(x_rel), float(y_rel))
        except Exception:
            return (float(x_rel), float(y_rel))

    def pin_or_sheet_snap(self, scene_pt, x_rel, y_rel):
        """Prefer symbol-pin snap; fallback to sheet snap."""
        try:
            _sidx, pin_pt = self.h._snap_scene_to_symbol_pin(scene_pt)
        except Exception:
            pin_pt = None
        if pin_pt is not None:
            try:
                self.h._snap_pin_scene_pt = QtCore.QPointF(pin_pt)
                px_rel, py_rel = self.h._shape_rel_from_scene(QtCore.QPointF(pin_pt), snap=False)
                return (float(px_rel), float(py_rel), True)
            except Exception:
                pass
        try:
            self.h._snap_pin_scene_pt = None
        except Exception:
            pass
        sx, sy = self.sheet_snap(scene_pt, x_rel, y_rel)
        return (float(sx), float(sy), False)

    def apply_segment(self, idxs, start_x, start_y, mouse_x, mouse_y, cfg, orientation, full_span=False):
        ids = [int(i) for i in list(idxs or []) if 0 <= int(i) < len(self.h._shapes)]
        if not ids:
            return (float(mouse_x), float(mouse_y))
        orient = str(orientation or "horizontal").strip().lower()
        if orient not in ("horizontal", "vertical"):
            orient = "horizontal"
        spacing_mm = float((cfg or {}).get("spacing_mm", 5.0) or 5.0)
        offs = self.offsets_mm(len(ids), spacing_mm)
        off_active = float(offs[0] if offs else 0.0)

        if orient == "vertical":
            ax = float(mouse_x)
            # Legacy full-span mode is currently not used by Multitool V2 call sites.
            # Keep it isolated as commented reference, do not delete.
            # sy = 0.0 if bool(full_span) else float(start_y)
            # ey = 1.0 if bool(full_span) else float(mouse_y)
            sy = float(start_y)
            ey = float(mouse_y)
            # Keep first line endpoint coupled to mouse X.
            sx_base = float(ax)
            ex_base = float(ax)
            sy_base = float(sy)
            ey_base = float(ey)
            anchor_end = (float(ax), float(ey))
        else:
            ay = float(mouse_y)
            # Legacy full-span mode is currently not used by Multitool V2 call sites.
            # Keep it isolated as commented reference, do not delete.
            # sx = 0.0 if bool(full_span) else float(start_x)
            # ex = 1.0 if bool(full_span) else float(mouse_x)
            sx = float(start_x)
            ex = float(mouse_x)
            # Keep first line endpoint coupled to mouse Y.
            sy_base = float(ay)
            ey_base = float(ay)
            sx_base = float(sx)
            ex_base = float(ex)
            anchor_end = (float(ex), float(ay))

        for i, idx in enumerate(ids):
            off_i = float(offs[i]) if i < len(offs) else 0.0
            if orient == "vertical":
                dx_rel = float(self.h._multiline_mm_to_rel(float(off_i - off_active), 0.0)[0])
                x1 = float(sx_base) + float(dx_rel)
                y1 = float(sy_base)
                x2 = float(ex_base) + float(dx_rel)
                y2 = float(ey_base)
            else:
                dy_rel = float(self.h._multiline_mm_to_rel(0.0, float(off_i - off_active))[1])
                x1 = float(sx_base)
                y1 = float(sy_base) + float(dy_rel)
                x2 = float(ex_base)
                y2 = float(ey_base) + float(dy_rel)
            row = self.h._shapes[int(idx)]
            row["x1_rel"] = self.h._to_rel_value(x1, 0.0)
            row["y1_rel"] = self.h._to_rel_value(y1, 0.0)
            row["x2_rel"] = self.h._to_rel_value(x2, 0.0)
            row["y2_rel"] = self.h._to_rel_value(y2, 0.0)
            row["ml_kind"] = "multiline_v2"
            row["ml_line_index"] = int(i)
            try:
                lcfg = dict((list((cfg or {}).get("lines", []) or [])[int(i)] or {}))
            except Exception:
                lcfg = {}
            try:
                row["ml_line_base_index"] = int(lcfg.get("_ml_base_index", i))
            except Exception:
                row["ml_line_base_index"] = int(i)
            sarr = str(lcfg.get("start_symbol", "none") or "none").strip().lower()
            earr = str(lcfg.get("end_symbol", "none") or "none").strip().lower()
            if sarr not in _ARROW_STYLE_KEYS:
                sarr = "none"
            if earr not in _ARROW_STYLE_KEYS:
                earr = "none"
            row["arrow_start"] = str(sarr)
            row["arrow_end"] = str(earr)
            row["ml_label"] = str(lcfg.get("label", "") or "").strip()
            row["ml_map_name"] = str(self._line_map_name(lcfg, fallback_index=i))
            row["ml_label_offset_x_mm"] = float((cfg or {}).get("label_offset_x_mm", -4.0) or -4.0)
            row["ml_label_offset_y_mm"] = float((cfg or {}).get("label_offset_y_mm", -2.0) or -2.0)
            self.h._update_shape_list_item(int(idx))
        return (float(anchor_end[0]), float(anchor_end[1]))

    def seed_from_previous(self, prev_idxs, new_idxs):
        prev = [int(i) for i in list(prev_idxs or []) if 0 <= int(i) < len(self.h._shapes)]
        cur = [int(i) for i in list(new_idxs or []) if 0 <= int(i) < len(self.h._shapes)]
        n = min(len(prev), len(cur))
        for i in range(n):
            prow = dict(self.h._shapes[int(prev[i])] or {})
            crow = self.h._shapes[int(cur[i])]
            ex = float(prow.get("x2_rel", prow.get("x1_rel", 0.0)) or 0.0)
            ey = float(prow.get("y2_rel", prow.get("y1_rel", 0.0)) or 0.0)
            crow["x1_rel"] = self.h._to_rel_value(ex, 0.0)
            crow["y1_rel"] = self.h._to_rel_value(ey, 0.0)
            crow["x2_rel"] = self.h._to_rel_value(ex, 0.0)
            crow["y2_rel"] = self.h._to_rel_value(ey, 0.0)
            self.h._update_shape_list_item(int(cur[i]))

    def insert_label_text_shapes(self, line_idxs, layer_id):
        ids = [int(i) for i in list(line_idxs or []) if 0 <= int(i) < len(self.h._shapes)]
        lid = str(layer_id or "").strip()
        if not lid:
            return []
        out = []
        for idx in ids:
            row = dict(self.h._shapes[int(idx)] or {})
            lbl = str(row.get("ml_label", "") or "").strip()
            if not lbl:
                continue
            src_uid = str(row.get("uid", "") or "").strip()
            if src_uid:
                already = False
                for s in list(self.h._shapes or []):
                    if str((s or {}).get("type", "") or "").strip().lower() != "text":
                        continue
                    if str((s or {}).get("ml_kind", "") or "").strip().lower() != "multiline_v2_label":
                        continue
                    if str((s or {}).get("ml_label_for_uid", "") or "").strip() == src_uid:
                        already = True
                        break
                if already:
                    continue
            offx_mm = float(row.get("ml_label_offset_x_mm", -4.0) or -4.0)
            offy_mm = float(row.get("ml_label_offset_y_mm", -2.0) or -2.0)
            dx_rel, dy_rel = self.h._multiline_mm_to_rel(offx_mm, offy_mm)
            x_rel = self.h._to_rel_value(float(row.get("x1_rel", 0.0) or 0.0) + float(dx_rel), 0.0)
            y_rel = self.h._to_rel_value(float(row.get("y1_rel", 0.0) or 0.0) + float(dy_rel), 0.0)
            stroke = str(row.get("stroke", "#000000") or "#000000")
            label_visible = bool(int(row.get("ml_label_visible", 1) or 1))
            label_visible_override = 1
            try:
                fn_layer_vis = getattr(self.h, "_layer_visible_for_id", None)
                if callable(fn_layer_vis) and bool(fn_layer_vis(str(lid))) == bool(label_visible):
                    label_visible_override = 0
            except Exception:
                pass
            tshape = {
                "type": "text",
                "uid": self.h._next_shape_uid(),
                "x_rel": float(x_rel),
                "y_rel": float(y_rel),
                "w_rel": 0.001,
                "h_rel": 0.001,
                "stroke": str(stroke),
                "fill": "",
                "line_w": 0.3,
                "line_style": "solid",
                "text": str(lbl),
                "text_html": 0,
                "font_size": 8,
                "font_family": "",
                "bold": 0,
                "italic": 0,
                "align_h": "left",
                "align_v": "top",
                "locked": 0,
                "lock_override": 0,
                "visible": (1 if bool(label_visible) else 0),
                "visible_override": int(label_visible_override),
                "layer_id": str(lid),
                "ml_kind": "multiline_v2_label",
                "ml_label_for_uid": str(src_uid),
            }
            self.h._bind_shape_to_current_mode(tshape)
            self.h._shapes.append(tshape)
            out.append(int(len(self.h._shapes) - 1))
        return out

    def project_scene_to_segment(self, scene_pt, row):
        try:
            p = QtCore.QPointF(scene_pt)
            a = self.h._rel_to_scene_point(float(row.get("x1_rel", 0.0) or 0.0), float(row.get("y1_rel", 0.0) or 0.0))
            b = self.h._rel_to_scene_point(float(row.get("x2_rel", 0.0) or 0.0), float(row.get("y2_rel", 0.0) or 0.0))
            ax = float(a.x()); ay = float(a.y()); bx = float(b.x()); by = float(b.y())
            px = float(p.x()); py = float(p.y())
            vx = bx - ax; vy = by - ay
            vv = vx * vx + vy * vy
            if vv <= 1e-12:
                dx = px - ax; dy = py - ay
                return (ax, ay, dx * dx + dy * dy)
            t = ((px - ax) * vx + (py - ay) * vy) / vv
            t = max(0.0, min(1.0, float(t)))
            qx = ax + t * vx; qy = ay + t * vy
            dx = px - qx; dy = py - qy
            return (qx, qy, dx * dx + dy * dy)
        except Exception:
            return None

    def line_orientation_kind_from_row(self, row):
        try:
            p1 = self.h._rel_to_scene_point(float((row or {}).get("x1_rel", 0.0) or 0.0), float((row or {}).get("y1_rel", 0.0) or 0.0))
            p2 = self.h._rel_to_scene_point(float((row or {}).get("x2_rel", 0.0) or 0.0), float((row or {}).get("y2_rel", 0.0) or 0.0))
            dx = float(p2.x()) - float(p1.x())
            dy = float(p2.y()) - float(p1.y())
            ang = abs(math.degrees(math.atan2(float(dy), float(dx)))) % 180.0
            if float(ang) <= 12.0 or float(ang) >= 168.0:
                return "horizontal"
            if abs(float(ang) - 90.0) <= 12.0:
                return "vertical"
            return "angled"
        except Exception:
            return "angled"

    def anchor_from_hover(self, scene_pt, cfg, orientation, order_vector=None):
        try:
            defs = list((cfg or {}).get("lines", []) or [])
            if not defs:
                return None
            # Handshake order from preview path (fallback: cfg order).
            raw_order = list(order_vector or [])
            order_vec = []
            for v in raw_order:
                try:
                    iv = int(v)
                except Exception:
                    continue
                if 0 <= iv < len(defs) and iv not in order_vec:
                    order_vec.append(iv)
            if len(order_vec) != len(defs):
                order_vec = list(range(len(defs)))
            gi_pos = {int(gi): int(pos) for pos, gi in enumerate(order_vec)}
            map_to_index = {}
            for i, d in enumerate(defs):
                mk = str(self._line_map_name(d, fallback_index=i) or "").strip()
                if mk and mk not in map_to_index:
                    map_to_index[mk] = int(i)
            strict_map_match = bool(len(map_to_index))
            label_to_index = {}
            for i, d in enumerate(defs):
                lbl = str((d or {}).get("label", "") or "").strip()
                if lbl and lbl not in label_to_index:
                    label_to_index[lbl] = int(i)
            orient = str(orientation or "horizontal").strip().lower()
            if orient not in ("horizontal", "vertical"):
                orient = "horizontal"
            host_required = "vertical" if orient == "horizontal" else "horizontal"
            try:
                zoom = abs(float(self.h.preview.transform().m11()))
            except Exception:
                zoom = 1.0
            zoom = max(0.1, float(zoom))
            max_dist2 = float(50.0 / zoom) * float(50.0 / zoom)
            best = None
            for ridx, row in enumerate(list(self.h._shapes or [])):
                if not isinstance(row, dict):
                    continue
                if str(row.get("type", "") or "").strip().lower() != "line":
                    continue
                if not self.h._shape_allowed_for_current_mode(row):
                    continue
                if not self.h._shape_visible_effective(row):
                    continue
                if self.line_orientation_kind_from_row(row) != host_required:
                    continue
                pr = self.project_scene_to_segment(scene_pt, row)
                if pr is None:
                    continue
                qx, qy, d2 = pr
                if float(d2) > float(max_dist2):
                    continue
                if best is None or float(d2) < float(best.get("d2", 1e18)):
                    best = {"row": row, "row_idx": int(ridx), "qx": float(qx), "qy": float(qy), "d2": float(d2)}
            if best is None:
                return None
            row = dict(best.get("row") or {})
            li = -1
            row_map = str(row.get("ml_map_name", "") or "").strip()
            row_lbl = str(row.get("ml_label", "") or row.get("text", "") or "").strip()
            if row_map and row_map in map_to_index:
                li = self._lookup_index(map_to_index, row_map, default=-1)
            if (not strict_map_match) and row_lbl and row_lbl in label_to_index:
                if li < 0:
                    li = self._lookup_index(label_to_index, row_lbl, default=-1)
            try:
                _rli = row.get("ml_line_index", None)
                rli = int(_rli) if _rli is not None else -1
            except Exception:
                rli = -1
            if (not strict_map_match) and li < 0 and 0 <= int(rli) < len(defs):
                li = int(rli)
            if li < 0:
                return None
            spacing_mm = float((cfg or {}).get("spacing_mm", 5.0) or 5.0)
            offs = self.offsets_mm(len(defs), spacing_mm)
            li_pos = int(gi_pos.get(int(li), int(li)))
            base_off = float(offs[int(li_pos)] if li_pos < len(offs) else 0.0)
            q_rel_x, q_rel_y = self.h._shape_rel_from_scene(QtCore.QPointF(float(best["qx"]), float(best["qy"])), snap=False)
            qx_mm, qy_mm = self.h._multiline_rel_to_mm(q_rel_x, q_rel_y)
            x1_mm, y1_mm = self.h._multiline_rel_to_mm(float(row.get("x1_rel", 0.0) or 0.0), float(row.get("y1_rel", 0.0) or 0.0))
            x2_mm, y2_mm = self.h._multiline_rel_to_mm(float(row.get("x2_rel", 0.0) or 0.0), float(row.get("y2_rel", 0.0) or 0.0))
            tx = float(x2_mm) - float(x1_mm); ty = float(y2_mm) - float(y1_mm)
            tln = math.hypot(tx, ty)
            if tln <= 1e-9:
                return None
            txu, tyu = (float(tx) / float(tln), float(ty) / float(tln))
            # Canonical host direction: keep mapping independent from hover
            # position and source line draw direction.
            if str(host_required) == "vertical":
                txu, tyu = (0.0, 1.0)
            elif str(host_required) == "horizontal":
                txu, tyu = (1.0, 0.0)
            group_id = str(row.get("ml_group_id", "") or "").strip()
            line_proj_mm = {}
            source_index_by_li = {}
            if group_id:
                best_proj_by_li = {}
                for oidx, other in enumerate(list(self.h._shapes or [])):
                    if not isinstance(other, dict):
                        continue
                    if str(other.get("type", "") or "").strip().lower() != "line":
                        continue
                    if str(other.get("ml_group_id", "") or "").strip() != group_id:
                        continue
                    if self.line_orientation_kind_from_row(other) != host_required:
                        continue
                    opr = self.project_scene_to_segment(scene_pt, other)
                    if opr is None:
                        continue
                    oqx, oqy, _od2 = opr
                    orx, ory = self.h._shape_rel_from_scene(QtCore.QPointF(float(oqx), float(oqy)), snap=False)
                    omx, omy = self.h._multiline_rel_to_mm(orx, ory)
                    oli = -1
                    omap = str(other.get("ml_map_name", "") or "").strip()
                    olbl = str(other.get("ml_label", "") or other.get("text", "") or "").strip()
                    if omap and omap in map_to_index:
                        oli = self._lookup_index(map_to_index, omap, default=-1)
                    if (not strict_map_match) and olbl and olbl in label_to_index:
                        if oli < 0:
                            oli = self._lookup_index(label_to_index, olbl, default=-1)
                    try:
                        _oli = other.get("ml_line_index", None)
                        oli_raw = int(_oli) if _oli is not None else -1
                    except Exception:
                        oli_raw = -1
                    if (not strict_map_match) and oli < 0 and 0 <= int(oli_raw) < len(defs):
                        oli = int(oli_raw)
                    if 0 <= int(oli) < len(defs):
                        cur = best_proj_by_li.get(int(oli))
                        if cur is None or float(_od2) < float(cur.get("d2", 1e18)):
                            best_proj_by_li[int(oli)] = {
                                "d2": float(_od2),
                                "mx": float(omx),
                                "my": float(omy),
                                "shape_idx": int(oidx),
                            }
                for li_key, ent in list(best_proj_by_li.items()):
                    line_proj_mm[int(li_key)] = (float(ent.get("mx", 0.0)), float(ent.get("my", 0.0)))
                    source_index_by_li[int(li_key)] = int(ent.get("shape_idx", -1))
            try:
                li_best = int(li)
                ridx_best = int(best.get("row_idx", -1))
                if li_best >= 0 and ridx_best >= 0:
                    source_index_by_li[int(li_best)] = int(ridx_best)
            except Exception:
                pass
            try:
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.ghost.anchor.order_trace",
                    {
                        "order_vector": list(order_vec),
                        "gi_pos": dict(gi_pos or {}),
                        "line_index": int(li),
                        "line_index_pos": int(li_pos),
                        "base_off": round(float(base_off), 6),
                        "txu": round(float(txu), 6),
                        "tyu": round(float(tyu), 6),
                        "line_proj_keys": [int(k) for k in list(line_proj_mm.keys())],
                        "direction_mode": "canonical",
                    },
                )
            except Exception:
                pass
            targets = {}
            base_targets = {}
            label_targets = {}
            map_targets = {}
            match_rows = []
            for i in order_vec:
                base_mx = None; base_my = None
                if int(i) in line_proj_mm:
                    base_mx, base_my = line_proj_mm[int(i)]
                if base_mx is None or base_my is None:
                    base_mx, base_my = (float(qx_mm), float(qy_mm))
                i_pos = int(gi_pos.get(int(i), int(i)))
                dmm = float(offs[int(i_pos)] if i_pos < len(offs) else 0.0) - float(base_off)
                mx = float(base_mx) + float(txu) * float(dmm)
                my = float(base_my) + float(tyu) * float(dmm)
                rx, ry = self.h._multiline_mm_to_rel(mx, my)
                tp = (self.h._to_rel_value(float(rx), 0.0), self.h._to_rel_value(float(ry), 0.0))
                targets[int(i)] = tp
                # Keep dock target maps in handshake/order key-space (gi).
                # Do not remap through config base-index here.
                bidx = int(i)
                base_targets[int(i)] = tp
                lbl = str((defs[i] or {}).get("label", "") or "").strip()
                if lbl:
                    label_targets[str(lbl)] = tp
                mname = str(self._line_map_name(defs[i], fallback_index=i) or "").strip()
                if mname:
                    map_targets[str(mname)] = tp
                match_rows.append(
                    {
                        "gi": int(i),
                        "base_index": int(bidx),
                        "map_name": str(mname),
                        "label": str(lbl),
                        "target_x": round(float(tp[0]), 6),
                        "target_y": round(float(tp[1]), 6),
                        "from_group": bool(int(i) in line_proj_mm),
                    }
                )
            try:
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.ghost.anchor.order_targets",
                    {
                        "targets_keys": [int(k) for k in list(targets.keys())],
                        "base_targets_keys": [int(k) for k in list(base_targets.keys())],
                        "rows": list(match_rows),
                    },
                )
            except Exception:
                pass
            bx, by = targets.get(int(li), (q_rel_x, q_rel_y))
            try:
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.ghost.anchor.match_map",
                    {
                        "orientation": str(orient),
                        "host_required": str(host_required),
                        "source_base_index": int(li),
                        "source_line_index": int(li),
                        "source_label": str(row_lbl),
                        "group_id": str(group_id),
                        "rows": list(match_rows),
                    },
                )
            except Exception:
                pass
            return {
                "x_rel": self.h._to_rel_value(float(bx), 0.0),
                "y_rel": self.h._to_rel_value(float(by), 0.0),
                "line_index": int(li),
                "label": str(row_lbl),
                "source_uid": str(row.get("uid", "") or ""),
                "source_group_id": str(group_id),
                "targets": dict(targets or {}),
                "base_targets": dict(base_targets or {}),
                "label_targets": dict(label_targets or {}),
                "map_targets": dict(map_targets or {}),
                "source_map_indices": {
                    str(self._line_map_name(defs[int(k)], fallback_index=int(k))): int(v)
                    for k, v in list(source_index_by_li.items())
                    if 0 <= int(k) < len(defs) and int(v) >= 0
                },
                "order_vector": list(order_vec),
                "target_orientation": str(host_required),
                "distance_px": math.sqrt(float(best.get("d2", 0.0) or 0.0)) * float(zoom),
                "mapping_mode": ("map_name" if bool(map_targets) else "index"),
            }
        except Exception:
            return None

    def apply_anchor_to_indices(self, idxs, anchor, at_start=True):
        try:
            if not isinstance(anchor, dict):
                return False
            tmap = dict(anchor.get("targets", {}) or {})
            ltmap = dict(anchor.get("label_targets", {}) or {})
            mtmap = dict(anchor.get("map_targets", {}) or {})
            mapping_mode = str(anchor.get("mapping_mode", "") or "").strip().lower()
            strict_map = bool(mapping_mode == "map_name" and len(mtmap))
            changed = False
            trace_rows = []
            for i, idx in enumerate(list(idxs or [])):
                if int(idx) < 0 or int(idx) >= len(self.h._shapes):
                    continue
                row = self.h._shapes[int(idx)]
                try:
                    _rli = (row or {}).get("ml_line_index", None)
                    li = int(_rli) if _rli is not None else -1
                except Exception:
                    li = -1
                mname = str((row or {}).get("ml_map_name", "") or "").strip()
                lbl = str((row or {}).get("ml_label", "") or "").strip()
                tp = None
                src = "none"
                if mname and mname in mtmap:
                    tp = mtmap.get(mname)
                    src = "map_targets"
                if (not strict_map) and lbl and lbl in ltmap:
                    if not tp:
                        tp = ltmap.get(lbl)
                        src = "label_targets"
                if (not strict_map) and 0 <= int(li):
                    if not tp:
                        tp = tmap.get(int(li))
                        if tp:
                            src = "targets"
                trace_rows.append(
                    {
                        "order_pos": int(i),
                        "shape_idx": int(idx),
                        "ml_line_index": int(li),
                        "map_name": str(mname),
                        "label": str(lbl),
                        "source": str(src),
                        "target_x": (round(float(tp[0]), 6) if tp else None),
                        "target_y": (round(float(tp[1]), 6) if tp else None),
                        "at_start": bool(at_start),
                    }
                )
                if not tp:
                    continue
                if bool(at_start):
                    # Root rule for V2 branch start:
                    # snap only the segment start to the per-line anchor target.
                    # Keep end node from segment solver so all lines share the same
                    # end station (line-1 target), avoiding fan-out / shortened legs.
                    nx1 = self.h._to_rel_value(float(tp[0]), 0.0)
                    ny1 = self.h._to_rel_value(float(tp[1]), 0.0)
                    row["x1_rel"] = float(nx1)
                    row["y1_rel"] = float(ny1)
                    row["arrow_start"] = "dot"
                else:
                    row["x2_rel"] = self.h._to_rel_value(float(tp[0]), 0.0)
                    row["y2_rel"] = self.h._to_rel_value(float(tp[1]), 0.0)
                    row["arrow_end"] = "dot"
                self.h._update_shape_list_item(int(idx))
                changed = True
            self._emit_mapping_rows(
                "runtime.multiline_v2.map.apply",
                trace_rows,
                {
                    "changed": int(sum(1 for r in trace_rows if r.get("target_x") is not None)),
                    "at_start": bool(at_start),
                    "mapping_mode": str(mapping_mode or ("map_name" if bool(mtmap) else "index")),
                },
            )
            return bool(changed)
        except Exception:
            return False

    def _anchor_master_active_index(self, active_idxs, anchor):
        try:
            ids = [int(i) for i in list(active_idxs or []) if 0 <= int(i) < len(self.h._shapes)]
            if not ids:
                return -1
            ainfo = dict(anchor or {})
            try:
                ali = int(ainfo.get("line_index", -1) or -1)
            except Exception:
                ali = -1
            if ali >= 0:
                for idx in ids:
                    try:
                        li = int((self.h._shapes[int(idx)] or {}).get("ml_line_index", -1) or -1)
                    except Exception:
                        li = -1
                    if int(li) == int(ali):
                        return int(idx)
            albl = str(ainfo.get("label", "") or "").strip()
            if albl:
                for idx in ids:
                    lbl = str((self.h._shapes[int(idx)] or {}).get("ml_label", "") or "").strip()
                    if lbl and lbl == albl:
                        return int(idx)
            return int(ids[0])
        except Exception:
            return -1

    def _realign_parallel_from_mouse(self, active_idxs, anchor, mouse_x_rel, mouse_y_rel):
        try:
            ids = [int(i) for i in list(active_idxs or []) if 0 <= int(i) < len(self.h._shapes)]
            if len(ids) <= 0:
                return False
            midx = int(self._anchor_master_active_index(ids, anchor))
            if midx < 0 or midx >= len(self.h._shapes):
                return False
            mrow = dict(self.h._shapes[int(midx)] or {})
            msx = float(mrow.get("x1_rel", 0.0) or 0.0)
            msy = float(mrow.get("y1_rel", 0.0) or 0.0)
            vx = float(mouse_x_rel) - float(msx)
            vy = float(mouse_y_rel) - float(msy)
            changed = False
            for idx in ids:
                row = self.h._shapes[int(idx)]
                sx = float(row.get("x1_rel", 0.0) or 0.0)
                sy = float(row.get("y1_rel", 0.0) or 0.0)
                row["x2_rel"] = self.h._to_rel_value(float(sx) + float(vx), 0.0)
                row["y2_rel"] = self.h._to_rel_value(float(sy) + float(vy), 0.0)
                self.h._update_shape_list_item(int(idx))
                changed = True
            return bool(changed)
        except Exception:
            return False

    def _enforce_endpoint_axis_from_master(self, active_idxs, anchor, orientation):
        try:
            ids = [int(i) for i in list(active_idxs or []) if 0 <= int(i) < len(self.h._shapes)]
            if len(ids) <= 1:
                return False
            midx = int(self._anchor_master_active_index(ids, anchor))
            if midx < 0 or midx >= len(self.h._shapes):
                return False
            mrow = dict(self.h._shapes[int(midx)] or {})
            orient = str(orientation or "").strip().lower()
            changed = False
            if orient == "vertical":
                y_end = float(mrow.get("y2_rel", 0.0) or 0.0)
                for idx in ids:
                    row = self.h._shapes[int(idx)]
                    row["y2_rel"] = self.h._to_rel_value(float(y_end), 0.0)
                    self.h._update_shape_list_item(int(idx))
                    changed = True
            elif orient == "horizontal":
                x_end = float(mrow.get("x2_rel", 0.0) or 0.0)
                for idx in ids:
                    row = self.h._shapes[int(idx)]
                    row["x2_rel"] = self.h._to_rel_value(float(x_end), 0.0)
                    self.h._update_shape_list_item(int(idx))
                    changed = True
            return bool(changed)
        except Exception:
            return False

    def _v2_corner_hook_live(self, state, cfg):
        try:
            pending = [int(i) for i in list((state or {}).get("pending_join_indices", []) or []) if 0 <= int(i) < len(self.h._shapes)]
            active = [int(i) for i in list((state or {}).get("active_indices", []) or []) if 0 <= int(i) < len(self.h._shapes)]
            if not pending or not active:
                return False
            fn = getattr(self.h, "_multiline_live_corner_reanchor", None)
            if not callable(fn):
                return False
            lock = dict((state or {}).get("live_corner_anchor", {}) or {})
            try:
                ffn = getattr(self.h, "_multiline_corner_flip_active", None)
                flip_mode = ffn(state) if callable(ffn) else None
            except Exception:
                flip_mode = None
            # V2 hook rule: keep deterministic pairing; do not inherit V1 auto-flip.
            out = fn(
                pending,
                active,
                dict(cfg or {}),
                reverse_order=False,
                # Use same V1 flip decision path (incl. Ctrl behavior).
                flip=flip_mode,
                anchor_lock=lock,
            )
            if isinstance(out, dict):
                state["live_corner_anchor"] = dict(out.get("lock", lock) or {})
                changed = bool(out.get("changed", False))
            else:
                changed = False
            try:
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.corner_hook.live",
                    {
                        "changed": bool(changed),
                        "pending_count": int(len(pending)),
                        "active_count": int(len(active)),
                        "flip": ("auto" if flip_mode is None else bool(flip_mode)),
                    },
                )
            except Exception:
                pass
            return bool(changed)
        except Exception:
            return False

    def _v2_seed_pending_from_anchor(self, active_idxs, anchor):
        try:
            active = [int(i) for i in list(active_idxs or []) if 0 <= int(i) < len(self.h._shapes)]
            if not active:
                return []
            ainfo = dict(anchor or {})
            smap = dict(ainfo.get("source_map_indices", {}) or {})
            if not smap:
                # Fallback for start/restart cases where direct source-map indices
                # are missing: resolve each map target to nearest host line.
                mtmap = dict(ainfo.get("map_targets", {}) or {})
                req_orient = str(ainfo.get("target_orientation", "") or "").strip().lower()
                used = set()
                for mname, tp in list(mtmap.items()):
                    try:
                        sx = float((tp or (0.0, 0.0))[0])
                        sy = float((tp or (0.0, 0.0))[1])
                    except Exception:
                        continue
                    spt = self.h._rel_to_scene_point(float(sx), float(sy))
                    best_idx = -1
                    best_d2 = 1e18
                    for i, row in enumerate(list(self.h._shapes or [])):
                        try:
                            idx = int(i)
                        except Exception:
                            continue
                        if idx in used:
                            continue
                        if not isinstance(row, dict):
                            continue
                        if str(row.get("type", "") or "").strip().lower() != "line":
                            continue
                        if req_orient in ("horizontal", "vertical"):
                            if str(self.line_orientation_kind_from_row(row) or "") != str(req_orient):
                                continue
                        pr = self.project_scene_to_segment(spt, row)
                        if pr is None:
                            continue
                        _qx, _qy, d2 = pr
                        if float(d2) < float(best_d2):
                            best_d2 = float(d2)
                            best_idx = int(idx)
                    if best_idx >= 0:
                        smap[str(mname)] = int(best_idx)
                        used.add(int(best_idx))
                try:
                    self.h._runtime_debug.emit(
                        "runtime.multiline_v2.corner_hook.seed_from_anchor_fallback",
                        {
                            "resolved": int(len(list(smap.keys()))),
                            "target_orientation": str(req_orient),
                        },
                    )
                except Exception:
                    pass
            if not smap:
                return []
            pending = []
            for idx in active:
                row = dict(self.h._shapes[int(idx)] or {})
                mname = str(row.get("ml_map_name", "") or "").strip()
                if not mname:
                    return []
                if mname not in smap:
                    return []
                try:
                    pidx = int(smap.get(mname, -1))
                except Exception:
                    return []
                if pidx < 0 or pidx >= len(self.h._shapes):
                    return []
                pending.append(int(pidx))
            try:
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.corner_hook.seed_from_anchor",
                    {
                        "active_count": int(len(active)),
                        "pending_count": int(len(pending)),
                        "map_names": [str((self.h._shapes[int(i)] or {}).get("ml_map_name", "") or "") for i in active],
                        "source_group_id": str(ainfo.get("source_group_id", "") or ""),
                    },
                )
            except Exception:
                pass
            return list(pending)
        except Exception:
            return []

    def _v2_seed_pending_from_nearest(self, active_idxs, orientation):
        try:
            active = [int(i) for i in list(active_idxs or []) if 0 <= int(i) < len(self.h._shapes)]
            if not active:
                return []
            host_required = "vertical" if str(orientation or "horizontal").strip().lower() == "horizontal" else "horizontal"
            active_set = set(active)
            pending = []
            for idx in active:
                row = dict(self.h._shapes[int(idx)] or {})
                mname = str(row.get("ml_map_name", "") or "").strip()
                if not mname:
                    return []
                x1 = float(row.get("x1_rel", 0.0) or 0.0)
                y1 = float(row.get("y1_rel", 0.0) or 0.0)
                spt = self.h._rel_to_scene_point(float(x1), float(y1))
                best_idx = -1
                best_d2 = 1e18
                for i, cand in enumerate(list(self.h._shapes or [])):
                    try:
                        cidx = int(i)
                    except Exception:
                        continue
                    if cidx in active_set:
                        continue
                    if not isinstance(cand, dict):
                        continue
                    if str(cand.get("type", "") or "").strip().lower() != "line":
                        continue
                    cm = str(cand.get("ml_map_name", "") or "").strip()
                    if cm != mname:
                        continue
                    if str(self.line_orientation_kind_from_row(cand) or "") != str(host_required):
                        continue
                    pr = self.project_scene_to_segment(spt, cand)
                    if pr is None:
                        continue
                    _qx, _qy, d2 = pr
                    if float(d2) < float(best_d2):
                        best_d2 = float(d2)
                        best_idx = int(cidx)
                if best_idx < 0:
                    return []
                pending.append(int(best_idx))
            try:
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.corner_hook.seed_from_nearest",
                    {
                        "active_count": int(len(active)),
                        "pending_count": int(len(pending)),
                        "orientation": str(orientation),
                        "host_required": str(host_required),
                    },
                )
            except Exception:
                pass
            return list(pending)
        except Exception:
            return []

    def _v2_anchor_from_segment_end(self, idxs, fallback_anchor=None):
        try:
            ids = [int(i) for i in list(idxs or []) if 0 <= int(i) < len(self.h._shapes)]
            if not ids:
                return dict(fallback_anchor or {})
            targets = {}
            base_targets = {}
            label_targets = {}
            map_targets = {}
            for idx in ids:
                row = dict(self.h._shapes[int(idx)] or {})
                try:
                    _li = row.get("ml_line_index", None)
                    li = int(_li) if _li is not None else -1
                except Exception:
                    li = -1
                tp = (
                    self.h._to_rel_value(float(row.get("x2_rel", 0.0) or 0.0), 0.0),
                    self.h._to_rel_value(float(row.get("y2_rel", 0.0) or 0.0), 0.0),
                )
                if li >= 0:
                    targets[int(li)] = tp
                    base_targets[int(li)] = tp
                lbl = str(row.get("ml_label", "") or "").strip()
                if lbl:
                    label_targets[str(lbl)] = tp
                mname = str(row.get("ml_map_name", "") or "").strip()
                if mname:
                    map_targets[str(mname)] = tp
            out = {
                "targets": dict(targets),
                "base_targets": dict(base_targets),
                "label_targets": dict(label_targets),
                "map_targets": dict(map_targets),
                "mapping_mode": "map_name",
                "target_orientation": "",
                "line_index": 0,
                "label": "",
                "distance_px": 0.0,
            }
            fb = dict(fallback_anchor or {})
            for k in ("source_uid", "source_group_id"):
                if str(fb.get(k, "") or "").strip():
                    out[k] = str(fb.get(k, "") or "")
            try:
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.anchor.from_segment_end",
                    {
                        "count": int(len(ids)),
                        "targets_count": int(len(targets)),
                        "map_targets_count": int(len(map_targets)),
                    },
                )
            except Exception:
                pass
            return out
        except Exception:
            return dict(fallback_anchor or {})

    def _v2_corner_hook_commit(self, state):
        try:
            pending = [int(i) for i in list((state or {}).get("pending_join_indices", []) or []) if 0 <= int(i) < len(self.h._shapes)]
            active = [int(i) for i in list((state or {}).get("active_indices", []) or []) if 0 <= int(i) < len(self.h._shapes)]
            if not pending or not active:
                return False
            fn = getattr(self.h, "_multiline_apply_corner_join", None)
            if not callable(fn):
                return False
            try:
                ffn = getattr(self.h, "_multiline_corner_flip_active", None)
                flip_mode = ffn(state) if callable(ffn) else None
            except Exception:
                flip_mode = None
            fn(
                pending,
                active,
                # Keep same V1 non-crossing + modifier behavior on commit.
                flip=flip_mode,
                bind=True,
                corner_id=str((state or {}).get("pending_join_corner_id", "") or ""),
                group_id=str((state or {}).get("group_id", "") or ""),
            )
            try:
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.corner_hook.commit",
                    {
                        "pending_count": int(len(pending)),
                        "active_count": int(len(active)),
                        "flip": ("auto" if flip_mode is None else bool(flip_mode)),
                    },
                )
            except Exception:
                pass
            return True
        except Exception:
            return False

    def _v2_ensure_pending_for_corner(self, state, orientation, start_anchor=None):
        try:
            st = dict(state or {})
            pending = [int(i) for i in list(st.get("pending_join_indices", []) or []) if 0 <= int(i) < len(self.h._shapes)]
            if pending:
                return pending
            active = [int(i) for i in list(st.get("active_indices", []) or []) if 0 <= int(i) < len(self.h._shapes)]
            if not active:
                return []
            ainfo = dict(start_anchor or st.get("start_branch_anchor", {}) or {})
            pending = self._v2_seed_pending_from_anchor(active, ainfo)
            if not pending:
                pending = self._v2_seed_pending_from_nearest(active, orientation)
            if pending:
                st["pending_join_indices"] = list(pending)
                if not str(st.get("pending_join_corner_id", "") or "").strip():
                    gid = str(st.get("group_id", "") or "").strip()
                    segs = [list(s) for s in list(st.get("segments", []) or []) if isinstance(s, (list, tuple)) and s]
                    st["pending_join_corner_id"] = ("{gid}:{n}".format(gid=gid, n=int(len(segs))) if gid else "")
                self.h._shape_drawing = dict(st)
                try:
                    self.h._runtime_debug.emit(
                        "runtime.multiline_v2.corner_hook.pending_seeded",
                        {
                            "pending_count": int(len(pending)),
                            "active_count": int(len(active)),
                            "orientation": str(orientation),
                        },
                    )
                except Exception:
                    pass
            return list(pending or [])
        except Exception:
            return []

    def draw_arrow(self, scene, tip_pt, dir_vec, kind, pen, z=258.5):
        try:
            k = str(kind or "none").strip().lower()
            if k == "none":
                return
            dx = float((dir_vec or (0.0, 0.0))[0] or 0.0)
            dy = float((dir_vec or (0.0, 0.0))[1] or 0.0)
            ln = math.hypot(dx, dy)
            if ln <= 1e-9:
                return
            dx /= ln; dy /= ln
            size = 8.0; half = size * 0.6
            tip = QtCore.QPointF(float(tip_pt.x()), float(tip_pt.y()))
            base_x = float(tip.x()) - dx * size
            base_y = float(tip.y()) - dy * size
            px = -dy; py = dx
            left = QtCore.QPointF(base_x + px * half, base_y + py * half)
            right = QtCore.QPointF(base_x - px * half, base_y - py * half)
            brush = QtGui.QBrush(pen.color())
            if k in ("arrow", "chevron_filled"):
                scene.addPolygon(QtGui.QPolygonF([tip, left, right]), pen, brush).setZValue(float(z))
            elif k in ("open", "chevron"):
                scene.addLine(QtCore.QLineF(left, tip), pen).setZValue(float(z))
                scene.addLine(QtCore.QLineF(right, tip), pen).setZValue(float(z))
            elif k == "dot":
                r = max(1.2, size * 0.25)
                scene.addEllipse(QtCore.QRectF(float(tip.x()) - r, float(tip.y()) - r, 2 * r, 2 * r), pen, brush).setZValue(float(z))
            elif k == "circle":
                r = max(1.4, size * 0.35)
                scene.addEllipse(QtCore.QRectF(float(tip.x()) - r, float(tip.y()) - r, 2 * r, 2 * r), pen, QtGui.QBrush(QtCore.Qt.NoBrush)).setZValue(float(z))
            elif k == "square":
                r = max(1.4, size * 0.33)
                scene.addRect(QtCore.QRectF(float(tip.x()) - r, float(tip.y()) - r, 2 * r, 2 * r), pen, QtGui.QBrush(QtCore.Qt.NoBrush)).setZValue(float(z))
            elif k == "square_filled":
                r = max(1.4, size * 0.33)
                scene.addRect(QtCore.QRectF(float(tip.x()) - r, float(tip.y()) - r, 2 * r, 2 * r), pen, brush).setZValue(float(z))
        except Exception:
            pass

    def render_prestart_ghost(self, scene, zoom, hover_preview):
        try:
            hv2 = dict(hover_preview or {})
            if not hv2:
                return
            x_rel = float(hv2.get("x_rel", 0.0) or 0.0)
            y_rel = float(hv2.get("y_rel", 0.0) or 0.0)
            cfg = dict(hv2.get("config", {}) or {})
            orientation = str(hv2.get("orientation", "horizontal") or "horizontal").strip().lower()
            ainfo = dict(hv2.get("anchor_info", {}) or {})
            tmap = dict(ainfo.get("targets", {}) or {})
            ltmap = dict(ainfo.get("label_targets", {}) or {})
            mtmap = dict(ainfo.get("map_targets", {}) or {})
            mapping_mode = str(ainfo.get("mapping_mode", "") or "").strip().lower()
            strict_map = bool(mapping_mode == "map_name" and len(mtmap))
            defs = list((cfg or {}).get("lines", []) or [])
            offs = self.offsets_mm(len(defs), float((cfg or {}).get("spacing_mm", 5.0) or 5.0))
            raw_order = list(hv2.get("order_vector", []) or [])
            order_vec = []
            for v in raw_order:
                try:
                    iv = int(v)
                except Exception:
                    continue
                if 0 <= iv < len(defs) and iv not in order_vec:
                    order_vec.append(iv)
            if len(order_vec) != len(defs):
                order_vec = list(range(len(defs)))
            try:
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.ghost.render.order_handshake",
                    {
                        "orientation": str(orientation),
                        "branch_anchor": bool(hv2.get("branch_anchor", False)),
                        "order_vector": list(order_vec),
                        "defs_count": int(len(defs)),
                        "targets_keys": [int(k) for k in list(tmap.keys())],
                    },
                )
            except Exception:
                pass
            for gi in order_vec:
                d = dict(defs[int(gi)] or {})
                tp = None
                if bool(hv2.get("branch_anchor", False)) and (tmap or mtmap or ltmap):
                    try:
                        _gv = (d or {}).get("_ml_base_index", None)
                        bidx = int(_gv) if _gv is not None else int(gi)
                    except Exception:
                        bidx = int(gi)
                    src = "none"
                    if bool(strict_map):
                        mname = str(self._line_map_name(d, fallback_index=gi) or "").strip()
                        if mname and mname in mtmap:
                            tp = mtmap.get(mname)
                            src = "map_targets"
                        else:
                            src = "map_missing"
                    else:
                        tp = tmap.get(int(gi))
                        src = "targets"
                        if not tp:
                            mname = str(self._line_map_name(d, fallback_index=gi) or "").strip()
                            if mname and mname in mtmap:
                                tp = mtmap.get(mname)
                                src = "map_targets"
                        if not tp:
                            lbl = str((d or {}).get("label", "") or "").strip()
                            if lbl and lbl in ltmap:
                                tp = ltmap.get(lbl)
                                src = "label_targets"
                            else:
                                src = "fallback"
                    try:
                        self.h._runtime_debug.emit(
                            "runtime.multiline_v2.ghost.render.line_target",
                            {
                                "gi": int(gi),
                                "base_index": int(bidx),
                                "label": str((d or {}).get("label", "") or ""),
                                "tp_source": str(src),
                                "target_x": (round(float(tp[0]), 6) if tp else None),
                                "target_y": (round(float(tp[1]), 6) if tp else None),
                            },
                        )
                    except Exception:
                        pass
                if tp:
                    x1 = self.h._to_rel_value(float((tp or (x_rel, y_rel))[0]), 0.0)
                    y1 = self.h._to_rel_value(float((tp or (x_rel, y_rel))[1]), 0.0)
                    if orientation == "vertical":
                        x2 = float(x1)
                        y2 = 1.0
                    else:
                        x2 = 1.0
                        y2 = float(y1)
                else:
                    off_i = float(offs[gi]) if gi < len(offs) else 0.0
                    if orientation == "vertical":
                        dx_rel = float(self.h._multiline_mm_to_rel(float(off_i), 0.0)[0])
                        x1 = float(x_rel) + float(dx_rel)
                        y1 = float(y_rel)
                        x2 = float(x1)
                        y2 = 1.0
                    else:
                        dy_rel = float(self.h._multiline_mm_to_rel(0.0, float(off_i))[1])
                        x1 = float(x_rel)
                        y1 = float(y_rel) + float(dy_rel)
                        x2 = 1.0
                        y2 = float(y1)
                p1 = self.h._rel_to_scene_point(float(x1), float(y1))
                p2 = self.h._rel_to_scene_point(float(x2), float(y2))
                col = self.h._normalize_color_text((d or {}).get("color", "#1f3f5f")) or "#1f3f5f"
                pen = QtGui.QPen(QtGui.QColor(col))
                try:
                    pen.setWidthF(max(0.2, float((d or {}).get("line_w", 1.0) or 1.0)))
                except Exception:
                    pen.setWidthF(1.0)
                self.h._apply_line_style_to_pen(pen, d or {})
                scene.addLine(float(p1.x()), float(p1.y()), float(p2.x()), float(p2.y()), pen).setZValue(258.0)
                try:
                    sarr = "none" if bool(hv2.get("branch_anchor", False)) else str((d or {}).get("start_symbol", "none") or "none").strip().lower()
                    earr = "none" if bool(hv2.get("branch_anchor", False)) else str((d or {}).get("end_symbol", "none") or "none").strip().lower()
                    self.draw_arrow(scene, p1, (float(p1.x()) - float(p2.x()), float(p1.y()) - float(p2.y())), sarr, pen, z=258.6)
                    self.draw_arrow(scene, p2, (float(p2.x()) - float(p1.x()), float(p2.y()) - float(p1.y())), earr, pen, z=258.6)
                except Exception:
                    pass
                try:
                    lbl = str((d or {}).get("label", "") or "").strip()
                    if lbl:
                        offx_mm = float((cfg or {}).get("label_offset_x_mm", -4.0) or -4.0)
                        offy_mm = float((cfg or {}).get("label_offset_y_mm", -2.0) or -2.0)
                        dx_rel = float(self.h._multiline_mm_to_rel(offx_mm, 0.0)[0])
                        dy_rel = float(self.h._multiline_mm_to_rel(0.0, offy_mm)[1])
                        lpt = self.h._rel_to_scene_point(float(x1) + dx_rel, float(y1) + dy_rel)
                        t = scene.addText(str(lbl))
                        t.setDefaultTextColor(QtGui.QColor(210, 40, 130))
                        t.setFont(QtGui.QFont("Arial", 8))
                        t.setPos(float(lpt.x()), float(lpt.y()))
                        t.setZValue(259.0)
                        try:
                            t.setFlag(QtWidgets.QGraphicsItem.ItemIgnoresTransformations, True)
                        except Exception:
                            pass
                except Exception:
                    pass
                if bool(hv2.get("branch_anchor", False)):
                    rr = max(2.8, min(7.2, 4.4 / max(0.2, zoom)))
                    dpen = QtGui.QPen(QtGui.QColor(col))
                    dpen.setWidthF(max(0.8, 1.2 / max(0.2, zoom)))
                    dbr = QtGui.QBrush(QtGui.QColor(col))
                    scene.addEllipse(
                        QtCore.QRectF(float(p1.x()) - rr, float(p1.y()) - rr, 2.0 * rr, 2.0 * rr),
                        dpen,
                        dbr,
                    ).setZValue(261.0)
            try:
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.ghost.render.prestart",
                    {
                        "lines": int(len(defs)),
                        "orientation": str(orientation),
                        "x_rel": float(x_rel),
                        "y_rel": float(y_rel),
                        "branch_anchor": bool(hv2.get("branch_anchor", False)),
                        "targets_count": int(len(dict(tmap or {}))),
                    },
                )
            except Exception:
                pass
        except Exception:
            pass

    def move_prestart(self, scene_pt):
        try:
            x_rel, y_rel = self.h._shape_rel_from_scene(scene_pt, snap=False)
            sx, sy, pin_snap = self.pin_or_sheet_snap(scene_pt, x_rel, y_rel)
            x_rel, y_rel = float(sx), float(sy)
            cfg = self.config(getattr(self.h, "_multiline_tool_config", None))
            order_vec = list(range(int(len(list((cfg or {}).get("lines", []) or [])))))
            orientation = self.orientation()
            defs = list((cfg or {}).get("lines", []) or [])
            session_order = []
            session_map_names = []
            for gi in order_vec:
                try:
                    lbl = str(self._quick_id(defs[int(gi)], fallback_index=gi) or "").strip()
                except Exception:
                    lbl = ""
                session_map_names.append(str(lbl))
                session_order.append("{gi}:{lbl}".format(gi=int(gi), lbl=str(lbl)))
            session_id = "|".join(session_order)
            anchor = self.anchor_from_hover(scene_pt, cfg, orientation, order_vector=order_vec)
            if pin_snap and not isinstance(anchor, dict):
                offs = self.offsets_mm(len(defs), float((cfg or {}).get("spacing_mm", 5.0) or 5.0))
                targets = {}
                label_targets = {}
                base_targets = {}
                map_targets = {}
                for gi in range(len(defs)):
                    try:
                        off_i = float(offs[gi]) if gi < len(offs) else 0.0
                        if str(orientation) == "vertical":
                            dx_rel = float(self.h._multiline_mm_to_rel(float(off_i), 0.0)[0])
                            tx = self.h._to_rel_value(float(x_rel) + float(dx_rel), 0.0)
                            ty = self.h._to_rel_value(float(y_rel), 0.0)
                        else:
                            dy_rel = float(self.h._multiline_mm_to_rel(0.0, float(off_i))[1])
                            tx = self.h._to_rel_value(float(x_rel), 0.0)
                            ty = self.h._to_rel_value(float(y_rel) + float(dy_rel), 0.0)
                        tp = (float(tx), float(ty))
                        targets[int(gi)] = tp
                        base_targets[int(gi)] = tp
                        lbl = str((defs[int(gi)] or {}).get("label", "") or "").strip()
                        if lbl:
                            label_targets[str(lbl)] = tp
                        mname = str(self._line_map_name(defs[int(gi)], fallback_index=gi) or "").strip()
                        if mname:
                            map_targets[str(mname)] = tp
                    except Exception:
                        continue
                anchor = {
                    "x_rel": float(x_rel),
                    "y_rel": float(y_rel),
                    "line_index": 0,
                    "label": "",
                    "targets": dict(targets),
                    "base_targets": dict(base_targets),
                    "label_targets": dict(label_targets),
                    "map_targets": dict(map_targets),
                    "order_vector": list(order_vec),
                    "target_orientation": "",
                    "distance_px": 0.0,
                    "pin_anchor": True,
                    "session_id": str(session_id),
                    "mapping_mode": "map_name",
                }
            elif pin_snap and isinstance(anchor, dict):
                # Keep dock-trigger mapping authoritative; pin snap may shift
                # anchor coordinates later but must not replace target maps.
                anchor["pin_anchor"] = True
            if isinstance(anchor, dict):
                # Snap is authoritative for prestart ghost. Shift full anchor
                # target sets by the same delta so docking relation is preserved.
                try:
                    ax = float(anchor.get("x_rel", x_rel) or x_rel)
                    ay = float(anchor.get("y_rel", y_rel) or y_rel)
                except Exception:
                    ax = float(x_rel)
                    ay = float(y_rel)
                dx = float(x_rel) - float(ax)
                dy = float(y_rel) - float(ay)
                for km in ("targets", "base_targets", "label_targets", "map_targets"):
                    mp = dict(anchor.get(km, {}) or {})
                    shifted = {}
                    for k, v in mp.items():
                        try:
                            tx = float((v or (0.0, 0.0))[0])
                            ty = float((v or (0.0, 0.0))[1])
                            shifted[k] = (
                                self.h._to_rel_value(float(tx) + float(dx), 0.0),
                                self.h._to_rel_value(float(ty) + float(dy), 0.0),
                            )
                        except Exception:
                            shifted[k] = v
                    anchor[km] = shifted
                anchor["x_rel"] = float(x_rel)
                anchor["y_rel"] = float(y_rel)
                anchor["session_id"] = str(session_id)
                if str(anchor.get("mapping_mode", "") or "").strip().lower() not in ("map_name", "index"):
                    anchor["mapping_mode"] = ("map_name" if bool(dict(anchor.get("map_targets", {}) or {})) else "index")
            self.h._multiline_v2_hover_preview = {
                "x_rel": float(x_rel),
                "y_rel": float(y_rel),
                "config": dict(cfg or {}),
                "orientation": str(orientation),
                "branch_anchor": bool(isinstance(anchor, dict)),
                "anchor_info": dict(anchor or {}),
                "order_vector": list(order_vec),
                "session_id": str(session_id),
                "session_order": list(session_order),
                "master_map_names": list(session_map_names),
            }
            try:
                ainfo = dict(anchor or {})
                mt = dict(ainfo.get("map_targets", {}) or {})
                tt = dict(ainfo.get("targets", {}) or {})
                rows = []
                mapping_mode = str(ainfo.get("mapping_mode", "") or "").strip().lower()
                strict_map = bool(mapping_mode == "map_name" and len(mt))
                for pos, gi in enumerate(order_vec):
                    d = dict(defs[int(gi)] or {})
                    mname = str(self._line_map_name(d, fallback_index=gi) or "").strip()
                    if bool(strict_map):
                        tp = mt.get(mname) if mname in mt else None
                    else:
                        tp = mt.get(mname) if mname in mt else tt.get(int(gi))
                    rows.append(
                        {
                            "order_pos": int(pos),
                            "gi": int(gi),
                            "map_name": str(mname),
                            "label": str((d or {}).get("label", "") or ""),
                            "target_x": (round(float(tp[0]), 6) if tp else None),
                            "target_y": (round(float(tp[1]), 6) if tp else None),
                        }
                    )
                self._emit_mapping_rows(
                    "runtime.multiline_v2.map.prestart",
                    rows,
                    {
                        "session_id": str(session_id),
                        "orientation": str(orientation),
                        "branch_anchor": bool(isinstance(anchor, dict)),
                        "mapping_mode": str(mapping_mode or ("map_name" if bool(mt) else "index")),
                    },
                )
            except Exception:
                pass
            try:
                ainfo = dict(anchor or {})
                _ali = ainfo.get("line_index", None)
                ali = int(_ali) if _ali is not None else -1
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.ghost.prestart.handshake",
                    {
                        "orientation": str(orientation),
                        "order_vector": list(order_vec),
                        "session_id": str(session_id),
                        "session_order": list(session_order),
                        "anchor_line_index": int(ali),
                        "anchor_order_vector": list(ainfo.get("order_vector", []) or []),
                        "mapping_mode": str(ainfo.get("mapping_mode", "") or ("map_name" if bool(dict(ainfo.get("map_targets", {}) or {})) else "index")),
                        "targets_keys": [int(k) for k in list(dict(ainfo.get("targets", {}) or {}).keys())],
                        "base_targets_keys": [int(k) for k in list(dict(ainfo.get("base_targets", {}) or {}).keys())],
                    },
                )
            except Exception:
                pass
            try:
                ainfo = dict(anchor or {})
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.handshake.prestart",
                    {
                        "session_id": str(session_id),
                        "orientation": str(orientation),
                        "order_vector": list(order_vec),
                        "mapping_mode": str(ainfo.get("mapping_mode", "") or ("map_name" if bool(dict(ainfo.get("map_targets", {}) or {})) else "index")),
                        "has_anchor": bool(isinstance(anchor, dict)),
                    },
                )
            except Exception:
                pass
            self.h._shape_snap_marker = {"x": float(x_rel), "y": float(y_rel)}
            try:
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.ghost.prestart",
                    {"x_rel": float(x_rel), "y_rel": float(y_rel), "orientation": str(orientation)},
                )
            except Exception:
                pass
            self.h._redraw_preview()
            self.h._hide_inline_drag_editor()
            return True
        except Exception:
            self.h._multiline_v2_hover_preview = None
            self.h._redraw_preview()
            self.h._hide_inline_drag_editor()
            return True

    def press_start(self, scene_pt, active_draw_layer_id):
        x_rel, y_rel = self.h._shape_rel_from_scene(scene_pt, snap=False)
        sx, sy, _pin_snap = self.pin_or_sheet_snap(scene_pt, x_rel, y_rel)
        x_rel, y_rel = float(sx), float(sy)
        try:
            hp2 = dict(getattr(self.h, "_multiline_v2_hover_preview", {}) or {})
        except Exception:
            hp2 = {}
        # Quick Select is master: always build from current config.
        cfg = self.config(getattr(self.h, "_multiline_tool_config", None))
        defs = list((cfg or {}).get("lines", []) or [])
        if not defs:
            try:
                self.h._runtime_debug.emit("runtime.multiline_v2.start.skip_no_active_lines", True)
            except Exception:
                pass
            return False
        cur_order_vec = list(range(int(len(defs))))
        cur_map_names = []
        for gi in cur_order_vec:
            try:
                cur_map_names.append(str(self._quick_id(defs[int(gi)], fallback_index=gi) or "").strip())
            except Exception:
                cur_map_names.append("")
        hp_map_names = [str(v or "").strip() for v in list(hp2.get("master_map_names", []) or [])]
        hp_compatible = bool(hp2) and (list(hp_map_names) == list(cur_map_names))
        if not bool(hp_compatible):
            try:
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.start.master_mismatch",
                    {"hover": list(hp_map_names), "master": list(cur_map_names)},
                )
            except Exception:
                pass
        a2 = dict(hp2.get("anchor_info", {}) or {}) if (bool(hp_compatible) and bool(hp2.get("branch_anchor", False))) else {}
        if a2:
            x_rel = float(a2.get("x_rel", x_rel) or x_rel)
            y_rel = float(a2.get("y_rel", y_rel) or y_rel)
        orientation = str(hp2.get("orientation", self.orientation()) or self.orientation()).strip().lower()
        if orientation not in ("horizontal", "vertical"):
            orientation = self.orientation()
        order_vec = list(cur_order_vec)
        session_order = ["{gi}:{lbl}".format(gi=int(gi), lbl=str(cur_map_names[int(gi)] if int(gi) < len(cur_map_names) else "")) for gi in order_vec]
        session_id = "|".join(session_order)
        gid = "mlv2_" + str(self.h._next_shape_uid())
        idxs = self.h._multiline_create_segment(
            x_rel,
            y_rel,
            cfg,
            active_draw_layer_id,
            group_id=gid,
            segment_index=0,
        )
        self.apply_segment(
            idxs,
            float(x_rel),
            float(y_rel),
            float(x_rel),
            float(y_rel),
            cfg,
            orientation,
            full_span=False,
        )
        if a2:
            self.apply_anchor_to_indices(idxs, a2, at_start=True)
        try:
            self.h._pin_connection_bind_multiline_indices(idxs, at_start=True)
        except Exception:
            pass
        try:
            if a2:
                self.h._pin_connection_set_multiline_anchor_axis_lock(
                    idxs,
                    at_start=True,
                    target_orientation=str(a2.get("target_orientation", "") or ""),
                )
        except Exception:
            pass
        self.h._shape_drawing = {
            "tool": "multiline_v2",
            "active_indices": list(idxs),
            "segments": [],
            # Corner hook must start only after first segment confirm (2nd left click).
            "pending_join_indices": [],
            "pending_join_corner_id": "",
            "pending_join_flip": False,
            "live_corner_anchor": {},
            "corner_normal_sign_seed": 0,
            "group_id": str(gid),
            "start_x": float(x_rel),
            "start_y": float(y_rel),
            "click_mode": True,
            "clicks": 1,
            "config": dict(cfg or {}),
            "orientation": str(orientation),
            "start_branch_anchor": dict(a2 or {}),
            "order_vector": list(order_vec),
            "session_id": str(session_id),
        }
        try:
            ainfo = dict(a2 or {})
            mt = dict(ainfo.get("map_targets", {}) or {})
            tt = dict(ainfo.get("targets", {}) or {})
            mapping_mode = str(ainfo.get("mapping_mode", "") or "").strip().lower()
            strict_map = bool(mapping_mode == "map_name" and len(mt))
            rows = []
            for pos, idx in enumerate(list(idxs or [])):
                if int(idx) < 0 or int(idx) >= len(self.h._shapes):
                    continue
                row = dict(self.h._shapes[int(idx)] or {})
                mname = str(row.get("ml_map_name", "") or "").strip()
                try:
                    _li = row.get("ml_line_index", None)
                    li = int(_li) if _li is not None else -1
                except Exception:
                    li = -1
                if bool(strict_map):
                    tp = mt.get(mname) if mname in mt else None
                else:
                    tp = mt.get(mname) if mname in mt else tt.get(int(li))
                rows.append(
                    {
                        "order_pos": int(pos),
                        "shape_idx": int(idx),
                        "ml_line_index": int(li),
                        "map_name": str(mname),
                        "label": str(row.get("ml_label", "") or ""),
                        "target_x": (round(float(tp[0]), 6) if tp else None),
                        "target_y": (round(float(tp[1]), 6) if tp else None),
                    }
                )
            self._emit_mapping_rows(
                "runtime.multiline_v2.map.start",
                rows,
                {
                    "session_id": str(session_id),
                    "orientation": str(orientation),
                    "mapping_mode": str(mapping_mode or ("map_name" if bool(mt) else "index")),
                },
            )
        except Exception:
            pass
        try:
            ainfo = dict(a2 or {})
            self.h._runtime_debug.emit(
                "runtime.multiline_v2.handshake.start",
                {
                    "session_id": str(session_id),
                    "orientation": str(orientation),
                    "order_vector": list(order_vec),
                    "mapping_mode": str(ainfo.get("mapping_mode", "") or ("map_name" if bool(dict(ainfo.get("map_targets", {}) or {})) else "index")),
                    "has_anchor": bool(bool(a2)),
                },
            )
        except Exception:
            pass
        try:
            self.h._runtime_debug.emit("runtime.multiline_v2.start", {"x_rel": float(x_rel), "y_rel": float(y_rel), "orientation": str(orientation)})
        except Exception:
            pass
        self.h._refresh_shape_list(keep_idx=(idxs[0] if idxs else None))
        self.h._redraw_preview()
        self.h._show_inline_drag_editor(scene_pt)
        return True

    def press_confirm(self, scene_pt, state):
        x_rel, y_rel = self.h._shape_rel_from_scene(scene_pt, snap=False)
        raw_x_rel = float(x_rel)
        raw_y_rel = float(y_rel)
        sx, sy, _pin_snap = self.pin_or_sheet_snap(scene_pt, x_rel, y_rel)
        x_rel, y_rel = float(sx), float(sy)
        cfg = dict(state.get("config", {}) or {})
        active = [int(i) for i in list(state.get("active_indices", []) or []) if 0 <= int(i) < len(self.h._shapes)]
        orientation = self.orientation()
        start_anchor = dict(state.get("start_branch_anchor", {}) or {})
        # For anchored multiline drawing, endpoint must follow raw mouse XY.
        seg_mouse_x = float(raw_x_rel) if bool(start_anchor) else float(x_rel)
        seg_mouse_y = float(raw_y_rel) if bool(start_anchor) else float(y_rel)
        end_x, end_y = self.apply_segment(
            active,
            float(state.get("start_x", x_rel) or x_rel),
            float(state.get("start_y", y_rel) or y_rel),
            float(seg_mouse_x),
            float(seg_mouse_y),
            cfg,
            orientation,
            full_span=False,
        )
        if start_anchor:
            self.apply_anchor_to_indices(active, start_anchor, at_start=True)
            try:
                if not bool(self._realign_parallel_from_mouse(active, start_anchor, raw_x_rel, raw_y_rel)):
                    # Fallback for safety.
                    self.h._multiline_realign_parallel_from_start(active)
                self._enforce_endpoint_axis_from_master(active, start_anchor, orientation)
            except Exception:
                pass
            try:
                self.h._pin_connection_set_multiline_anchor_axis_lock(
                    active,
                    at_start=True,
                    target_orientation=str(start_anchor.get("target_orientation", "") or ""),
                )
            except Exception:
                pass
        # Corner hook only after at least one segment already confirmed.
        segs_now = [list(s) for s in list(state.get("segments", []) or []) if isinstance(s, (list, tuple)) and s]
        if len(segs_now) > 0:
            try:
                if not bool(dict(state.get("live_corner_anchor", {}) or {})):
                    seed = int(state.get("corner_normal_sign_seed", 0) or 0)
                    if seed in (-1, 1):
                        state["live_corner_anchor"] = {"normal_sign": int(seed)}
            except Exception:
                pass
            try:
                self._v2_ensure_pending_for_corner(state, orientation, start_anchor=start_anchor)
                cfg_corner = dict(cfg or {})
                cfg_corner["_v2_mouse_end_rel"] = (float(x_rel), float(y_rel))
                self._v2_corner_hook_live(state, cfg_corner)
            except Exception:
                pass
            try:
                lk_live = dict(state.get("live_corner_anchor", {}) or {})
                ns = int(lk_live.get("normal_sign", 0) or 0)
                if ns in (-1, 1):
                    state["corner_normal_sign_seed"] = int(ns)
            except Exception:
                pass
            try:
                self._v2_ensure_pending_for_corner(state, orientation, start_anchor=start_anchor)
                self._v2_corner_hook_commit(state)
            except Exception:
                pass
            try:
                lk_commit = dict(state.get("live_corner_anchor", {}) or {})
                ns = int(lk_commit.get("normal_sign", 0) or 0)
                if ns in (-1, 1):
                    state["corner_normal_sign_seed"] = int(ns)
            except Exception:
                pass
            try:
                # After each confirmed corner, clear hook state so the next corner
                # starts as a fresh cycle (2nd/3rd/... corners).
                state["live_corner_anchor"] = {}
                state["pending_join_flip"] = False
                self.h._shape_drawing = dict(state)
                self.h._runtime_debug.emit("runtime.multiline_v2.corner_hook.reset_after_confirm", True)
            except Exception:
                pass
        else:
            try:
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.corner_hook.skip_first_segment",
                    {"reason": "await_second_left_click"},
                )
            except Exception:
                pass
        try:
            rows = []
            ainfo = dict(start_anchor or {})
            mapping_mode = str(ainfo.get("mapping_mode", "") or "").strip().lower()
            for pos, idx in enumerate(list(active or [])):
                if int(idx) < 0 or int(idx) >= len(self.h._shapes):
                    continue
                row = dict(self.h._shapes[int(idx)] or {})
                try:
                    _li = row.get("ml_line_index", None)
                    li = int(_li) if _li is not None else -1
                except Exception:
                    li = -1
                rows.append(
                    {
                        "order_pos": int(pos),
                        "shape_idx": int(idx),
                        "ml_line_index": int(li),
                        "map_name": str(row.get("ml_map_name", "") or ""),
                        "label": str(row.get("ml_label", "") or ""),
                        "x1": round(float(row.get("x1_rel", 0.0) or 0.0), 6),
                        "y1": round(float(row.get("y1_rel", 0.0) or 0.0), 6),
                        "x2": round(float(row.get("x2_rel", 0.0) or 0.0), 6),
                        "y2": round(float(row.get("y2_rel", 0.0) or 0.0), 6),
                    }
                )
            self._emit_mapping_rows(
                "runtime.multiline_v2.map.confirm",
                rows,
                {
                    "session_id": str(state.get("session_id", "") or ""),
                    "orientation": str(orientation),
                    "mapping_mode": str(mapping_mode or ("map_name" if bool(dict(ainfo.get("map_targets", {}) or {})) else "index")),
                },
            )
        except Exception:
            pass
        try:
            ainfo = dict(start_anchor or {})
            self.h._runtime_debug.emit(
                "runtime.multiline_v2.handshake.confirm",
                {
                    "session_id": str(state.get("session_id", "") or ""),
                    "orientation": str(orientation),
                    "order_vector": list(state.get("order_vector", []) or []),
                    "mapping_mode": str(ainfo.get("mapping_mode", "") or ("map_name" if bool(dict(ainfo.get("map_targets", {}) or {})) else "index")),
                    "has_anchor": bool(bool(start_anchor)),
                },
            )
        except Exception:
            pass
        skip_end_rebind = False
        try:
            ainfo = dict(start_anchor or {})
            mapping_mode = str(ainfo.get("mapping_mode", "") or "").strip().lower()
            has_map_targets = bool(dict(ainfo.get("map_targets", {}) or {}))
            # For dock/anchor workflow, endpoint geometry from live solver is authoritative.
            # End pin-rebind would remap each line independently and break shared endpoint/length behavior.
            skip_end_rebind = bool(start_anchor) or bool(mapping_mode == "map_name" and has_map_targets)
        except Exception:
            skip_end_rebind = False
        try:
            if not bool(skip_end_rebind):
                self.h._pin_connection_bind_multiline_indices(active, at_start=False)
        except Exception:
            pass
        try:
            if not bool(skip_end_rebind):
                self.h._pin_connection_enforce_orthogonal_fully_bound_multiline()
            else:
                self.h._runtime_debug.emit(
                    "runtime.multiline_v2.confirm.skip_end_rebind",
                    {
                        "reason": "map_name_handshake",
                        "session_id": str(state.get("session_id", "") or ""),
                        "active_count": int(len(list(active or []))),
                    },
                )
        except Exception:
            pass
        layer_id = self.h._current_layer_id() or self.h._current_draw_layer_id_or_warn()
        if not str(layer_id or "").strip():
            return True
        self.insert_label_text_shapes(active, str(layer_id))
        segs = [list(s) for s in list(state.get("segments", []) or []) if isinstance(s, (list, tuple)) and s]
        if active:
            segs.append(list(active))
        new_idxs = self.h._multiline_create_segment(
            float(end_x),
            float(end_y),
            cfg,
            str(layer_id),
            group_id=str(state.get("group_id", "") or ""),
            segment_index=int(len(segs)),
        )
        self.seed_from_previous(active, new_idxs)
        self.apply_segment(
            new_idxs,
            float(end_x),
            float(end_y),
            float(end_x),
            float(end_y),
            cfg,
            orientation,
            full_span=False,
        )
        next_anchor = self._v2_anchor_from_segment_end(active, fallback_anchor=start_anchor)
        self.h._shape_drawing = {
            "tool": "multiline_v2",
            "active_indices": list(new_idxs),
            "segments": list(segs),
            "pending_join_indices": list(active),
            "pending_join_corner_id": ("{gid}:{n}".format(gid=str(state.get("group_id", "") or ""), n=int(len(segs))) if str(state.get("group_id", "") or "") else ""),
            "pending_join_flip": False,
            "live_corner_anchor": {},
            "corner_normal_sign_seed": int(state.get("corner_normal_sign_seed", 0) or 0),
            "group_id": str(state.get("group_id", "") or ""),
            "start_x": float(end_x),
            "start_y": float(end_y),
            "click_mode": True,
            "clicks": 1,
            "config": dict(cfg or {}),
            "orientation": str(orientation),
            "start_branch_anchor": dict(next_anchor or {}),
            "order_vector": list(state.get("order_vector", []) or []),
            "session_id": str(state.get("session_id", "") or ""),
        }
        try:
            self.h._runtime_debug.emit("runtime.multiline_v2.segment.confirmed", int(len(segs)))
        except Exception:
            pass
        self.h._refresh_shape_list(keep_idx=(new_idxs[0] if new_idxs else None))
        self.h._redraw_preview()
        self.h._show_inline_drag_editor(scene_pt)
        return True

    def move_live(self, scene_pt, state):
        x_rel, y_rel = self.h._shape_rel_from_scene(scene_pt, snap=False)
        raw_x_rel = float(x_rel)
        raw_y_rel = float(y_rel)
        sx, sy, _pin_snap = self.pin_or_sheet_snap(scene_pt, x_rel, y_rel)
        x_rel, y_rel = float(sx), float(sy)
        active = [int(i) for i in list(state.get("active_indices", []) or []) if 0 <= int(i) < len(self.h._shapes)]
        cfg = dict(state.get("config", {}) or {})
        orientation = self.orientation()
        start_anchor = dict(state.get("start_branch_anchor", {}) or {})
        # For anchored multiline drawing, endpoint must follow raw mouse XY.
        seg_mouse_x = float(raw_x_rel) if bool(start_anchor) else float(x_rel)
        seg_mouse_y = float(raw_y_rel) if bool(start_anchor) else float(y_rel)
        end_x, end_y = self.apply_segment(
            active,
            float(state.get("start_x", x_rel) or x_rel),
            float(state.get("start_y", y_rel) or y_rel),
            float(seg_mouse_x),
            float(seg_mouse_y),
            cfg,
            orientation,
            full_span=False,
        )
        if start_anchor:
            self.apply_anchor_to_indices(active, start_anchor, at_start=True)
            try:
                if not bool(self._realign_parallel_from_mouse(active, start_anchor, raw_x_rel, raw_y_rel)):
                    # Fallback for safety.
                    self.h._multiline_realign_parallel_from_start(active)
                self._enforce_endpoint_axis_from_master(active, start_anchor, orientation)
            except Exception:
                pass
        # Corner hook only after at least one segment already confirmed.
        segs_now = [list(s) for s in list(state.get("segments", []) or []) if isinstance(s, (list, tuple)) and s]
        if len(segs_now) > 0:
            try:
                if not bool(dict(state.get("live_corner_anchor", {}) or {})):
                    seed = int(state.get("corner_normal_sign_seed", 0) or 0)
                    if seed in (-1, 1):
                        state["live_corner_anchor"] = {"normal_sign": int(seed)}
            except Exception:
                pass
            try:
                self._v2_ensure_pending_for_corner(state, orientation, start_anchor=start_anchor)
                cfg_corner = dict(cfg or {})
                cfg_corner["_v2_mouse_end_rel"] = (float(x_rel), float(y_rel))
                self._v2_corner_hook_live(state, cfg_corner)
            except Exception:
                pass
            try:
                lk_live = dict(state.get("live_corner_anchor", {}) or {})
                ns = int(lk_live.get("normal_sign", 0) or 0)
                if ns in (-1, 1):
                    state["corner_normal_sign_seed"] = int(ns)
            except Exception:
                pass
        state["orientation"] = str(orientation)
        state["live_end_x"] = float(end_x)
        state["live_end_y"] = float(end_y)
        self.h._shape_drawing = dict(state)
        self.h._shape_snap_marker = {"x": float(end_x), "y": float(end_y)}
        try:
            self.h._runtime_debug.emit(
                "runtime.multiline_v2.ghost.live",
                {"end_x": float(end_x), "end_y": float(end_y), "orientation": str(orientation)},
            )
        except Exception:
            pass
        self.h._redraw_preview()
        self.h._show_inline_drag_editor(scene_pt)
        return True
