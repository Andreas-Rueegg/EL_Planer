# -*- coding: utf-8 -*-
"""ELPlaner Start context toolbar (large buttons)."""

import os

from sgk_library.i18n import tr as _tr

try:
    from PySide2 import QtCore, QtGui, QtWidgets
except Exception:
    from PySide6 import QtCore, QtGui, QtWidgets  # type: ignore


def _icon_path(filename):
    try:
        import sgk_library

        base = os.path.normpath(os.path.join(os.path.dirname(sgk_library.__file__), "..", "Resources", "icons"))
        path = os.path.join(base, str(filename or ""))
        return path if os.path.isfile(path) else ""
    except Exception:
        return ""


def _icon(filename):
    path = _icon_path(filename)
    if path:
        return QtGui.QIcon(path)
    return QtGui.QIcon()


class ELPlanerStartToolbar(QtWidgets.QWidget):
    def __init__(self, parent=None, controller=None):
        super().__init__(parent)
        self.setObjectName("ELPlaner_StartToolbar")
        self._controller = controller
        self._force_sgk_override = None
        self._build()

    def _build(self):
        self.actNewProject = QtWidgets.QAction(_icon("project_new.svg"), _tr("Neues Projekt"), self)
        self.actNewProject.setObjectName("start.new_project")
        self.actOpenProject = QtWidgets.QAction(_icon("project_manager.svg"), _tr("Projekt oeffnen"), self)
        self.actOpenProject.setObjectName("start.open_project")
        self.actNewSchema = QtWidgets.QAction(_icon("sgk_schema.svg"), _tr("Neues Schema"), self)
        self.actNewSchema.setObjectName("start.new_schema")
        self.actNewPlan = QtWidgets.QAction(_icon("sgk_schema.svg"), _tr("Neuer Plan"), self)
        self.actNewPlan.setObjectName("start.new_plan")
        self.actNewDispo = QtWidgets.QAction(_icon("sgk_schema.svg"), _tr("Neue Disposition"), self)
        self.actNewDispo.setObjectName("start.new_disposition")
        self.actNewProject.triggered.connect(self._on_new_project)
        self.actOpenProject.triggered.connect(self._on_open_project)
        self.actNewSchema.triggered.connect(self._on_new_schema)
        self._actions = [
            self.actNewProject,
            self.actOpenProject,
            self.actNewSchema,
            self.actNewPlan,
            self.actNewDispo,
        ]
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        def _mk(action):
            btn = QtWidgets.QToolButton(self)
            btn.setToolButtonStyle(QtCore.Qt.ToolButtonTextBesideIcon)
            btn.setIconSize(QtCore.QSize(18, 18))
            btn.setDefaultAction(action)
            btn.setMinimumHeight(24)
            return btn

        btn_new = _mk(self.actNewProject)
        btn_open = _mk(self.actOpenProject)
        btn_schema = _mk(self.actNewSchema)
        btn_plan = _mk(self.actNewPlan)
        btn_dispo = _mk(self.actNewDispo)

        layout.addWidget(btn_new)
        layout.addWidget(btn_open)
        layout.addWidget(btn_schema)
        layout.addWidget(btn_plan)
        layout.addWidget(btn_dispo)
        layout.addSpacing(8)

        layout.addStretch(1)

        self._buttons = [btn_new, btn_open, btn_schema, btn_plan, btn_dispo]
        self._all_buttons = [btn_new, btn_open, btn_schema, btn_plan, btn_dispo]
        if self._controller:
            try:
                self._controller.apply_start_toolbar(self)
            except Exception:
                pass

    def apply_visibility_mask(self, visible_map=None):
        """Apply visibility/enabled rules to all icon buttons."""
        visible_map = dict(visible_map or {})
        for btn in list(getattr(self, "_buttons", []) or []):
            act = btn.defaultAction() if btn else None
            key = None
            if act is not None:
                try:
                    key = act.objectName()
                except Exception:
                    try:
                        key = act.objectName
                    except Exception:
                        key = None
            if not key:
                key = str(act.text() if act else "")
            rule = visible_map.get(str(key), None)
            if rule is None:
                btn.setVisible(True)
                btn.setEnabled(True)
                continue
            if isinstance(rule, dict):
                btn.setVisible(bool(rule.get("visible", True)))
                btn.setEnabled(bool(rule.get("enabled", True)))
            else:
                btn.setVisible(bool(rule))
                btn.setEnabled(bool(rule))

    def _run_command(self, cmd_name, title):
        try:
            import FreeCADGui as Gui
        except Exception:
            QtWidgets.QMessageBox.warning(self, title, _tr("FreeCAD GUI nicht verfuegbar."))
            return
        try:
            if cmd_name not in Gui.listCommands():
                from sgk_library import commands as sgk_commands
                sgk_commands.ensure_commands()
        except Exception:
            pass
        try:
            Gui.runCommand(cmd_name, 0)
        except Exception as e:
            QtWidgets.QMessageBox.warning(self, title, _tr("Befehl fehlgeschlagen:\n{err}").format(err=str(e)))

    def _on_new_project(self):
        self._run_command("SGK_Library_NewProject", _tr("Neues Projekt"))

    def _on_open_project(self):
        self._run_command("SGK_Library_ProjectManager", _tr("Projekt oeffnen"))

    def _on_new_schema(self):
        self._run_command("SGK_ELEKTRO_SchemaInit", _tr("Neues Schema"))
        self._run_command("SGK_ELEKTRO_SchemaView", _tr("Schema Ansicht"))

    def set_icons_visible(self, visible):
        for btn in list(getattr(self, "_all_buttons", []) or []):
            try:
                btn.setVisible(bool(visible))
            except Exception:
                pass
