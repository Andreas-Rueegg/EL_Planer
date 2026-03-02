# -*- coding: utf-8 -*-
"""Context menu handlers for SGK Library Browser.

Extracted from the legacy V4.10 browser. These functions expect the active
SGKLibraryPanel instance as `panel`.
"""

import time
import traceback

import FreeCAD as App
import FreeCADGui as Gui

# Qt Import (PySide2/PySide6 fallback)
try:
    from PySide2 import QtCore, QtGui, QtWidgets
except Exception:
    try:
        from PySide6 import QtCore, QtGui, QtWidgets
    except Exception:
        from PySide import QtCore, QtGui, QtWidgets


def _call(panel, fn_name, *args, **kwargs):
    """Call a legacy module-level helper function if available.

    The original macro kept a few helpers as module-level functions. We keep
    compatibility by letting the panel expose the legacy module globals in
    `panel._legacy_globals`.
    """
    try:
        g = getattr(panel, '_legacy_globals', None)
        if isinstance(g, dict):
            fn = g.get(fn_name)
            if callable(fn):
                return fn(*args, **kwargs)
    except Exception:
        pass
    return None


def on_nav_context_menu(panel, pos):
    # Debounce: both widget + viewport signals may fire in some FreeCAD/Qt builds
    try:
        now = time.time()
        last = float(getattr(panel, "_last_nav_ctx_t", 0.0))
        if (now - last) < 0.15:
            return
        panel._last_nav_ctx_t = now
    except Exception:
        pass

    # Normalize pos to viewport coordinates (sender can be navCats or viewport)
    try:
        vp = panel.navCats.viewport()
        s = panel.sender()
        if s is not None and s is not vp:
            try:
                pos = vp.mapFrom(panel.navCats, pos)
            except Exception:
                pass
    except Exception:
        pass

    item = panel.navCats.itemAt(pos)
    menu = QtWidgets.QMenu(panel)

    # Right-click on empty area -> allow creating category in current level
    if not item:
        actNew = menu.addAction("Neue Kategorie…")
        act = menu.exec_(panel.navCats.viewport().mapToGlobal(pos))
        if act == actNew:
            parent_id = getattr(panel, "selected_category_id", None)
            if parent_id is None:
                try:
                    parent_id = int(panel.nav_stack[-1]) if getattr(panel, "nav_stack", None) else None
                except Exception:
                    parent_id = None
            if parent_id is None:
                try:
                    parent_id = _call(panel, 'get_root_category_id')
                except Exception:
                    parent_id = None
            panel._create_category_dialog(parent_id, "Neue Kategorie")
        return

    kind, _id = item.data(QtCore.Qt.UserRole)

    if kind == "cat":
        actNewChild = menu.addAction("Neue Unterkategorie…")
        menu.addSeparator()
        actEdit = menu.addAction("Kategorie umbenennen…")
        actSort = menu.addAction("Sortierung…")
        menu.addSeparator()
        actImg = menu.addAction("Bild ersetzen…")
        actImgDel = menu.addAction("Bild löschen")
        menu.addSeparator()
        actDel = menu.addAction("Kategorie löschen…")

        # disable delete if subtree contains assets
        try:
            subtree = panel._get_category_subtree_ids(int(_id))
            ac = _call(panel, 'count_assets_in_category_ids', subtree)
            if ac and int(ac) > 0:
                actDel.setEnabled(False)
                actDel.setText("Kategorie löschen… (Assets vorhanden)")
        except Exception:
            pass

        act = menu.exec_(panel.navCats.viewport().mapToGlobal(pos))
        if act == actNewChild:
            panel._create_category_dialog(int(_id), "Neue Unterkategorie")
        elif act == actEdit:
            panel._edit_category(int(_id))
        elif act == actSort:
            panel._edit_category_sort(int(_id))
        elif act == actImg:
            panel._replace_category_image(int(_id))
        elif act == actImgDel:
            panel._delete_category_image(int(_id))
        elif act == actDel:
            panel._delete_category(int(_id))
        return

    actImport = menu.addAction("Import (Projekt)")
    actOpen = menu.addAction("Öffnen (FCStd)")
    menu.addSeparator()
    actThumbRegen = menu.addAction("Thumbnail neu aus Asset")
    actThumbReplace = menu.addAction("Thumbnail ersetzen aus Datei…")
    actThumbEdit = menu.addAction("Thumbnail bearbeiten…")
    actThumbDel = menu.addAction("Thumbnail löschen…")
    act = menu.exec_(panel.navCats.viewport().mapToGlobal(pos))
    if act == actImport:
        panel.on_nav_item_doubleclick(item)
    elif act == actOpen:
        panel._select_asset(int(_id))
        panel.on_refresh_files()
        panel.on_open_fcstd()
    elif act == actThumbRegen:
        panel._thumb_regen_from_asset(int(_id))
    elif act == actThumbReplace:
        panel._thumb_replace_from_file(int(_id))
    elif act == actThumbEdit:
        panel._thumb_edit(int(_id))
    elif act == actThumbDel:
        panel._thumb_delete(int(_id))


def on_catalog_context_menu(panel, pos):
    """Right-click context menu on the asset grid (catalogGrid).
    Works with different Qt/FreeCAD builds by normalizing coordinates and data formats.
    """
    # Debounce: widget + viewport signals may both fire
    try:
        now = time.time()
        last = float(getattr(panel, "_last_cat_ctx_t", 0.0))
        if (now - last) < 0.15:
            return
        panel._last_cat_ctx_t = now
    except Exception:
        pass

    # Normalize pos to viewport coordinates (sender can be catalogGrid or its viewport)
    try:
        vp = panel.catalogGrid.viewport()
        s = panel.sender()
        if s is not None and s is not vp:
            try:
                pos = vp.mapFrom(panel.catalogGrid, pos)
            except Exception:
                pass
    except Exception:
        pass

    item = panel.catalogGrid.itemAt(pos)
    if not item:
        return

    data = item.data(QtCore.Qt.UserRole)

    # Accept multiple formats for historical compatibility
    kind = None
    _id = None
    if isinstance(data, dict):
        kind = data.get("type")
        _id = data.get("id")
    elif isinstance(data, (tuple, list)) and len(data) >= 2:
        kind, _id = data[0], data[1]
    elif isinstance(data, (int, float, str)):
        # In older builds assets were stored as int IDs
        try:
            kind, _id = "asset", int(data)
        except Exception:
            return

    if not kind or _id is None:
        return

    menu = QtWidgets.QMenu(panel)

    if kind == "cat":
        actOpen = menu.addAction("Öffnen Kategorie")
        actNewChild = menu.addAction("Neue Unterkategorie…")
        menu.addSeparator()
        actEdit = menu.addAction("Kategorie umbenennen…")
        actSort = menu.addAction("Sortierung…")
        menu.addSeparator()
        actImg = menu.addAction("Bild ersetzen…")
        actImgDel = menu.addAction("Bild löschen")
        menu.addSeparator()
        actDel = menu.addAction("Kategorie löschen…")

        # disable delete if subtree contains assets
        try:
            subtree = panel._get_category_subtree_ids(int(_id))
            ac = _call(panel, 'count_assets_in_category_ids', subtree)
            if ac and int(ac) > 0:
                actDel.setEnabled(False)
                actDel.setText("Kategorie löschen… (Assets vorhanden)")
        except Exception:
            pass

        act = menu.exec_(panel.catalogGrid.viewport().mapToGlobal(pos))
        if act == actOpen:
            panel._enter_category(int(_id))
        elif act == actNewChild:
            panel._create_category_dialog(int(_id), "Neue Unterkategorie")
        elif act == actEdit:
            panel._edit_category(int(_id))
        elif act == actSort:
            panel._edit_category_sort(int(_id))
        elif act == actImg:
            panel._replace_category_image(int(_id))
        elif act == actImgDel:
            panel._delete_category_image(int(_id))
        elif act == actDel:
            panel._delete_category(int(_id))
        try:
            panel.load_catalog_grid()
            panel._nav_set_header()
        except Exception:
            pass
        return

    # --- Asset menu ---
    actImport = menu.addAction("Import (Projekt)")
    actOpen = menu.addAction("Öffnen (FCStd)")
    menu.addSeparator()
    actThumbRegen = menu.addAction("Thumbnail neu aus Asset")
    actThumbReplace = menu.addAction("Thumbnail ersetzen aus Datei…")
    actThumbEdit = menu.addAction("Thumbnail bearbeiten…")
    actThumbDel = menu.addAction("Thumbnail löschen…")

    act = menu.exec_(panel.catalogGrid.viewport().mapToGlobal(pos))
    if act == actImport:
        panel._select_asset(int(_id))
        panel.on_refresh_files()
        panel.on_import_selected()
    elif act == actOpen:
        panel._select_asset(int(_id))
        panel.on_refresh_files()
        panel.on_open_fcstd()
    elif act == actThumbRegen:
        panel._thumb_regen_from_asset(int(_id))
    elif act == actThumbReplace:
        panel._thumb_replace_from_file(int(_id))
    elif act == actThumbEdit:
        panel._thumb_edit(int(_id))
    elif act == actThumbDel:
        panel._thumb_delete(int(_id))

# ---------- Kategorie Aktionen (Kontextmenü) ----------


def on_tree_context_menu(panel, pos):
    it = panel.tree.itemAt(pos)
    if not it:
        return
    kind = it.data(0, QtCore.Qt.UserRole)
    _id = it.data(0, QtCore.Qt.UserRole + 1)

    menu = QtWidgets.QMenu(panel)

    if kind == "cat":
        cat_id = int(_id)
        actNew = menu.addAction("Neue Kategorie…")
        actImg = menu.addAction("Bild ersetzen…")
        actImgDel = menu.addAction("Bild löschen")
        menu.addSeparator()
        actRefresh = menu.addAction("Refresh")

        chosen = menu.exec_(panel.tree.viewport().mapToGlobal(pos))
        if chosen == actNew:
            panel.tree.setCurrentItem(it)
            panel.on_new_category()
        elif chosen == actImg:
            panel._replace_category_image(cat_id)
        elif chosen == actImgDel:
            try:
                _call(panel, 'update_category_image', cat_id, None)
                panel.set_status("Kategorie-Bild gelöscht.")
                panel.on_reload_tree()
            except Exception as e:
                panel.set_status(panel._friendly_db_error(e))
        elif chosen == actRefresh:
            panel.on_reload_tree()
        return

    asset_id = int(_id)

    actEdit = menu.addAction("Edit Parameters…")
    actPrev = menu.addAction("View 3D Preview (deaktiviert)")
    actPrev.setEnabled(False)
    menu.addSeparator()

    # Projektabhängige Import-Optionen
    proj = panel._get_project_doc()
    actImportExisting = None
    if proj is not None:
        actImportExisting = menu.addAction("In bestehendes Projekt importieren")

    actImportNew = menu.addAction("Neues Projekt starten & importieren")
    actOpen = menu.addAction("Nur öffnen (FCStd)")

    menu.addSeparator()
    actCopy = menu.addAction("Copy to new asset…")
    actMove = menu.addAction("Change Kategorie…")
    menu.addSeparator()
    actDel = menu.addAction("Delete…")

    chosen = menu.exec_(panel.tree.viewport().mapToGlobal(pos))
    if not chosen:
        return

    if chosen == actEdit:
        panel._select_asset(asset_id, open_tab="Stammdaten")
    elif chosen == actPrev:
        panel._select_asset(asset_id, open_tab="Vorschau")
        panel._preview_asset(asset_id)
    elif actImportExisting and chosen == actImportExisting:
        panel._select_asset(asset_id, open_tab="Dateien")
        panel._import_best_file(asset_id, target_doc=proj)
    elif chosen == actImportNew:
        panel._select_asset(asset_id, open_tab="Dateien")
        newdoc = App.newDocument("Project")
        Gui.ActiveDocument = Gui.getDocument(newdoc.Name)
        panel._import_best_file(asset_id, target_doc=newdoc)
    elif chosen == actOpen:
        panel._select_asset(asset_id, open_tab="Dateien")
        panel._open_fcstd_from_asset(asset_id)
    elif chosen == actCopy:
        panel._copy_asset_dialog(asset_id)
    elif chosen == actMove:
        panel._move_asset_dialog(asset_id)
    elif chosen == actDel:
        panel._delete_asset_confirm(asset_id)

# ---------- asset load / preview / files ----------

