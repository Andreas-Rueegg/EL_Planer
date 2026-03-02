# -*- coding: utf-8 -*-
"""Simple JSON-based i18n helper for SGK Library / ELEKTRO."""

from __future__ import annotations

import json
from pathlib import Path

try:
    import FreeCAD as App  # type: ignore
except Exception:
    App = None  # type: ignore

try:
    from PySide2 import QtCore
except Exception:
    try:
        from PySide6 import QtCore  # type: ignore
    except Exception:
        QtCore = None  # type: ignore


_LANG_PARAM_PATH = "User parameter:BaseApp/Preferences/Mod/SGK_Library"
_LANG_PARAM_KEY = "ui_language"
_DEFAULT_LANG = "de"
_LANG_LABELS = {
    "de": "Deutsch",
    "en": "English",
    "fr": "Francais",
    "es": "Espanol",
    "it": "Italiano",
}
_CACHE = {}
_CURRENT = None


def _locale_dir() -> Path:
    return Path(__file__).resolve().parent / "locales"


def _load_map(lang_code: str) -> dict:
    code = str(lang_code or "").strip().lower()
    if not code:
        code = _DEFAULT_LANG
    if code in _CACHE:
        return _CACHE[code]
    p = _locale_dir() / (code + ".json")
    data = {}
    if p.is_file():
        try:
            data = json.loads(p.read_text(encoding="utf-8", errors="replace"))
            if not isinstance(data, dict):
                data = {}
        except Exception:
            data = {}
    _CACHE[code] = data
    return data


def available_languages():
    out = []
    for p in sorted(_locale_dir().glob("*.json")):
        code = p.stem.lower()
        out.append(
            {
                "code": code,
                "name": _LANG_LABELS.get(code, code.upper()),
            }
        )
    if not out:
        out.append({"code": _DEFAULT_LANG, "name": _LANG_LABELS.get(_DEFAULT_LANG, "Deutsch")})
    return out


def _param_get():
    if App is None:
        return None
    try:
        return App.ParamGet(_LANG_PARAM_PATH)
    except Exception:
        return None


def current_language() -> str:
    global _CURRENT
    if _CURRENT:
        return _CURRENT
    code = _DEFAULT_LANG
    p = _param_get()
    if p is not None:
        try:
            code = str(p.GetString(_LANG_PARAM_KEY, _DEFAULT_LANG) or _DEFAULT_LANG).strip().lower()
        except Exception:
            code = _DEFAULT_LANG
    known = {row["code"] for row in available_languages()}
    if code not in known:
        code = _DEFAULT_LANG
    _CURRENT = code
    _load_map(code)
    return _CURRENT


def language_label(lang_code: str) -> str:
    code = str(lang_code or "").strip().lower()
    return _LANG_LABELS.get(code, code.upper())


if QtCore is not None:
    _Signal = getattr(QtCore, "Signal", None) or getattr(QtCore, "pyqtSignal")

    class _LangBus(QtCore.QObject):
        languageChanged = _Signal(str)

    _LANG_BUS = _LangBus()
else:
    _LANG_BUS = None


def set_language(lang_code: str) -> str:
    global _CURRENT
    code = str(lang_code or "").strip().lower()
    known = {row["code"] for row in available_languages()}
    if code not in known:
        code = _DEFAULT_LANG
    _CURRENT = code
    _load_map(code)
    p = _param_get()
    if p is not None:
        try:
            p.SetString(_LANG_PARAM_KEY, code)
        except Exception:
            pass
    if _LANG_BUS is not None:
        try:
            _LANG_BUS.languageChanged.emit(code)
        except Exception:
            pass
    return code


def subscribe(callback):
    if _LANG_BUS is None:
        return callback
    try:
        _LANG_BUS.languageChanged.connect(callback)
    except Exception:
        pass
    return callback


def unsubscribe(callback):
    if _LANG_BUS is None:
        return
    try:
        _LANG_BUS.languageChanged.disconnect(callback)
    except Exception:
        pass


def tr(text: str, **kwargs) -> str:
    src = str(text or "")
    data = _load_map(current_language())
    out = str(data.get(src, src))
    if kwargs:
        try:
            out = out.format(**kwargs)
        except Exception:
            pass
    return out

