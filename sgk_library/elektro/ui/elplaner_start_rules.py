# -*- coding: utf-8 -*-
"""Rules for ELPlaner start toolbar."""


def _is_sgk_project_doc(doc):
    if not doc:
        return False
    try:
        from sgk_library import meta
        if meta.is_sgk_doc(doc):
            return True
    except Exception:
        pass
    try:
        obj = doc.getObject("SGK_ProjectMeta")
        if obj:
            return True
    except Exception:
        pass
    try:
        from sgk_library import session_state
        if getattr(session_state, "_DOC_MAP", None) is not None:
            if str(getattr(doc, "Name", "")) in session_state._DOC_MAP:
                return True
    except Exception:
        pass
    try:
        obj = doc.getObject("SGK_ProjectMeta")
        if obj:
            return True
    except Exception:
        pass
    try:
        for obj in getattr(doc, "Objects", []) or []:
            try:
                if getattr(obj, "Label", "") == "SGK Project Meta":
                    return True
            except Exception:
                continue
    except Exception:
        pass
    try:
        pid = getattr(doc, "SGK_project_id", None)
        if pid and str(pid).strip():
            return True
    except Exception:
        pass
    try:
        pid = doc.getMeta("SGK_project_id")
        if pid and str(pid).strip():
            return True
    except Exception:
        pass
    try:
        import re
        name = str(getattr(doc, "Label", "") or getattr(doc, "Name", "") or "").strip()
        if re.search(r"sgk_save", name, re.IGNORECASE):
            return True
    except Exception:
        pass
    return False


def apply_start_rules(toolbar, controller):
    doc = getattr(controller, "doc", None)
    is_sgk = _is_sgk_project_doc(doc)
    try:
        force = getattr(toolbar, "_force_sgk_override", None)
        if force is not None:
            is_sgk = bool(force)
    except Exception:
        pass
    visible = {
        "start.new_project": {"visible": True, "enabled": True},
        "start.open_project": {"visible": True, "enabled": True},
        "start.new_schema": {"visible": bool(is_sgk), "enabled": bool(is_sgk)},
        "start.new_plan": {"visible": bool(is_sgk), "enabled": bool(is_sgk)},
        "start.new_disposition": {"visible": bool(is_sgk), "enabled": bool(is_sgk)},
    }
    try:
        toolbar.apply_visibility_mask(visible)
    except Exception:
        pass
