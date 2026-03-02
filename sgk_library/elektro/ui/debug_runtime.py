# -*- coding: utf-8 -*-
from __future__ import annotations

import inspect
import os
import re
import sys
import threading
import time
from functools import wraps

try:
    from PySide2 import QtCore, QtGui, QtWidgets
except Exception:
    from PySide6 import QtCore, QtGui, QtWidgets  # type: ignore


class RuntimeDebugConsole(object):
    def __init__(self, parent=None):
        self._parent = parent
        self._enabled = False
        self._dialog = None
        self._tree = None
        self._log = None
        self._settings_dialog = None
        self._settings_tree = None
        self._settings_search = None
        self._settings_status_enabled = False
        self._state_prev = {}
        self._log_lines = []
        self._selected_prefixes = set()
        self._selection_mode = "all"  # all | none | custom
        self._discovered = set()
        self._discovered_meta = {}
        self._console_enable_chk = None
        self._console_settings_tree = None
        self._console_settings_search = None
        self._console_log_filter = None
        self._console_log_filter_text = ""
        self._console_watch_best = None
        self._console_watch_den = None
        self._console_watch_gdir = None
        self._console_watch_branch = None
        self._console_watch_render_gdir = None
        self._console_watch_corner = None
        self._profile_enabled = False
        self._watch_file = ""
        self._watch_module = ""
        self._watch_module_root = ""
        self._watch_root_dir = ""
        self._call_stack = {}
        self._in_profile_emit = False
        self._owner = None
        self._wrapped_methods = {}
        self._qt_tap = None
        self._qt_tap_installed = False
        self._event_seq = 0
        self._always_log_prefixes = ("runtime.multiline.ghost.", "runtime.multiline_v2.")
        self._last_settings_rebuild_ts = 0.0
        self._render_timer = None
        self._tree_dirty = False
        self._rebuilding_settings = False
        self._log_root_dir = ""
        self._log_dir = ""
        self._log_file = ""
        self._eval_file = ""
        self._file_log_ready = False
        self._file_event_count = 0
        self._analysis_dirty = False
        self._analysis = {
            "events_total": 0,
            "vertical_count": 0,
            "branch_anchor_true": 0,
            "anchor_line_index_nonneg": 0,
            "order_vector_nondefault": 0,
            "commit_count": 0,
            "last_event": "",
            "last_ts": "",
            "interesting_tail": [],
        }

    def set_enabled(self, enabled):
        enabled = bool(enabled)
        self._enabled = enabled
        if enabled:
            self._ensure_file_targets()
            self._write_analysis_file(force=True)
            if self._trace_requested():
                self._start_profiler()
            else:
                self._stop_profiler()
        else:
            self._stop_profiler()

    def is_enabled(self):
        return bool(self._enabled)

    def open_console(self):
        if self._dialog is None:
            dlg = QtWidgets.QDialog(self._parent)
            dlg.setWindowTitle("Runtime Debug")
            dlg.resize(1420, 780)
            split = QtWidgets.QSplitter(QtCore.Qt.Horizontal, dlg)
            settings_panel = QtWidgets.QWidget(split)
            settings_root = QtWidgets.QVBoxLayout(settings_panel)
            settings_search_row = QtWidgets.QHBoxLayout()
            settings_lb = QtWidgets.QLabel("Like:", settings_panel)
            settings_ed = QtWidgets.QLineEdit(settings_panel)
            settings_ed.setPlaceholderText("mouse, db, multiline ...")
            settings_search_row.addWidget(settings_lb, 0)
            settings_search_row.addWidget(settings_ed, 1)
            settings_root.addLayout(settings_search_row)
            settings_tree = QtWidgets.QTreeWidget(settings_panel)
            settings_tree.setHeaderLabels(["Path", "Prefix", "Status"])
            settings_tree.setColumnWidth(0, 220)
            settings_tree.setColumnWidth(1, 260)
            settings_tree.setColumnWidth(2, 120)
            settings_root.addWidget(settings_tree, 1)
            settings_btn_row = QtWidgets.QHBoxLayout()
            settings_btn_refresh = QtWidgets.QPushButton("Refresh", settings_panel)
            settings_btn_all = QtWidgets.QPushButton("All", settings_panel)
            settings_btn_none = QtWidgets.QPushButton("None", settings_panel)
            settings_btn_custom = QtWidgets.QPushButton("Custom", settings_panel)
            settings_btn_apply = QtWidgets.QPushButton("Apply", settings_panel)
            settings_btn_row.addWidget(settings_btn_refresh)
            settings_btn_row.addWidget(settings_btn_all)
            settings_btn_row.addWidget(settings_btn_none)
            settings_btn_row.addWidget(settings_btn_custom)
            settings_btn_row.addWidget(settings_btn_apply)
            settings_root.addLayout(settings_btn_row)
            tree = QtWidgets.QTreeWidget(split)
            tree.setHeaderLabels(["Path", "Value", "Changed"])
            tree.setColumnWidth(0, 420)
            tree.setColumnWidth(1, 320)
            log = QtWidgets.QPlainTextEdit(split)
            log.setReadOnly(True)
            log.setLineWrapMode(QtWidgets.QPlainTextEdit.NoWrap)
            try:
                log.setFont(QtGui.QFont("Consolas", 9))
            except Exception:
                pass
            split.addWidget(settings_panel)
            split.addWidget(tree)
            split.addWidget(log)
            split.setStretchFactor(0, 2)
            split.setStretchFactor(1, 2)
            split.setStretchFactor(2, 3)
            root = QtWidgets.QVBoxLayout(dlg)
            filter_row = QtWidgets.QHBoxLayout()
            lb_filter = QtWidgets.QLabel("Live Filter:", dlg)
            ed_filter = QtWidgets.QLineEdit(dlg)
            ed_filter.setPlaceholderText("trigger, reverse, click, runtime.mouse.press ...")
            filter_row.addWidget(lb_filter, 0)
            filter_row.addWidget(ed_filter, 1)
            btn_focus = QtWidgets.QPushButton("Ghost Jump Focus", dlg)
            filter_row.addWidget(btn_focus, 0)
            root.addLayout(filter_row)
            watch_row = QtWidgets.QHBoxLayout()
            w_best = QtWidgets.QLabel("best_found=-", dlg)
            w_den = QtWidgets.QLabel("den=-", dlg)
            w_gdir = QtWidgets.QLabel("ghost_dir=-", dlg)
            w_branch = QtWidgets.QLabel("branch_anchor=-", dlg)
            w_rgdir = QtWidgets.QLabel("render_gdir=-", dlg)
            w_corner = QtWidgets.QLabel("corner_lock=-", dlg)
            watch_row.addWidget(w_best, 1)
            watch_row.addWidget(w_den, 1)
            watch_row.addWidget(w_gdir, 2)
            watch_row.addWidget(w_branch, 1)
            watch_row.addWidget(w_rgdir, 2)
            watch_row.addWidget(w_corner, 2)
            root.addLayout(watch_row)
            root.addWidget(split, 1)
            row = QtWidgets.QHBoxLayout()
            chk_enabled = QtWidgets.QCheckBox("Enabled", dlg)
            chk_enabled.setChecked(bool(self._enabled))
            btn_copy = QtWidgets.QPushButton("Copy All", dlg)
            btn_clear = QtWidgets.QPushButton("Clear", dlg)
            btn_settings = QtWidgets.QPushButton("Settings...", dlg)
            btn_close = QtWidgets.QPushButton("Close", dlg)
            row.addWidget(chk_enabled)
            row.addWidget(btn_copy)
            row.addWidget(btn_clear)
            row.addWidget(btn_settings)
            row.addStretch(1)
            row.addWidget(btn_close)
            root.addLayout(row)
            btn_copy.clicked.connect(lambda: QtWidgets.QApplication.clipboard().setText(log.toPlainText() or ""))
            btn_clear.clicked.connect(self.clear)
            btn_settings.clicked.connect(self.open_settings)
            btn_close.clicked.connect(dlg.close)
            chk_enabled.toggled.connect(self.set_enabled)
            ed_filter.textChanged.connect(lambda _t: self._set_console_log_filter(ed_filter.text()))
            btn_focus.clicked.connect(self._activate_ghost_jump_focus)

            def _walk_settings_items():
                stack = [settings_tree.topLevelItem(i) for i in range(settings_tree.topLevelItemCount())]
                while stack:
                    it = stack.pop(0)
                    yield it
                    for ci in range(it.childCount()):
                        stack.append(it.child(ci))

            def _set_all(chk):
                state = QtCore.Qt.Checked if chk else QtCore.Qt.Unchecked
                for it in _walk_settings_items():
                    it.setCheckState(0, state)
                if chk:
                    self._selection_mode = "all"
                    self._selected_prefixes = set()
                else:
                    self._selection_mode = "none"
                    self._selected_prefixes = set()
                if self._enabled:
                    if self._trace_requested():
                        self._start_profiler()
                    else:
                        self._stop_profiler()

            def _apply():
                sel = set()
                for it in _walk_settings_items():
                    prefix = str(it.data(0, QtCore.Qt.UserRole) or "").strip()
                    if prefix and it.checkState(0) == QtCore.Qt.Checked:
                        sel.add(prefix)
                self._selected_prefixes = sel
                self._selection_mode = "none" if len(sel) == 0 else "custom"
                if self._enabled:
                    if self._trace_requested():
                        self._start_profiler()
                    else:
                        self._stop_profiler()

            settings_btn_refresh.clicked.connect(self.refresh_discovery)
            settings_btn_all.clicked.connect(lambda: _set_all(True))
            settings_btn_none.clicked.connect(lambda: _set_all(False))
            settings_btn_custom.clicked.connect(lambda: setattr(self, "_selection_mode", "custom"))
            settings_btn_apply.clicked.connect(_apply)
            settings_ed.textChanged.connect(lambda _t: self._filter_settings_tree())
            settings_tree.itemChanged.connect(lambda _it, _col: (None if self._rebuilding_settings else _apply()))
            self._dialog = dlg
            self._tree = tree
            self._log = log
            self._console_enable_chk = chk_enabled
            self._console_log_filter = ed_filter
            self._console_settings_tree = settings_tree
            self._console_settings_search = settings_ed
            self._settings_tree = settings_tree
            self._settings_search = settings_ed
            self._settings_status_enabled = True
            self._console_watch_best = w_best
            self._console_watch_den = w_den
            self._console_watch_gdir = w_gdir
            self._console_watch_branch = w_branch
            self._console_watch_render_gdir = w_rgdir
            self._console_watch_corner = w_corner
            try:
                self._render_timer = QtCore.QTimer(dlg)
                self._render_timer.setSingleShot(True)
                self._render_timer.setInterval(80)
                self._render_timer.timeout.connect(self._render)
            except Exception:
                self._render_timer = None
        try:
            if self._console_enable_chk is not None:
                self._console_enable_chk.setChecked(bool(self._enabled))
            if self._console_log_filter is not None:
                self._console_log_filter.setText(str(self._console_log_filter_text or ""))
        except Exception:
            pass
        self._rebuild_settings_tree()
        self._filter_settings_tree()
        self._dialog.show()
        self._dialog.raise_()
        self._dialog.activateWindow()
        self._render()

    def open_settings(self):
        if self._settings_dialog is None:
            dlg = QtWidgets.QDialog(self._parent)
            dlg.setWindowTitle("Runtime Debug Settings")
            dlg.resize(640, 760)
            root = QtWidgets.QVBoxLayout(dlg)
            search_row = QtWidgets.QHBoxLayout()
            lb = QtWidgets.QLabel("Like:", dlg)
            ed = QtWidgets.QLineEdit(dlg)
            ed.setPlaceholderText("mouse, db, multiline ...")
            search_row.addWidget(lb, 0)
            search_row.addWidget(ed, 1)
            root.addLayout(search_row)
            tree = QtWidgets.QTreeWidget(dlg)
            tree.setHeaderLabels(["Path", "Prefix", "Status"])
            tree.setColumnWidth(0, 300)
            tree.setColumnWidth(1, 320)
            tree.setColumnWidth(2, 180)
            root.addWidget(tree, 1)
            row = QtWidgets.QHBoxLayout()
            btn_refresh = QtWidgets.QPushButton("Refresh", dlg)
            btn_all = QtWidgets.QPushButton("All", dlg)
            btn_none = QtWidgets.QPushButton("None", dlg)
            btn_custom = QtWidgets.QPushButton("Custom", dlg)
            btn_apply = QtWidgets.QPushButton("Apply", dlg)
            btn_close = QtWidgets.QPushButton("Close", dlg)
            row.addWidget(btn_refresh)
            row.addWidget(btn_all)
            row.addWidget(btn_none)
            row.addWidget(btn_custom)
            row.addStretch(1)
            row.addWidget(btn_apply)
            row.addWidget(btn_close)
            root.addLayout(row)
            self._settings_dialog = dlg
            self._settings_tree = tree
            self._settings_search = ed
            self._settings_status_enabled = True

            def _walk():
                stack = [tree.topLevelItem(i) for i in range(tree.topLevelItemCount())]
                while stack:
                    it = stack.pop(0)
                    yield it
                    for ci in range(it.childCount()):
                        stack.append(it.child(ci))

            def _set_all(chk):
                state = QtCore.Qt.Checked if chk else QtCore.Qt.Unchecked
                for it in _walk():
                    it.setCheckState(0, state)
                if chk:
                    self._selection_mode = "all"
                    self._selected_prefixes = set()
                else:
                    self._selection_mode = "none"
                    self._selected_prefixes = set()
                if self._enabled:
                    if self._trace_requested():
                        self._start_profiler()
                    else:
                        self._stop_profiler()

            def _apply():
                sel = set()
                for it in _walk():
                    prefix = str(it.data(0, QtCore.Qt.UserRole) or "").strip()
                    if prefix and it.checkState(0) == QtCore.Qt.Checked:
                        sel.add(prefix)
                self._selected_prefixes = sel
                if len(sel) == 0:
                    self._selection_mode = "none"
                else:
                    self._selection_mode = "custom"
                if self._enabled:
                    if self._trace_requested():
                        self._start_profiler()
                    else:
                        self._stop_profiler()

            btn_refresh.clicked.connect(self.refresh_discovery)
            btn_all.clicked.connect(lambda: _set_all(True))
            btn_none.clicked.connect(lambda: _set_all(False))
            btn_custom.clicked.connect(lambda: setattr(self, "_selection_mode", "custom"))
            btn_apply.clicked.connect(_apply)
            btn_close.clicked.connect(dlg.close)
            ed.textChanged.connect(lambda _t: self._filter_settings_tree())
            tree.itemChanged.connect(lambda _it, _col: (None if self._rebuilding_settings else _apply()))
        self._rebuild_settings_tree()
        self._filter_settings_tree()
        self._settings_dialog.show()
        self._settings_dialog.raise_()
        self._settings_dialog.activateWindow()

    def clear(self):
        self._state_prev = {}
        self._log_lines = []
        self._analysis = {
            "events_total": 0,
            "vertical_count": 0,
            "branch_anchor_true": 0,
            "anchor_line_index_nonneg": 0,
            "order_vector_nondefault": 0,
            "commit_count": 0,
            "last_event": "cleared",
            "last_ts": QtCore.QDateTime.currentDateTime().toString("HH:mm:ss.zzz"),
            "interesting_tail": [],
        }
        self._analysis_dirty = True
        self._write_analysis_file(force=True)
        if self._log is not None:
            self._log.setPlainText("")

    def discover_owner(self, owner):
        try:
            self._owner = owner
            self._watch_module = str(getattr(owner.__class__, "__module__", "") or "")
            try:
                parts = [p for p in self._watch_module.split(".") if p]
                self._watch_module_root = ".".join(parts[:2]) if len(parts) >= 2 else self._watch_module
            except Exception:
                self._watch_module_root = self._watch_module
            try:
                self._watch_file = os.path.normcase(os.path.abspath(inspect.getsourcefile(owner.__class__) or ""))
            except Exception:
                self._watch_file = ""
            try:
                self._watch_root_dir = os.path.dirname(self._watch_file) if self._watch_file else ""
                self._watch_root_dir = os.path.normcase(os.path.abspath(self._watch_root_dir or ""))
            except Exception:
                self._watch_root_dir = ""
            for name, fn in inspect.getmembers(owner, predicate=callable):
                if str(name).startswith("_"):
                    self._mark_discovered("runtime.functions." + str(name), "function")
            self._refresh_discovery()
            self._install_method_probes(owner)
            self._install_qt_event_tap(owner)
        except Exception:
            pass

    def _mark_discovered(self, path, source=None):
        key = str(path or "").strip()
        if not key:
            return
        self._discovered.add(key)
        if source:
            cur = set(self._discovered_meta.get(key, set()) or set())
            cur.add(str(source))
            self._discovered_meta[key] = cur

    def _discover_runtime_paths_from_source(self, file_path):
        out = set()
        try:
            fp = str(file_path or "").strip()
            if not fp or (not os.path.isfile(fp)):
                return out
            with open(fp, "r", encoding="utf-8", errors="replace") as f:
                txt = f.read()
            for m in re.finditer(r'["\'](runtime\.[A-Za-z0-9_.]+)["\']', txt):
                p = str(m.group(1) or "").strip()
                if p:
                    out.add(p)
        except Exception:
            return out
        return out

    def _refresh_discovery(self):
        try:
            roots = []
            if self._watch_root_dir:
                roots.append(str(self._watch_root_dir))
            if self._watch_file:
                roots.append(str(self._watch_file))
            for r in roots:
                if os.path.isdir(r):
                    for base, _dirs, files in os.walk(r):
                        for fn in files:
                            if not str(fn).lower().endswith(".py"):
                                continue
                            fp = os.path.join(base, fn)
                            for p in self._discover_runtime_paths_from_source(fp):
                                self._mark_discovered(p, "source")
                elif os.path.isfile(r):
                    for p in self._discover_runtime_paths_from_source(r):
                        self._mark_discovered(p, "source")
            for p in (
                "runtime.mouse",
                "runtime.mouse.press",
                "runtime.mouse.release",
                "runtime.mouse.move",
                "runtime.mouse.double_click",
                "runtime.mouse.wheel",
                "runtime.context",
                "runtime.context.open",
                "runtime.context.action",
                "runtime.context.action.selected",
                "runtime.key",
                "runtime.key.press",
                "runtime.key.release",
                "runtime.focus",
                "runtime.focus.in",
                "runtime.focus.out",
                "runtime.qt",
                "runtime.qt.last_target",
                "runtime.qt.last_type",
                "runtime.trace",
                "runtime.db",
                "runtime.db.last",
                "runtime.handler",
                "runtime.handler.last",
                "runtime.functions",
                "runtime.multiline",
                "runtime.multiline.tool_state",
                "runtime.multiline.hover",
                "runtime.multiline.hover.branch_anchor",
                "runtime.multiline.hover.source_uid",
                "runtime.multiline.live_anchor",
                "runtime.multiline.live_anchor.active",
                "runtime.multiline.corner_lock",
                "runtime.multiline.ghost",
                "runtime.multiline.ghost.trigger",
                "runtime.multiline.ghost.calc",
                "runtime.multiline.ghost.live",
                "runtime.multiline.ghost.render",
                "runtime.multiline_v2",
            ):
                self._mark_discovered(p, "seed")
        except Exception:
            pass

    def refresh_discovery(self):
        self._refresh_discovery()
        self._rebuild_settings_tree()
        self._filter_settings_tree()

    def _install_method_probes(self, owner):
        try:
            for name, fn in inspect.getmembers(owner, predicate=callable):
                sname = str(name or "")
                if not sname:
                    continue
                # Broad but scoped to UI handlers/actions.
                low = sname.lower()
                if not (
                    sname.startswith("_on_")
                    or sname.startswith("_show_")
                    or "mouse" in low
                    or "click" in low
                    or "context" in low
                    or "menu" in low
                    or "action" in low
                    or "trigger" in low
                ):
                    continue
                if sname in self._wrapped_methods:
                    continue
                try:
                    original = getattr(owner, sname)
                except Exception:
                    continue
                if not callable(original):
                    continue

                @wraps(original)
                def _wrapped(*args, __name=sname, __orig=original, **kwargs):
                    try:
                        self.emit("runtime.handler.{}.calls".format(__name), int(self._state_prev.get("runtime.handler.{}.calls".format(__name), 0) or 0) + 1)
                        self.emit("runtime.handler.{}.active".format(__name), True)
                        self.emit("runtime.handler.last", __name)
                    except Exception:
                        pass
                    try:
                        return __orig(*args, **kwargs)
                    finally:
                        try:
                            self.emit("runtime.handler.{}.active".format(__name), False)
                        except Exception:
                            pass

                try:
                    setattr(owner, sname, _wrapped)
                    self._wrapped_methods[sname] = original
                    self._discovered.add("runtime.handler.{}".format(sname))
                except Exception:
                    continue
        except Exception:
            pass

    def _install_qt_event_tap(self, owner):
        if self._qt_tap_installed:
            return
        try:
            self._qt_tap = _RuntimeQtEventTap(self)
            app = QtWidgets.QApplication.instance()
            if app is not None:
                app.installEventFilter(self._qt_tap)
            # Ensure owner/children are watched even if app-level filtering is constrained.
            try:
                owner.installEventFilter(self._qt_tap)
            except Exception:
                pass
            for w in list(owner.findChildren(QtCore.QObject)):
                try:
                    w.installEventFilter(self._qt_tap)
                except Exception:
                    pass
            self._qt_tap_installed = True
            self._mark_discovered("runtime.qt", "qt")
            self._mark_discovered("runtime.mouse", "qt")
            self._mark_discovered("runtime.context", "qt")
        except Exception:
            pass

    def _start_profiler(self):
        if self._profile_enabled:
            return
        self._profile_enabled = True
        try:
            sys.setprofile(self._profile_func)
            threading.setprofile(self._profile_func)
        except Exception:
            pass

    def _stop_profiler(self):
        if not self._profile_enabled:
            return
        self._profile_enabled = False
        try:
            sys.setprofile(None)
            threading.setprofile(None)
        except Exception:
            pass
        self._call_stack = {}

    def _profile_func(self, frame, event, arg):
        if (not self._enabled) or (not self._profile_enabled):
            return
        if self._in_profile_emit:
            return
        try:
            code = frame.f_code
            fn_file = os.path.normcase(os.path.abspath(str(code.co_filename or "")))
            frame_mod = str(frame.f_globals.get("__name__", "") or "")
            allowed = False
            if self._watch_root_dir and fn_file:
                try:
                    allowed = fn_file.startswith(self._watch_root_dir)
                except Exception:
                    allowed = False
            if (not allowed) and self._watch_module_root:
                try:
                    allowed = frame_mod.startswith(self._watch_module_root)
                except Exception:
                    allowed = False
            if (not allowed) and self._watch_module:
                try:
                    allowed = frame_mod.startswith(self._watch_module)
                except Exception:
                    allowed = False
            if not allowed:
                return
            if fn_file.endswith(os.path.normcase("debug_runtime.py")):
                return
            if event == "call":
                path = self._runtime_path_from_frame(frame)
                if not self._path_allowed(path):
                    return
                self._call_stack[id(frame)] = (time.perf_counter(), path)
                self._in_profile_emit = True
                try:
                    self.emit(path + ".calls", int(self._state_prev.get(path + ".calls", 0) or 0) + 1)
                finally:
                    self._in_profile_emit = False
                return
            if event == "return":
                rec = self._call_stack.pop(id(frame), None)
                if not rec:
                    return
                t0, path = rec
                dur = (time.perf_counter() - float(t0)) * 1000.0
                if dur < 0.02:
                    return
                self._in_profile_emit = True
                try:
                    self.emit(path + ".ms", round(float(dur), 3))
                finally:
                    self._in_profile_emit = False
        except Exception:
            pass

    def _runtime_path_from_frame(self, frame):
        try:
            mod = str(frame.f_globals.get("__name__", "") or "module")
            cname = ""
            try:
                self_obj = frame.f_locals.get("self", None)
                if self_obj is not None:
                    cname = str(self_obj.__class__.__name__ or "")
            except Exception:
                cname = ""
            fname = str(frame.f_code.co_name or "")
            if cname:
                return "runtime.trace.{}.{}.{}".format(mod, cname, fname)
            return "runtime.trace.{}.{}".format(mod, fname)
        except Exception:
            return "runtime.trace.unknown"

    def emit(self, path, value):
        if not self._enabled:
            return
        key = str(path or "").strip()
        if not key:
            return
        if isinstance(value, dict):
            for k, v in value.items():
                sk = str(k or "").strip()
                if not sk:
                    continue
                self._emit_single(key + "." + sk, v)
            self._emit_single(key, value)
            return
        self._emit_single(key, value)

    def _emit_single(self, key, value):
        self._mark_discovered(key, "runtime")
        sval = self._value_to_text(value)
        self._state_prev[key] = sval
        try:
            if str(key) == "runtime.multiline.ghost.trigger.best_found" and self._console_watch_best is not None:
                self._console_watch_best.setText("best_found={}".format(sval))
            elif str(key) == "runtime.multiline.ghost.calc.den" and self._console_watch_den is not None:
                self._console_watch_den.setText("den={}".format(sval))
            elif str(key) == "runtime.multiline.ghost.calc.ghost_dir" and self._console_watch_gdir is not None:
                self._console_watch_gdir.setText("ghost_dir={}".format(sval))
            elif str(key) == "runtime.multiline.ghost.render.branch_anchor" and self._console_watch_branch is not None:
                self._console_watch_branch.setText("branch_anchor={}".format(sval))
            elif str(key) in ("runtime.multiline.ghost.render.snapshot.ghost_dir_x", "runtime.multiline.ghost.render.snapshot.ghost_dir_y"):
                if self._console_watch_render_gdir is not None:
                    gx = str(self._state_prev.get("runtime.multiline.ghost.render.snapshot.ghost_dir_x", "-"))
                    gy = str(self._state_prev.get("runtime.multiline.ghost.render.snapshot.ghost_dir_y", "-"))
                    self._console_watch_render_gdir.setText("render_gdir={},{}".format(gx, gy))
            elif str(key) in ("runtime.multiline.corner_lock.axis_li", "runtime.multiline.corner_lock.master_edge", "runtime.multiline.corner_lock.master_fixed"):
                if self._console_watch_corner is not None:
                    cli = str(self._state_prev.get("runtime.multiline.corner_lock.axis_li", "-"))
                    med = str(self._state_prev.get("runtime.multiline.corner_lock.master_edge", "-"))
                    mfx = str(self._state_prev.get("runtime.multiline.corner_lock.master_fixed", "-"))
                    self._console_watch_corner.setText("corner_lock li={},edge={},fix={}".format(cli, med, mfx))
        except Exception:
            pass
        if not self._path_allowed(key):
            return
        ts = QtCore.QDateTime.currentDateTime().toString("HH:mm:ss.zzz")
        self._event_seq += 1
        line = "[{}] #{} {}={}".format(ts, int(self._event_seq), key, sval)
        self._log_lines.append(line)
        if len(self._log_lines) > 5000:
            self._log_lines = self._log_lines[-5000:]
        self._write_log_line(line)
        self._update_analysis(key, sval, line, ts)
        self._tree_dirty = True
        self._schedule_render()

    def _ensure_file_targets(self):
        if self._file_log_ready:
            return
        try:
            here = os.path.abspath(os.path.dirname(__file__))
            root = os.path.abspath(os.path.join(here, "..", "..", ".."))
            log_dir = os.path.join(root, "Log")
            os.makedirs(log_dir, exist_ok=True)
            self._log_root_dir = root
            self._log_dir = log_dir
            self._log_file = os.path.join(log_dir, "runtime_debug.log")
            self._eval_file = os.path.join(log_dir, "runtime_debug_eval.txt")
            stamp = time.strftime("%Y-%m-%d %H:%M:%S")
            with open(self._log_file, "a", encoding="utf-8") as fh:
                fh.write("\n=== Runtime Debug Session {} ===\n".format(stamp))
            self._file_log_ready = True
        except Exception:
            self._file_log_ready = False

    def _write_log_line(self, line):
        try:
            self._ensure_file_targets()
            if not self._file_log_ready:
                return
            with open(self._log_file, "a", encoding="utf-8") as fh:
                fh.write(str(line or "") + "\n")
            self._file_event_count += 1
        except Exception:
            pass

    def _update_analysis(self, key, sval, line, ts):
        try:
            a = self._analysis
            a["events_total"] = int(a.get("events_total", 0) or 0) + 1
            a["last_event"] = "{}={}".format(str(key or ""), str(sval or ""))
            a["last_ts"] = str(ts or "")
            if "orientation" in str(key or "") and str(sval or "").strip().lower() == "vertical":
                a["vertical_count"] = int(a.get("vertical_count", 0) or 0) + 1
            if str(key or "") == "runtime.multiline_v2.ghost.render.order_handshake.branch_anchor" and str(sval or "").strip() == "True":
                a["branch_anchor_true"] = int(a.get("branch_anchor_true", 0) or 0) + 1
            if str(key or "") == "runtime.multiline_v2.ghost.prestart.handshake.anchor_line_index":
                try:
                    if int(str(sval or "").strip()) >= 0:
                        a["anchor_line_index_nonneg"] = int(a.get("anchor_line_index_nonneg", 0) or 0) + 1
                except Exception:
                    pass
            if str(key or "").endswith(".order_vector"):
                txt = str(sval or "").strip().replace(" ", "")
                if txt and txt != "[0,1,2,3]":
                    a["order_vector_nondefault"] = int(a.get("order_vector_nondefault", 0) or 0) + 1
            if str(key or "").startswith("runtime.multiline_v2.commit"):
                a["commit_count"] = int(a.get("commit_count", 0) or 0) + 1
            if (
                "runtime.multiline_v2." in str(key or "")
                and (
                    "orientation" in str(key or "")
                    or "order_vector" in str(key or "")
                    or "anchor_line_index" in str(key or "")
                    or "targets_keys" in str(key or "")
                    or "base_targets_keys" in str(key or "")
                    or "branch_anchor" in str(key or "")
                    or str(key or "").startswith("runtime.multiline_v2.commit")
                )
            ):
                tail = list(a.get("interesting_tail", []) or [])
                tail.append(str(line or ""))
                if len(tail) > 120:
                    tail = tail[-120:]
                a["interesting_tail"] = tail
            self._analysis_dirty = True
            if self._file_event_count % 40 == 0:
                self._write_analysis_file(force=False)
        except Exception:
            pass

    def _write_analysis_file(self, force=False):
        try:
            self._ensure_file_targets()
            if not self._file_log_ready:
                return
            if not force and not self._analysis_dirty:
                return
            a = dict(self._analysis or {})
            lines = []
            lines.append("Runtime Debug Auswertung")
            lines.append("Projekt-Root: {}".format(str(self._log_root_dir or "")))
            lines.append("Update: {}".format(time.strftime("%Y-%m-%d %H:%M:%S")))
            lines.append("")
            lines.append("events_total={}".format(int(a.get("events_total", 0) or 0)))
            lines.append("vertical_count={}".format(int(a.get("vertical_count", 0) or 0)))
            lines.append("branch_anchor_true={}".format(int(a.get("branch_anchor_true", 0) or 0)))
            lines.append("anchor_line_index_nonneg={}".format(int(a.get("anchor_line_index_nonneg", 0) or 0)))
            lines.append("order_vector_nondefault={}".format(int(a.get("order_vector_nondefault", 0) or 0)))
            lines.append("commit_count={}".format(int(a.get("commit_count", 0) or 0)))
            lines.append("last_ts={}".format(str(a.get("last_ts", "") or "")))
            lines.append("last_event={}".format(str(a.get("last_event", "") or "")))
            lines.append("")
            lines.append("interesting_tail:")
            for ln in list(a.get("interesting_tail", []) or []):
                lines.append(str(ln))
            with open(self._eval_file, "w", encoding="utf-8") as fh:
                fh.write("\n".join(lines) + "\n")
            self._analysis_dirty = False
        except Exception:
            pass

    def _path_allowed(self, key):
        try:
            skey = str(key or "")
            for p in tuple(self._always_log_prefixes or ()):
                sp = str(p or "")
                if sp and skey.startswith(sp):
                    return True
            if self._selection_mode == "all":
                return True
            if self._selection_mode == "none":
                return False
            if not self._selected_prefixes:
                return True
            for p in self._selected_prefixes:
                sp = str(p or "")
                if not sp:
                    continue
                if skey.startswith(sp) or sp.startswith(skey):
                    return True
            return False
        except Exception:
            return True

    def _trace_requested(self):
        try:
            if self._selection_mode == "none":
                return False
            if self._selection_mode == "all":
                return True
            for p in self._selected_prefixes:
                sp = str(p or "")
                if sp.startswith("runtime.trace") or "runtime.trace" in sp:
                    return True
            return False
        except Exception:
            return True

    def _schedule_render(self):
        try:
            if self._render_timer is not None:
                if not self._render_timer.isActive():
                    self._render_timer.start()
                return
        except Exception:
            pass
        self._render()

    def emit_db(self, query, params=None, duration_ms=None, ok=True, rowcount=None, error_text=""):
        safe_params = self._mask_sensitive(params)
        safe_query = self._mask_sql_literals(query)
        data = {
            "query": str(safe_query or ""),
            "params": self._value_to_text(safe_params),
            "duration_ms": round(float(duration_ms or 0.0), 3),
            "ok": bool(ok),
            "rowcount": rowcount if rowcount is not None else "",
            "error": str(error_text or ""),
        }
        self.emit("runtime.db.last", data)

    def _mask_sql_literals(self, query):
        try:
            s = str(query or "")
            # Keep SQL shape readable, hide quoted literals.
            out = []
            in_quote = False
            for ch in s:
                if ch == "'":
                    in_quote = not in_quote
                    out.append(ch)
                elif in_quote:
                    out.append("*")
                else:
                    out.append(ch)
            return "".join(out)
        except Exception:
            return str(query or "")

    def _mask_sensitive(self, params):
        keys_sensitive = ("pass", "pwd", "token", "secret", "key", "auth", "svg", "text", "html", "sql", "query")
        try:
            if isinstance(params, dict):
                out = {}
                for k, v in params.items():
                    ks = str(k or "").lower()
                    if any(t in ks for t in keys_sensitive):
                        out[k] = "<masked>"
                    else:
                        out[k] = self._mask_sensitive(v)
                return out
            if isinstance(params, (list, tuple)):
                out = []
                for v in list(params):
                    sv = str(v or "")
                    if len(sv) > 120:
                        out.append("<masked>")
                    else:
                        out.append(v)
                return out
            sv = str(params or "")
            if len(sv) > 160:
                return "<masked>"
            return params
        except Exception:
            return "<masked>"

    def _value_to_text(self, value):
        try:
            if isinstance(value, dict):
                parts = []
                for k in sorted(value.keys()):
                    parts.append("{}={}".format(k, value.get(k)))
                return "{" + ", ".join(parts) + "}"
            if isinstance(value, (list, tuple, set)):
                return "[" + ", ".join([str(v) for v in list(value)]) + "]"
            return str(value)
        except Exception:
            return repr(value)

    def _render(self):
        if self._dialog is None:
            return
        if self._log is not None:
            lines = list(self._log_lines)
            flt = str(self._console_log_filter_text or "").strip().lower()
            if flt:
                terms = [t.strip() for t in flt.split("|") if str(t).strip()]
                if terms:
                    lines = [ln for ln in lines if any(t in str(ln or "").lower() for t in terms)]
                else:
                    lines = [ln for ln in lines if flt in str(ln or "").lower()]
            self._log.setPlainText("\n".join(lines))
            sb = self._log.verticalScrollBar()
            if sb is not None:
                sb.setValue(sb.maximum())
        if self._tree is not None and self._tree_dirty:
            self._tree.clear()
            nodes = {}

            def _ensure(path_parts):
                parent = None
                full = ""
                for p in path_parts:
                    full = p if not full else (full + "." + p)
                    it = nodes.get(full)
                    if it is None:
                        if parent is None:
                            it = QtWidgets.QTreeWidgetItem([str(p), "", ""])
                            self._tree.addTopLevelItem(it)
                        else:
                            it = QtWidgets.QTreeWidgetItem([str(p), "", ""])
                            parent.addChild(it)
                        nodes[full] = it
                    parent = it
                return parent

            for k, v in self._state_prev.items():
                if not self._path_allowed(str(k)):
                    continue
                parts = str(k).split(".")
                leaf = _ensure(parts[:-1]) if len(parts) > 1 else None
                key_name = parts[-1]
                it = QtWidgets.QTreeWidgetItem([str(key_name), str(v), ""])
                if leaf is None:
                    self._tree.addTopLevelItem(it)
                else:
                    leaf.addChild(it)
            self._tree.expandAll()
            self._tree_dirty = False

    def refresh(self):
        if self._dialog is not None and self._dialog.isVisible():
            self._schedule_render()

    def _set_console_log_filter(self, text):
        try:
            self._console_log_filter_text = str(text or "")
            self._schedule_render()
        except Exception:
            pass

    def _activate_ghost_jump_focus(self):
        try:
            keys = (
                "runtime.multiline.ghost.trigger.best_found",
                "runtime.multiline.ghost.trigger.self_fallback_used",
                "runtime.multiline.ghost.trigger.scan.candidates",
                "runtime.multiline.ghost.trigger.reject.active_gid",
                "runtime.multiline.ghost.trigger.reject.distance",
                "runtime.multiline.ghost.trigger.nearest_any_gid",
                "runtime.multiline.ghost.trigger.nearest_any_d2",
                "runtime.multiline.ghost.trigger.nearest_nonself_gid",
                "runtime.multiline.ghost.trigger.nearest_nonself_d2",
                "runtime.multiline.ghost.calc.den",
                "runtime.multiline.ghost.calc.ghost_dir",
                "runtime.multiline.ghost.render.branch_anchor",
                "runtime.multiline.ghost.render.snapshot.ghost_dir_x",
                "runtime.multiline.ghost.render.snapshot.ghost_dir_y",
                "runtime.multiline.corner_lock.axis_li",
                "runtime.multiline.corner_lock.master_edge",
                "runtime.multiline.corner_lock.master_fixed",
            )
            self._selection_mode = "custom"
            self._selected_prefixes = set(keys)
            self._console_log_filter_text = "runtime.multiline.ghost.trigger.best_found|runtime.multiline.ghost.trigger.self_fallback_used|runtime.multiline.ghost.trigger.scan.candidates|runtime.multiline.ghost.trigger.reject.active_gid|runtime.multiline.ghost.trigger.reject.distance|runtime.multiline.ghost.trigger.nearest_any_gid|runtime.multiline.ghost.trigger.nearest_any_d2|runtime.multiline.ghost.trigger.nearest_nonself_gid|runtime.multiline.ghost.trigger.nearest_nonself_d2|runtime.multiline.ghost.calc.den|runtime.multiline.ghost.calc.ghost_dir|runtime.multiline.ghost.render.branch_anchor|runtime.multiline.ghost.render.snapshot.ghost_dir_x|runtime.multiline.ghost.render.snapshot.ghost_dir_y|runtime.multiline.corner_lock.axis_li|runtime.multiline.corner_lock.master_edge|runtime.multiline.corner_lock.master_fixed"
            if self._console_log_filter is not None:
                self._console_log_filter.setText(self._console_log_filter_text)
            self._rebuild_settings_tree()
            self._filter_settings_tree()
            self._schedule_render()
        except Exception:
            pass

    def _rebuild_settings_tree(self):
        if self._settings_tree is None:
            return
        self._refresh_discovery()
        self._rebuilding_settings = True
        self._settings_tree.blockSignals(True)
        self._settings_tree.clear()
        prefixes = set()
        for p in self._discovered:
            cur = str(p)
            while cur:
                prefixes.add(cur)
                if "." not in cur:
                    break
                cur = cur.rsplit(".", 1)[0]
        nodes = {}

        def _ensure(parts):
            parent = None
            full = ""
            for seg in parts:
                full = seg if not full else (full + "." + seg)
                it = nodes.get(full)
                if it is None:
                    label = seg
                    if parent is None:
                        it = QtWidgets.QTreeWidgetItem([label, full, ""])
                        self._settings_tree.addTopLevelItem(it)
                    else:
                        it = QtWidgets.QTreeWidgetItem([label, full, ""])
                        parent.addChild(it)
                    if self._settings_status_enabled:
                        meta = sorted(list(self._discovered_meta.get(full, set()) or []))
                        it.setText(2, ",".join(meta))
                    it.setFlags(it.flags() | QtCore.Qt.ItemIsUserCheckable)
                    if self._selection_mode == "all":
                        checked = True
                    elif self._selection_mode == "none":
                        checked = False
                    else:
                        checked = full in self._selected_prefixes
                    it.setCheckState(0, QtCore.Qt.Checked if checked else QtCore.Qt.Unchecked)
                    it.setData(0, QtCore.Qt.UserRole, full)
                    nodes[full] = it
                parent = it
            return parent

        for p in sorted(prefixes):
            parts = str(p).split(".")
            _ensure(parts)
        self._settings_tree.expandAll()
        self._settings_tree.blockSignals(False)
        self._rebuilding_settings = False

    def _filter_settings_tree(self):
        try:
            if self._settings_tree is None:
                return
            txt = ""
            if self._settings_search is not None:
                txt = str(self._settings_search.text() or "").strip().lower()
            def _match_or_child(it):
                path = str(it.data(0, QtCore.Qt.UserRole) or it.text(1) or it.text(0) or "").strip().lower()
                own = True if not txt else (txt in path)
                child_hit = False
                for ci in range(it.childCount()):
                    ch = it.child(ci)
                    if _match_or_child(ch):
                        child_hit = True
                show = bool(own or child_hit)
                it.setHidden(not show)
                return show

            for i in range(self._settings_tree.topLevelItemCount()):
                _match_or_child(self._settings_tree.topLevelItem(i))
        except Exception:
            pass


class _RuntimeQtEventTap(QtCore.QObject):
    def __init__(self, dbg):
        super().__init__(None)
        self._dbg = dbg
        self._last_move_ts = 0.0
        self._last_move_sig = ""

    def eventFilter(self, obj, event):
        try:
            if self._dbg is None:
                return False
            et = int(event.type())
            # Global Pause/Break toggle must work even when debug is disabled.
            if et == int(QtCore.QEvent.KeyPress):
                try:
                    key = int(getattr(event, "key", lambda: 0)())
                except Exception:
                    key = 0
                if key == int(QtCore.Qt.Key_Pause):
                    self._dbg.set_enabled(not bool(self._dbg.is_enabled()))
                    return True
            if not self._dbg.is_enabled():
                return False
            cls = str(getattr(obj, "__class__", type(obj)).__name__ or "")
            oname = ""
            try:
                oname = str(obj.objectName() or "")
            except Exception:
                oname = ""
            target = cls if not oname else "{}#{}".format(cls, oname)
            if self._dbg._path_allowed("runtime.qt.last_target"):
                self._dbg.emit("runtime.qt.last_target", target)
            if self._dbg._path_allowed("runtime.qt.last_type"):
                self._dbg.emit("runtime.qt.last_type", et)

            if et == int(QtCore.QEvent.MouseButtonPress):
                self._emit_mouse("press", event, target)
            elif et == int(QtCore.QEvent.MouseButtonRelease):
                self._emit_mouse("release", event, target)
            elif et == int(QtCore.QEvent.MouseButtonDblClick):
                self._emit_mouse("double_click", event, target)
            elif et == int(QtCore.QEvent.MouseMove):
                self._emit_mouse_move(event, target)
            elif et == int(QtCore.QEvent.ContextMenu):
                self._emit_context(event, target)
            elif et == int(QtCore.QEvent.Wheel):
                self._emit_wheel(event, target)
            elif et == int(QtCore.QEvent.KeyPress):
                self._dbg.emit("runtime.key.press", {"target": target, "key": int(getattr(event, "key", lambda: 0)())})
            elif et == int(QtCore.QEvent.KeyRelease):
                self._dbg.emit("runtime.key.release", {"target": target, "key": int(getattr(event, "key", lambda: 0)())})
            elif et == int(QtCore.QEvent.FocusIn):
                self._dbg.emit("runtime.focus.in", target)
            elif et == int(QtCore.QEvent.FocusOut):
                self._dbg.emit("runtime.focus.out", target)
        except Exception:
            pass
        return False

    def _emit_mouse(self, kind, event, target):
        try:
            x = y = gx = gy = 0.0
            if hasattr(event, "position"):
                p = event.position()
                x = float(p.x())
                y = float(p.y())
            elif hasattr(event, "pos"):
                p = event.pos()
                x = float(p.x())
                y = float(p.y())
            if hasattr(event, "globalPosition"):
                gp = event.globalPosition()
                gx = float(gp.x())
                gy = float(gp.y())
            elif hasattr(event, "globalPos"):
                gp = event.globalPos()
                gx = float(gp.x())
                gy = float(gp.y())
            btn = int(getattr(event, "button", lambda: 0)())
            mods = int(getattr(event, "modifiers", lambda: 0)())
            self._dbg.emit(
                "runtime.mouse.{}".format(kind),
                {"target": target, "x": round(x, 2), "y": round(y, 2), "gx": round(gx, 2), "gy": round(gy, 2), "button": btn, "mods": mods},
            )
        except Exception:
            pass

    def _emit_mouse_move(self, event, target):
        try:
            now = time.perf_counter()
            x = y = 0.0
            if hasattr(event, "position"):
                p = event.position()
                x = float(p.x())
                y = float(p.y())
            elif hasattr(event, "pos"):
                p = event.pos()
                x = float(p.x())
                y = float(p.y())
            sig = "{}:{:.1f}:{:.1f}".format(target, x, y)
            # keep move logging useful, not flooding duplicates
            if (now - self._last_move_ts) < 0.02 and sig == self._last_move_sig:
                return
            self._last_move_ts = now
            self._last_move_sig = sig
            self._dbg.emit("runtime.mouse.move", {"target": target, "x": round(x, 2), "y": round(y, 2)})
        except Exception:
            pass

    def _emit_context(self, event, target):
        try:
            x = y = 0.0
            if hasattr(event, "pos"):
                p = event.pos()
                x = float(p.x())
                y = float(p.y())
            reason = int(getattr(event, "reason", lambda: 0)())
            self._dbg.emit("runtime.context.open", {"target": target, "x": round(x, 2), "y": round(y, 2), "reason": reason})
        except Exception:
            pass

    def _emit_wheel(self, event, target):
        try:
            delta = 0
            if hasattr(event, "angleDelta"):
                d = event.angleDelta()
                delta = int(d.y())
            self._dbg.emit("runtime.mouse.wheel", {"target": target, "delta": delta})
        except Exception:
            pass
