# -*- coding: utf-8 -*-
"""SGK Library – Document meta storage via hidden DocumentObject."""

try:
    import FreeCAD as App
except Exception:
    App = None

META_OBJ_NAME = "SGK_ProjectMeta"
META_GROUP = "SGK"

def ensure_meta_obj(doc):
    if not doc:
        return None
    try:
        obj = doc.getObject(META_OBJ_NAME)
        if obj:
            return obj
    except Exception:
        pass
    try:
        obj = doc.addObject("App::FeaturePython", META_OBJ_NAME)
    except Exception:
        obj = doc.addObject("App::Feature", META_OBJ_NAME)

    try:
        obj.Label = "SGK Project Meta"
    except Exception:
        pass

    try:
        if not hasattr(obj, "ProjectId"):
            obj.addProperty("App::PropertyString", "ProjectId", META_GROUP, "SGK project_id")
        if not hasattr(obj, "ProjectFileId"):
            obj.addProperty("App::PropertyString", "ProjectFileId", META_GROUP, "SGK project_file_id")
    except Exception:
        pass

    try:
        obj.ViewObject.Visibility = False
    except Exception:
        pass
    return obj

def set_project_link(doc, project_id, project_file_id):
    obj = ensure_meta_obj(doc)
    if not obj:
        return False
    try:
        obj.ProjectId = str(project_id)
        obj.ProjectFileId = str(project_file_id)
        return True
    except Exception:
        return False

def get_project_link(doc):
    if not doc:
        return None, None
    try:
        obj = doc.getObject(META_OBJ_NAME)
        if not obj:
            return None, None
        pid = (getattr(obj, "ProjectId", "") or "").strip()
        fid = (getattr(obj, "ProjectFileId", "") or "").strip()
        return (int(pid) if pid.isdigit() else None), (int(fid) if fid.isdigit() else None)
    except Exception:
        return None, None

def is_sgk_doc(doc):
    pid, fid = get_project_link(doc)
    return bool(pid and fid)
