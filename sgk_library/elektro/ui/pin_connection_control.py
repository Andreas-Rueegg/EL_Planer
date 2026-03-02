from __future__ import annotations

from typing import Dict, List, Optional, Sequence

from PySide2 import QtCore


class PinConnectionControl:
    """Auto-connection controller for symbol pins (singleline + multiline)."""

    def __init__(self, host):
        self.h = host
        self._install_multiline_v2_snap_proxy()

    def _install_multiline_v2_snap_proxy(self):
        try:
            orig = getattr(self.h, "_pcc_orig_snap_scene_to_symbol_pin", None)
            if not callable(orig):
                setattr(self.h, "_pcc_orig_snap_scene_to_symbol_pin", getattr(self.h, "_snap_scene_to_symbol_pin", None))

            def _proxy(scene_pt):
                return self._snap_scene_to_symbol_pin_proxy(scene_pt)

            setattr(self.h, "_snap_scene_to_symbol_pin", _proxy)
            setattr(self.h, "_pcc_snap_scene_proxy_installed", True)
            self._emit("runtime.pin_connection.snap_proxy.installed", True)
        except Exception:
            pass

    def _snap_scene_to_symbol_pin_proxy(self, scene_pt):
        try:
            if scene_pt is not None and self._is_multiline_v2_active():
                base_px = float(getattr(self.h, "_shape_snap_px_threshold", 5.0) or 5.0) * 3.0
                thr = self._threshold_px_from_mm(8.0, max(18.0, float(base_px)))
                ep = self.resolve_endpoint(scene_pt, threshold_px=thr)
                if isinstance(ep, dict):
                    sid = int(ep.get("shape_index", -1))
                    pt = QtCore.QPointF(ep.get("scene_point"))
                    try:
                        self.h._snap_pin_scene_pt = QtCore.QPointF(pt)
                    except Exception:
                        pass
                    self._emit(
                        "runtime.pin_connection.snap_proxy.hit",
                        {"shape_index": int(sid), "threshold_px": round(float(thr), 3)},
                    )
                    return (int(sid), QtCore.QPointF(pt))
        except Exception:
            pass
        try:
            orig = getattr(self.h, "_pcc_orig_snap_scene_to_symbol_pin", None)
            if callable(orig):
                return orig(scene_pt)
        except Exception:
            pass
        return (None, None)

    def _emit(self, key: str, value):
        try:
            dbg = getattr(self.h, "_runtime_debug", None)
            if dbg is not None:
                dbg.emit(str(key), value)
        except Exception:
            pass

    @staticmethod
    def _to_int_default(value, default: int = -1) -> int:
        try:
            if value is None:
                return int(default)
            if isinstance(value, str):
                vv = str(value).strip()
                if not vv:
                    return int(default)
                return int(vv)
            return int(value)
        except Exception:
            return int(default)

    def _threshold_px_from_mm(self, mm_value: float, fallback_px: float) -> float:
        px = float(fallback_px)
        try:
            units = float(self.h._input_value_to_units(float(mm_value), "mm", axis="x"))
            dx_rel = float(self.h._units_to_rel_dx(units))
            p0 = self.h._rel_to_scene_point(0.0, 0.0)
            p1 = self.h._rel_to_scene_point(float(dx_rel), 0.0)
            mm_px = abs(float(p1.x()) - float(p0.x()))
            if mm_px > 0.0:
                px = max(float(px), float(mm_px))
        except Exception:
            pass
        return float(px)

    def _is_multiline_v2_active(self) -> bool:
        try:
            tool = str(getattr(self.h, "_shape_tool", "") or "").strip().lower()
            if tool == "multiline_v2":
                return True
        except Exception:
            pass
        try:
            sd = dict(getattr(self.h, "_shape_drawing", {}) or {})
            if str(sd.get("tool", "") or "").strip().lower() == "multiline_v2":
                return True
        except Exception:
            pass
        return False

    def _line_length_sq_rel(self, row: Dict) -> float:
        try:
            x1 = float((row or {}).get("x1_rel", 0.0) or 0.0)
            y1 = float((row or {}).get("y1_rel", 0.0) or 0.0)
            x2 = float((row or {}).get("x2_rel", 0.0) or 0.0)
            y2 = float((row or {}).get("y2_rel", 0.0) or 0.0)
            dx = float(x2) - float(x1)
            dy = float(y2) - float(y1)
            return float(dx * dx + dy * dy)
        except Exception:
            return 0.0

    def _drawn_line_indices(self, idxs: Sequence[int], min_len_sq: float = 1e-10) -> List[int]:
        out: List[int] = []
        shapes = list(getattr(self.h, "_shapes", []) or [])
        for idx in [int(i) for i in list(idxs or []) if 0 <= int(i) < len(shapes)]:
            row = shapes[int(idx)]
            try:
                if str((row or {}).get("type", "") or "").strip().lower() != "line":
                    continue
            except Exception:
                continue
            if float(self._line_length_sq_rel(row)) <= float(min_len_sq):
                continue
            out.append(int(idx))
        return list(out)

    def _shape_index_for_row(self, row: Dict) -> int:
        shapes = list(getattr(self.h, "_shapes", []) or [])
        for idx, cur in enumerate(shapes):
            if cur is row:
                return int(idx)
        uid = ""
        try:
            uid = str((row or {}).get("uid", "") or "").strip()
        except Exception:
            uid = ""
        if uid:
            for idx, cur in enumerate(shapes):
                try:
                    if str((cur or {}).get("uid", "") or "").strip() == uid:
                        return int(idx)
                except Exception:
                    continue
        return -1

    def _next_shape_group_id(self) -> str:
        try:
            fn = getattr(self.h, "_next_shape_group_id", None)
            if callable(fn):
                gid = str(fn() or "").strip()
                if gid:
                    return str(gid)
        except Exception:
            pass
        used = set()
        seq = 0
        for row in list(getattr(self.h, "_shapes", []) or []):
            gid = str((row or {}).get("shape_group_id", "") or "").strip()
            if not gid:
                continue
            used.add(gid)
            if gid.lower().startswith("g"):
                try:
                    seq = max(seq, int(gid[1:]))
                except Exception:
                    pass
        seq += 1
        gid = "g%04d" % int(seq)
        while gid in used:
            seq += 1
            gid = "g%04d" % int(seq)
        return str(gid)

    def _auto_group_shape_indexes(self, indexes: Sequence[int]) -> int:
        shapes = list(getattr(self.h, "_shapes", []) or [])
        idxs = sorted(set([int(i) for i in list(indexes or []) if 0 <= int(i) < len(shapes)]))
        if len(idxs) < 2:
            return 0
        existing = []
        for idx in idxs:
            gid = str((shapes[int(idx)] or {}).get("shape_group_id", "") or "").strip()
            if gid:
                existing.append(str(gid))
        existing = sorted(set(existing))
        use_gid = str(existing[0]) if existing else str(self._next_shape_group_id() or "")
        if not use_gid:
            return 0
        changed = 0
        # Merge existing groups to a single target group.
        if len(existing) > 1:
            merge_set = set(existing)
            for row in list(getattr(self.h, "_shapes", []) or []):
                gid = str((row or {}).get("shape_group_id", "") or "").strip()
                if gid and gid in merge_set and gid != use_gid:
                    row["shape_group_id"] = str(use_gid)
                    changed += 1
        for idx in idxs:
            row = shapes[int(idx)]
            if str((row or {}).get("shape_group_id", "") or "").strip() != use_gid:
                row["shape_group_id"] = str(use_gid)
                changed += 1
        if changed > 0:
            try:
                collapsed = set(getattr(self.h, "_shape_group_collapsed", set()) or set())
                if use_gid in collapsed:
                    collapsed.discard(use_gid)
                    setattr(self.h, "_shape_group_collapsed", collapsed)
            except Exception:
                pass
            self._emit(
                "runtime.pin_connection.auto_group",
                {"group_id": str(use_gid), "count": int(len(idxs)), "changed": int(changed)},
            )
        return int(changed)

    def _line_axis_kind(self, row: Dict) -> str:
        try:
            x1 = float((row or {}).get("x1_rel", 0.0) or 0.0)
            y1 = float((row or {}).get("y1_rel", 0.0) or 0.0)
            x2 = float((row or {}).get("x2_rel", 0.0) or 0.0)
            y2 = float((row or {}).get("y2_rel", 0.0) or 0.0)
            dx = abs(float(x2) - float(x1))
            dy = abs(float(y2) - float(y1))
            return "horizontal" if dx >= dy else "vertical"
        except Exception:
            return "horizontal"

    def _ordered_pin_matches(self, line_rows: Sequence, pins: Sequence, axis: str) -> List[tuple]:
        # Returns tuples: (line_idx, row, spt, pin_idx, pin_scene_pt, pin_dict)
        items = []
        for ent in list(line_rows or []):
            if not isinstance(ent, (list, tuple)) or len(ent) < 3:
                continue
            try:
                items.append((int(ent[0]), ent[1], QtCore.QPointF(ent[2])))
            except Exception:
                continue
        pin_items = []
        for p in list(pins or []):
            if not isinstance(p, (list, tuple)) or len(p) < 3:
                continue
            try:
                pin_items.append((int(p[0]), QtCore.QPointF(p[1]), dict(p[2] or {})))
            except Exception:
                continue
        if not items or not pin_items:
            return []

        axis_kind = str(axis or "horizontal").strip().lower()
        if axis_kind not in ("horizontal", "vertical"):
            axis_kind = "horizontal"

        # Determine symbol side facing the line endpoints.
        xs = [float(pp[1].x()) for pp in pin_items]
        ys = [float(pp[1].y()) for pp in pin_items]
        cx = (min(xs) + max(xs)) * 0.5 if xs else 0.0
        cy = (min(ys) + max(ys)) * 0.5 if ys else 0.0
        mean_lx = sum([float(it[2].x()) for it in items]) / float(len(items))
        mean_ly = sum([float(it[2].y()) for it in items]) / float(len(items))

        if axis_kind == "horizontal":
            side = "left" if float(mean_lx) <= float(cx) else "right"
            side_pins = [pp for pp in pin_items if (float(pp[1].x()) <= float(cx) if side == "left" else float(pp[1].x()) >= float(cx))]
            line_sorted = sorted(items, key=lambda it: float(it[2].y()))
            pin_sorted = sorted((side_pins if side_pins else pin_items), key=lambda pp: float(pp[1].y()))
            line_coord = [float(it[2].y()) for it in line_sorted]
            pin_coord = [float(pp[1].y()) for pp in pin_sorted]
        else:
            side = "bottom" if float(mean_ly) <= float(cy) else "top"
            side_pins = [pp for pp in pin_items if (float(pp[1].y()) <= float(cy) if side == "bottom" else float(pp[1].y()) >= float(cy))]
            line_sorted = sorted(items, key=lambda it: float(it[2].x()))
            pin_sorted = sorted((side_pins if side_pins else pin_items), key=lambda pp: float(pp[1].x()))
            line_coord = [float(it[2].x()) for it in line_sorted]
            pin_coord = [float(pp[1].x()) for pp in pin_sorted]

        if not pin_sorted:
            return []

        n_lines = int(len(line_sorted))
        n_pins = int(len(pin_sorted))
        assigned = []

        if n_pins >= n_lines:
            # Choose contiguous pin window with minimal perpendicular error.
            best_s = 0
            best_err = None
            last_start = int(n_pins - n_lines)
            for s in range(last_start + 1):
                err = 0.0
                ok = True
                for i in range(n_lines):
                    try:
                        d = float(line_coord[i]) - float(pin_coord[s + i])
                        err += float(d * d)
                    except Exception:
                        ok = False
                        break
                if not ok:
                    continue
                if best_err is None or float(err) < float(best_err):
                    best_err = float(err)
                    best_s = int(s)
            for i in range(n_lines):
                li = line_sorted[i]
                pp = pin_sorted[int(best_s + i)]
                assigned.append((int(li[0]), li[1], QtCore.QPointF(li[2]), int(pp[0]), QtCore.QPointF(pp[1]), dict(pp[2] or {})))
            return assigned

        # Fallback: less pins than lines -> unique nearest in order.
        available = list(pin_sorted)
        for i, li in enumerate(line_sorted):
            if not available:
                break
            target = float(line_coord[i])
            best_j = 0
            best_d = None
            for j, pp in enumerate(available):
                cur = float(pp[1].y()) if axis_kind == "horizontal" else float(pp[1].x())
                d = abs(float(target) - float(cur))
                if best_d is None or float(d) < float(best_d):
                    best_d = float(d)
                    best_j = int(j)
            pp = available.pop(int(best_j))
            assigned.append((int(li[0]), li[1], QtCore.QPointF(li[2]), int(pp[0]), QtCore.QPointF(pp[1]), dict(pp[2] or {})))
        return assigned

    def find_nearest_pin(self, scene_pt, threshold_px: Optional[float] = None):
        if scene_pt is None:
            return None
        try:
            zoom = abs(float(self.h.preview.transform().m11()))
        except Exception:
            zoom = 1.0
        zoom = max(0.05, float(zoom))
        if threshold_px is None:
            base_px = float(getattr(self.h, "_shape_snap_px_threshold", 5.0) or 5.0) * 2.0
            threshold_px = self._threshold_px_from_mm(4.0, max(8.0, float(base_px)))
        # Ghost/prestart usability for Multiline V2:
        # increase catch radius so snap preview can trigger before click.
        if self._is_multiline_v2_active():
            threshold_px = max(float(threshold_px), self._threshold_px_from_mm(8.0, 18.0))
        threshold_scene = float(max(8.0, threshold_px)) / float(zoom)
        limit2 = float(threshold_scene) * float(threshold_scene)

        best = None
        best_d2 = None
        for sidx, row in enumerate(list(getattr(self.h, "_shapes", []) or [])):
            try:
                if str((row or {}).get("type", "") or "").strip().lower() != "symbol":
                    continue
            except Exception:
                continue
            try:
                pins = list(self.h._symbol_shape_pin_scene_points(row) or [])
            except Exception:
                pins = []
            for pidx, pt, pin in pins:
                try:
                    dx = float(scene_pt.x()) - float(pt.x())
                    dy = float(scene_pt.y()) - float(pt.y())
                    d2 = float(dx * dx + dy * dy)
                except Exception:
                    continue
                if d2 > limit2:
                    continue
                if best_d2 is None or d2 < best_d2:
                    best_d2 = float(d2)
                    best = {
                        "shape_index": int(sidx),
                        "pin_index": int(pidx),
                        "pin": dict(pin or {}),
                        "scene_point": QtCore.QPointF(pt),
                        "distance_scene": float(d2 ** 0.5),
                    }
        self._emit("runtime.pin_connection.nearest_found", bool(best is not None))
        return best

    def resolve_endpoint(self, scene_pt, threshold_px: Optional[float] = None):
        hit = self.find_nearest_pin(scene_pt, threshold_px=threshold_px)
        if not isinstance(hit, dict):
            return None
        try:
            rel_x, rel_y = self.h._shape_rel_from_scene(hit["scene_point"], snap=False)
        except Exception:
            return None
        out = {
            "shape_index": int(hit["shape_index"]),
            "pin_index": int(hit["pin_index"]),
            "pin": dict(hit.get("pin", {}) or {}),
            "scene_point": QtCore.QPointF(hit["scene_point"]),
            "x_rel": float(rel_x),
            "y_rel": float(rel_y),
        }
        self._emit(
            "runtime.pin_connection.endpoint",
            {
                "shape_index": int(out["shape_index"]),
                "pin_index": int(out["pin_index"]),
                "x_rel": round(float(out["x_rel"]), 6),
                "y_rel": round(float(out["y_rel"]), 6),
            },
        )
        return out

    def resolve_multiline_endpoints(self, scene_points: Sequence, threshold_px: Optional[float] = None) -> List[Optional[Dict]]:
        out: List[Optional[Dict]] = []
        for pt in list(scene_points or []):
            out.append(self.resolve_endpoint(pt, threshold_px=threshold_px))
        self._emit("runtime.pin_connection.multiline.count", int(len(out)))
        return out

    def _set_row_visible_override(self, row: Dict, visible: bool) -> bool:
        if not isinstance(row, dict):
            return False
        desired = 1 if bool(visible) else 0
        prev_vis = int(self._to_int_default((row or {}).get("visible", 1), 1))
        prev_ovr = int(self._to_int_default((row or {}).get("visible_override", 0), 0))
        row["visible"] = int(desired)
        row["visible_override"] = 1
        lid = str((row or {}).get("layer_id", "") or "")
        try:
            fn = getattr(self.h, "_layer_visible_for_id", None)
            if callable(fn) and bool(fn(lid)) == bool(desired):
                row["visible_override"] = 0
        except Exception:
            pass
        return bool(int(prev_vis) != int(row.get("visible", desired)) or int(prev_ovr) != int(row.get("visible_override", 0)))

    def _line_is_docked(self, row: Dict) -> bool:
        try:
            if str((row or {}).get("type", "") or "").strip().lower() != "line":
                return False
        except Exception:
            return False
        try:
            if bool(dict((row or {}).get("pin_conn_start", {}) or {})):
                return True
            if bool(dict((row or {}).get("pin_conn_end", {}) or {})):
                return True
        except Exception:
            pass
        try:
            al_s = str((row or {}).get("ml_anchor_axis_lock_start", "") or "").strip().lower()
            al_e = str((row or {}).get("ml_anchor_axis_lock_end", "") or "").strip().lower()
            if al_s in ("vertical", "horizontal") or al_e in ("vertical", "horizontal"):
                return True
        except Exception:
            pass
        return False

    def _set_docked_line_label_visibility(self, row: Dict, visible: bool, update_ui: bool = True) -> int:
        try:
            if str((row or {}).get("type", "") or "").strip().lower() != "line":
                return 0
        except Exception:
            return 0
        changed = 0
        desired_line = 1 if bool(visible) else 0
        prev_line = int(self._to_int_default((row or {}).get("ml_label_visible", 1), 1))
        if int(prev_line) != int(desired_line):
            row["ml_label_visible"] = int(desired_line)
            changed += 1

        line_idx = int(self._shape_index_for_row(row))
        line_uid = str((row or {}).get("uid", "") or "").strip()
        updated_label_idxs: List[int] = []
        if line_uid:
            shapes = list(getattr(self.h, "_shapes", []) or [])
            for idx, srow in enumerate(shapes):
                try:
                    if str((srow or {}).get("type", "") or "").strip().lower() != "text":
                        continue
                    if str((srow or {}).get("ml_kind", "") or "").strip().lower() != "multiline_v2_label":
                        continue
                    if str((srow or {}).get("ml_label_for_uid", "") or "").strip() != line_uid:
                        continue
                except Exception:
                    continue
                if bool(self._set_row_visible_override(srow, visible=bool(visible))):
                    changed += 1
                updated_label_idxs.append(int(idx))

        if not bool(update_ui):
            return int(changed)
        try:
            if int(line_idx) >= 0:
                self.h._update_shape_list_item(int(line_idx))
        except Exception:
            pass
        for idx in list(updated_label_idxs or []):
            try:
                self.h._update_shape_list_item(int(idx))
            except Exception:
                pass
        try:
            cur_fn = getattr(self.h, "_current_shape_index", None)
            cur_idx = int(cur_fn()) if callable(cur_fn) else -1
            if int(cur_idx) >= 0 and (int(cur_idx) == int(line_idx) or int(cur_idx) in set(updated_label_idxs)):
                upd_fn = getattr(self.h, "_update_shape_form_from_current", None)
                if callable(upd_fn):
                    upd_fn()
        except Exception:
            pass
        return int(changed)

    def normalize_docked_line_label_visibility(self) -> int:
        changed = 0
        for row in list(getattr(self.h, "_shapes", []) or []):
            try:
                if not bool(self._line_is_docked(row)):
                    continue
            except Exception:
                continue
            changed += int(self._set_docked_line_label_visibility(row, visible=False, update_ui=False))
        return int(changed)

    def apply_to_line_row(self, row: Dict, endpoint: Dict, at_start: bool = True) -> bool:
        if not isinstance(row, dict) or not isinstance(endpoint, dict):
            return False
        try:
            rx = self.h._to_rel_value(float(endpoint.get("x_rel", 0.0) or 0.0), 0.0)
            ry = self.h._to_rel_value(float(endpoint.get("y_rel", 0.0) or 0.0), 0.0)
            pin_shape_index = int(self._to_int_default(endpoint.get("shape_index", -1), -1))
            if bool(at_start):
                prev = dict((row or {}).get("pin_conn_start", {}) or {})
                row["x1_rel"] = float(rx)
                row["y1_rel"] = float(ry)
                row["pin_conn_start"] = {
                    "shape_index": int(pin_shape_index),
                    "pin_index": int(self._to_int_default(endpoint.get("pin_index", -1), -1)),
                }
                axis_lock = str(prev.get("axis_lock", "") or "").strip().lower()
                if axis_lock not in ("vertical", "horizontal"):
                    axis = self._line_axis_kind(row)
                    axis_lock = "vertical" if axis == "vertical" else "horizontal"
                row["pin_conn_start"]["axis_lock"] = str(axis_lock)
                row["pin_conn_start"]["axis_value"] = float(rx) if axis_lock == "vertical" else float(ry)
                axis_mode = str(prev.get("axis_mode", "follow") or "follow").strip().lower()
                if axis_mode not in ("follow", "fixed"):
                    axis_mode = "follow"
                row["pin_conn_start"]["axis_mode"] = str(axis_mode)
            else:
                prev = dict((row or {}).get("pin_conn_end", {}) or {})
                row["x2_rel"] = float(rx)
                row["y2_rel"] = float(ry)
                row["pin_conn_end"] = {
                    "shape_index": int(pin_shape_index),
                    "pin_index": int(self._to_int_default(endpoint.get("pin_index", -1), -1)),
                }
                axis_lock = str(prev.get("axis_lock", "") or "").strip().lower()
                if axis_lock not in ("vertical", "horizontal"):
                    axis = self._line_axis_kind(row)
                    axis_lock = "vertical" if axis == "vertical" else "horizontal"
                row["pin_conn_end"]["axis_lock"] = str(axis_lock)
                row["pin_conn_end"]["axis_value"] = float(rx) if axis_lock == "vertical" else float(ry)
                axis_mode = str(prev.get("axis_mode", "follow") or "follow").strip().lower()
                if axis_mode not in ("follow", "fixed"):
                    axis_mode = "follow"
                row["pin_conn_end"]["axis_mode"] = str(axis_mode)
            if int(pin_shape_index) >= 0:
                line_idx = int(self._shape_index_for_row(row))
                if int(line_idx) >= 0:
                    self._auto_group_shape_indexes([int(line_idx), int(pin_shape_index)])
                self._set_docked_line_label_visibility(row, visible=False)
            return True
        except Exception:
            return False

    def apply_to_multiline_rows(
        self,
        rows: Sequence[Dict],
        endpoints: Sequence[Optional[Dict]],
        at_start: bool = True,
    ) -> int:
        changed = 0
        for row, ep in zip(list(rows or []), list(endpoints or [])):
            if self.apply_to_line_row(row, ep, at_start=at_start):
                changed += 1
        self._emit("runtime.pin_connection.multiline.applied", int(changed))
        return int(changed)

    def lock_line_endpoints(self, row: Dict) -> int:
        try:
            if not isinstance(row, dict):
                return 0
            if str((row or {}).get("type", "") or "").strip().lower() != "line":
                return 0
        except Exception:
            return 0
        changed = 0
        for key, at_start in (("pin_conn_start", True), ("pin_conn_end", False)):
            x_key = "x1_rel" if bool(at_start) else "x2_rel"
            y_key = "y1_rel" if bool(at_start) else "y2_rel"
            anchor_lock_key = "ml_anchor_axis_lock_start" if bool(at_start) else "ml_anchor_axis_lock_end"
            anchor_value_key = "ml_anchor_axis_value_start" if bool(at_start) else "ml_anchor_axis_value_end"
            try:
                rx = float((row or {}).get(x_key, 0.0) or 0.0)
                ry = float((row or {}).get(y_key, 0.0) or 0.0)
            except Exception:
                continue
            link = dict((row or {}).get(key, {}) or {})
            has_pin_target = False
            try:
                sidx = int(self._to_int_default(link.get("shape_index", -1), -1))
                pidx = int(self._to_int_default(link.get("pin_index", -1), -1))
            except Exception:
                try:
                    sidx = -1
                    pidx = -1
                except Exception:
                    pass
            if 0 <= int(sidx) < len(getattr(self.h, "_shapes", []) or []):
                try:
                    pins = list(self.h._symbol_shape_pin_scene_points(self.h._shapes[int(sidx)]) or [])
                except Exception:
                    pins = []
                tgt_pt = None
                for ppidx, pt, _pin in pins:
                    if int(ppidx) == int(pidx):
                        tgt_pt = QtCore.QPointF(pt)
                        break
                if tgt_pt is not None:
                    try:
                        rx, ry = self.h._shape_rel_from_scene(tgt_pt, snap=False)
                        has_pin_target = True
                    except Exception:
                        has_pin_target = False

            if bool(has_pin_target):
                axis_lock = str(link.get("axis_lock", "") or "").strip().lower()
                axis_mode = str(link.get("axis_mode", "follow") or "follow").strip().lower()
                if axis_mode not in ("follow", "fixed"):
                    axis_mode = "follow"
                if axis_lock == "vertical":
                    try:
                        if axis_mode != "fixed":
                            link["axis_value"] = float(rx)
                        if "axis_value" not in link:
                            link["axis_value"] = float(rx)
                        rx = float(link.get("axis_value", rx) or rx)
                    except Exception:
                        pass
                elif axis_lock == "horizontal":
                    try:
                        if axis_mode != "fixed":
                            link["axis_value"] = float(ry)
                        if "axis_value" not in link:
                            link["axis_value"] = float(ry)
                        ry = float(link.get("axis_value", ry) or ry)
                    except Exception:
                        pass
                row[key] = dict(link)
            else:
                axis_lock = str((row or {}).get(anchor_lock_key, "") or "").strip().lower()
                if axis_lock not in ("vertical", "horizontal"):
                    continue
                try:
                    axis_value = float((row or {}).get(anchor_value_key, rx if axis_lock == "vertical" else ry) or 0.0)
                except Exception:
                    axis_value = float(rx) if axis_lock == "vertical" else float(ry)
                if axis_lock == "vertical":
                    rx = float(axis_value)
                else:
                    ry = float(axis_value)
                row[anchor_lock_key] = str(axis_lock)
                row[anchor_value_key] = float(axis_value)

            row[x_key] = self.h._to_rel_value(float(rx), 0.0)
            row[y_key] = self.h._to_rel_value(float(ry), 0.0)
            changed += 1
        return int(changed)

    def set_multiline_anchor_axis_lock(self, idxs: Sequence[int], at_start: bool, target_orientation: str) -> int:
        orient = str(target_orientation or "").strip().lower()
        has_axis_orient = bool(orient in ("horizontal", "vertical"))
        changed = 0
        shapes = list(getattr(self.h, "_shapes", []) or [])
        if bool(has_axis_orient):
            for idx in [int(i) for i in list(idxs or []) if 0 <= int(i) < len(shapes)]:
                row = shapes[int(idx)]
                try:
                    if str((row or {}).get("type", "") or "").strip().lower() != "line":
                        continue
                except Exception:
                    continue
                key = "pin_conn_start" if bool(at_start) else "pin_conn_end"
                link = dict((row or {}).get(key, {}) or {})
                if orient == "vertical":
                    axis_lock = "vertical"
                    axis_value = float((row or {}).get("x1_rel", 0.0) or 0.0) if bool(at_start) else float((row or {}).get("x2_rel", 0.0) or 0.0)
                else:
                    axis_lock = "horizontal"
                    axis_value = float((row or {}).get("y1_rel", 0.0) or 0.0) if bool(at_start) else float((row or {}).get("y2_rel", 0.0) or 0.0)
                anchor_lock_key = "ml_anchor_axis_lock_start" if bool(at_start) else "ml_anchor_axis_lock_end"
                anchor_value_key = "ml_anchor_axis_value_start" if bool(at_start) else "ml_anchor_axis_value_end"
                row[anchor_lock_key] = str(axis_lock)
                row[anchor_value_key] = float(axis_value)
                if bool(link):
                    link["axis_lock"] = str(axis_lock)
                    link["axis_value"] = float(axis_value)
                    link["axis_mode"] = "fixed"
                    row[key] = dict(link)
                self._set_docked_line_label_visibility(row, visible=False)
                changed += 1
        self._emit(
            "runtime.pin_connection.axis_lock.set",
            {
                "count": int(changed),
                "orientation": str(orient),
                "at_start": bool(at_start),
                "axis_lock_enabled": bool(has_axis_orient),
            },
        )
        # V2 anchored flow fix:
        # If start anchor lock is set after a real segment exists, bind pins on end nodes.
        # This prevents start-side-only binding when drawing toward symbols.
        if bool(at_start):
            try:
                drawn = self._drawn_line_indices(idxs, min_len_sq=1e-10)
                end_bound = int(self.bind_multiline_indices(drawn, at_start=False)) if drawn else 0
                moved_symbols = 0
                if int(end_bound) > 0:
                    # After end-node bind, enforce orthogonal relation for fully bound
                    # multiline groups. This also moves target symbols accordingly.
                    moved_symbols = int(self.enforce_orthogonal_fully_bound_multiline())
                self._emit(
                    "runtime.pin_connection.multiline.end_autobind",
                    {
                        "drawn_count": int(len(drawn)),
                        "end_bound": int(end_bound),
                        "moved_symbols": int(moved_symbols),
                        "orientation": str(orient),
                    },
                )
            except Exception:
                pass
        return int(changed)

    def reapply_for_moved_symbols(self, moved_symbol_idxs: Sequence[int]) -> int:
        moved = set([int(i) for i in list(moved_symbol_idxs or []) if 0 <= int(i) < len(getattr(self.h, "_shapes", []) or [])])
        if not moved:
            return 0
        changed = 0
        for row in list(getattr(self.h, "_shapes", []) or []):
            try:
                if str((row or {}).get("type", "") or "").strip().lower() != "line":
                    continue
            except Exception:
                continue
            has_moved_link = False
            for key, at_start in (("pin_conn_start", True), ("pin_conn_end", False)):
                link = dict((row or {}).get(key, {}) or {})
                try:
                    sidx = int(self._to_int_default(link.get("shape_index", -1), -1))
                except Exception:
                    continue
                if sidx not in moved:
                    continue
                has_moved_link = True
                break
            if bool(has_moved_link):
                changed += int(self.lock_line_endpoints(row))
        return int(changed)

    def bind_multiline_indices(self, idxs: Sequence[int], at_start: bool) -> int:
        changed = 0
        line_rows = []
        shapes = list(getattr(self.h, "_shapes", []) or [])
        for idx in [int(i) for i in list(idxs or []) if 0 <= int(i) < len(shapes)]:
            row = shapes[int(idx)]
            try:
                if str((row or {}).get("type", "") or "").strip().lower() != "line":
                    continue
            except Exception:
                continue
            try:
                rx = float((row or {}).get("x1_rel", 0.0) or 0.0) if bool(at_start) else float((row or {}).get("x2_rel", 0.0) or 0.0)
                ry = float((row or {}).get("y1_rel", 0.0) or 0.0) if bool(at_start) else float((row or {}).get("y2_rel", 0.0) or 0.0)
                spt = self.h._rel_to_scene_point(float(rx), float(ry))
            except Exception:
                continue
            line_rows.append((int(idx), row, QtCore.QPointF(spt)))
        if not line_rows:
            return 0
        target_sid = None
        sid_count = {}
        thr = float(max(6.0, float(getattr(self.h, "_shape_snap_px_threshold", 5.0) or 5.0) * 3.0))
        for _idx, _row, spt in line_rows:
            ep = self.resolve_endpoint(spt, threshold_px=thr)
            if not isinstance(ep, dict):
                continue
            try:
                sid = int(self._to_int_default(ep.get("shape_index", -1), -1))
            except Exception:
                sid = -1
            if sid >= 0:
                sid_count[sid] = int(sid_count.get(sid, 0) or 0) + 1
        if sid_count:
            target_sid = int(sorted(sid_count.items(), key=lambda kv: (-int(kv[1]), int(kv[0])))[0][0])
        if target_sid is None or target_sid < 0 or target_sid >= len(shapes):
            for idx, row, spt in line_rows:
                ep = self.resolve_endpoint(spt)
                if not isinstance(ep, dict):
                    continue
                if self.apply_to_line_row(row, ep, at_start=bool(at_start)):
                    try:
                        self.h._update_shape_list_item(int(idx))
                    except Exception:
                        pass
                    changed += 1
            return int(changed)
        try:
            pins = list(self.h._symbol_shape_pin_scene_points(shapes[int(target_sid)]) or [])
        except Exception:
            pins = []
        if not pins:
            return 0
        axis_votes_h = 0
        axis_votes_v = 0
        for _idx, row, _spt in line_rows:
            if self._line_axis_kind(row) == "horizontal":
                axis_votes_h += 1
            else:
                axis_votes_v += 1
        axis_kind = "horizontal" if int(axis_votes_h) >= int(axis_votes_v) else "vertical"
        assignments = self._ordered_pin_matches(line_rows, pins, axis_kind)
        if assignments:
            assigned_line_idxs = []
            for idx, row, _spt, pidx, ppt, pin in assignments:
                try:
                    prx, pry = self.h._shape_rel_from_scene(QtCore.QPointF(ppt), snap=False)
                except Exception:
                    continue
                ep = {
                    "shape_index": int(target_sid),
                    "pin_index": int(pidx),
                    "pin": dict(pin or {}),
                    "scene_point": QtCore.QPointF(ppt),
                    "x_rel": float(prx),
                    "y_rel": float(pry),
                }
                if self.apply_to_line_row(row, ep, at_start=bool(at_start)):
                    try:
                        self.h._update_shape_list_item(int(idx))
                    except Exception:
                        pass
                    assigned_line_idxs.append(int(idx))
                    changed += 1
            if assigned_line_idxs and int(target_sid) >= 0:
                self._auto_group_shape_indexes(list(assigned_line_idxs) + [int(target_sid)])
            try:
                self._emit(
                    "runtime.pin_connection.multiline.assign",
                    {
                        "axis": str(axis_kind),
                        "lines": int(len(line_rows)),
                        "pins": int(len(pins)),
                        "assigned": int(changed),
                        "target_sid": int(target_sid),
                    },
                )
            except Exception:
                pass
            self._emit("runtime.pin_connection.multiline.bind_applied", int(changed))
            return int(changed)

        # Fallback to nearest behavior if ordered assignment fails.
        assigned_line_idxs = []
        for idx, row, spt in line_rows:
            best = None
            best_d2 = None
            for pidx, ppt, pin in pins:
                try:
                    dx = float(spt.x()) - float(ppt.x())
                    dy = float(spt.y()) - float(ppt.y())
                    d2 = float(dx * dx + dy * dy)
                except Exception:
                    continue
                if best_d2 is None or d2 < best_d2:
                    best_d2 = d2
                    best = (int(pidx), QtCore.QPointF(ppt), dict(pin or {}))
            if best is None:
                continue
            try:
                prx, pry = self.h._shape_rel_from_scene(best[1], snap=False)
            except Exception:
                continue
            ep = {
                "shape_index": int(target_sid),
                "pin_index": int(best[0]),
                "pin": dict(best[2] or {}),
                "scene_point": QtCore.QPointF(best[1]),
                "x_rel": float(prx),
                "y_rel": float(pry),
            }
            if self.apply_to_line_row(row, ep, at_start=bool(at_start)):
                try:
                    self.h._update_shape_list_item(int(idx))
                except Exception:
                    pass
                assigned_line_idxs.append(int(idx))
                changed += 1
        if assigned_line_idxs and int(target_sid) >= 0:
            self._auto_group_shape_indexes(list(assigned_line_idxs) + [int(target_sid)])
        self._emit("runtime.pin_connection.multiline.bind_applied", int(changed))
        return int(changed)

    def _pin_rel_for_link(self, link: Dict):
        try:
            sidx = int(self._to_int_default(link.get("shape_index", -1), -1))
            pidx = int(self._to_int_default(link.get("pin_index", -1), -1))
        except Exception:
            return None
        shapes = list(getattr(self.h, "_shapes", []) or [])
        if sidx < 0 or sidx >= len(shapes):
            return None
        try:
            pins = list(self.h._symbol_shape_pin_scene_points(shapes[int(sidx)]) or [])
        except Exception:
            pins = []
        for ppidx, pt, _pin in pins:
            if int(ppidx) == int(pidx):
                try:
                    rx, ry = self.h._shape_rel_from_scene(QtCore.QPointF(pt), snap=False)
                    return (int(sidx), float(rx), float(ry))
                except Exception:
                    return None
        return None

    def enforce_orthogonal_fully_bound_multiline(self) -> int:
        shapes = list(getattr(self.h, "_shapes", []) or [])
        groups = {}
        for idx, row in enumerate(shapes):
            try:
                if str((row or {}).get("type", "") or "").strip().lower() != "line":
                    continue
            except Exception:
                continue
            gid = str((row or {}).get("ml_group_id", "") or "").strip()
            if not gid:
                continue
            groups.setdefault(gid, []).append(int(idx))
        moved_symbols = {}
        affected_groups = 0
        for _gid, gidxs in groups.items():
            rows = [shapes[i] for i in gidxs if 0 <= int(i) < len(shapes)]
            if not rows:
                continue
            # For v2 symbol docking, require end binding. Start binding may be absent
            # because start side can be a line/dock target instead of a symbol pin.
            end_bound_rows = []
            for r in rows:
                if dict((r or {}).get("pin_conn_end", {}) or {}):
                    end_bound_rows.append(r)
            if not end_bound_rows:
                continue
            axis = None
            try:
                r0 = end_bound_rows[0]
                dx = abs(float((r0 or {}).get("x2_rel", 0.0) or 0.0) - float((r0 or {}).get("x1_rel", 0.0) or 0.0))
                dy = abs(float((r0 or {}).get("y2_rel", 0.0) or 0.0) - float((r0 or {}).get("y1_rel", 0.0) or 0.0))
                axis = "horizontal" if dx >= dy else "vertical"
            except Exception:
                axis = "horizontal"
            for r in end_bound_rows:
                s_link = dict((r or {}).get("pin_conn_start", {}) or {})
                e_link = dict((r or {}).get("pin_conn_end", {}) or {})
                sp = self._pin_rel_for_link(s_link)
                ep = self._pin_rel_for_link(e_link)
                if sp is None or ep is None:
                    if ep is None:
                        continue
                end_sid, _ex, _ey = ep
                if axis == "horizontal":
                    # Preferred reference: start pin y. Fallback: current line start y.
                    if sp is not None:
                        ref_y = float(sp[2])
                    else:
                        ref_y = float((r or {}).get("y1_rel", (r or {}).get("y2_rel", 0.0)) or 0.0)
                    dy = float(ref_y) - float(ep[2])
                    moved_symbols.setdefault(int(end_sid), [0.0, []])[1].append(float(dy))
                else:
                    # Preferred reference: start pin x. Fallback: current line start x.
                    if sp is not None:
                        ref_x = float(sp[1])
                    else:
                        ref_x = float((r or {}).get("x1_rel", (r or {}).get("x2_rel", 0.0)) or 0.0)
                    dx = float(ref_x) - float(ep[1])
                    moved_symbols.setdefault(int(end_sid), [[], 0.0])[0].append(float(dx))
            affected_groups += 1
        moved_ids = []
        for sid, data in moved_symbols.items():
            if sid < 0 or sid >= len(shapes):
                continue
            row = shapes[int(sid)]
            try:
                if str((row or {}).get("type", "") or "").strip().lower() != "symbol":
                    continue
            except Exception:
                continue
            dx_vals = data[0] if isinstance(data[0], list) else []
            dy_vals = data[1] if isinstance(data[1], list) else []
            dx = (sum(dx_vals) / float(len(dx_vals))) if dx_vals else 0.0
            dy = (sum(dy_vals) / float(len(dy_vals))) if dy_vals else 0.0
            if abs(dx) <= 1e-9 and abs(dy) <= 1e-9:
                continue
            try:
                self.h._move_shape_rel(row, float(dx), float(dy))
                moved_ids.append(int(sid))
            except Exception:
                continue
        if moved_ids:
            self.reapply_for_moved_symbols(moved_ids)
        self._emit(
            "runtime.pin_connection.multiline.orthogonal",
            {"groups": int(affected_groups), "moved_symbols": int(len(moved_ids))},
        )
        return int(len(moved_ids))
