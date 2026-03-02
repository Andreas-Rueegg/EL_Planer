# -*- coding: utf-8 -*-
"""SGK Library session state (macro-like mapping)."""

_DOC_MAP = {}  # doc_name -> {"project_id": int, "project_file_id": int}

def register_doc(doc_name, project_id, project_file_id):
    if not doc_name:
        return
    try:
        _DOC_MAP[str(doc_name)] = {"project_id": int(project_id), "project_file_id": int(project_file_id)}
    except Exception:
        pass

def get_for_doc(doc_name):
    try:
        return _DOC_MAP.get(str(doc_name))
    except Exception:
        return None

def pick_registered_doc_name(open_doc_names=None):
    regs = list(_DOC_MAP.keys())
    if open_doc_names:
        s = set(open_doc_names)
        regs = [n for n in regs if n in s]
    return regs[0] if len(regs) == 1 else None


def list_registered_doc_names():
    try:
        return list(_DOC_MAP.keys())
    except Exception:
        return []


def debug_dump():
    try:
        return {k: dict(v) for k, v in _DOC_MAP.items()}
    except Exception:
        return {}
