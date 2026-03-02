# -*- coding: utf-8 -*-
"""Project overview list for ELPlaner (project containers table)."""

try:
    from PySide2 import QtCore, QtGui, QtWidgets
except Exception:
    from PySide6 import QtCore, QtGui, QtWidgets  # type: ignore

import os
from sgk_library.i18n import tr as _tr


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


class ELPlanerProjectOverview(QtWidgets.QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("ELPlaner_ProjectOverview")
        self._last_docs = []
        self._build()

    def _build(self):
        layout = QtWidgets.QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)
        layout.setSpacing(6)

        lb_overview = QtWidgets.QLabel(_tr("Projektuebersicht"), self)
        layout.addWidget(lb_overview)

        self._schema_table = QtWidgets.QTableWidget(0, 6, self)
        self._schema_table.setHorizontalHeaderLabels(
            [_tr("Container"), _tr("Typ"), _tr("Erstellt"), _tr("Geaendert"), _tr("Status"), _tr("Aktionen")]
        )
        self._schema_table.verticalHeader().setVisible(False)
        self._schema_table.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self._schema_table.setSelectionMode(QtWidgets.QAbstractItemView.NoSelection)
        self._schema_table.setFocusPolicy(QtCore.Qt.NoFocus)
        self._schema_table.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.Stretch)
        self._schema_table.setMinimumHeight(140)
        layout.addWidget(self._schema_table, 1)

    def refresh_schema_overview(self, doc=None, docs=None):
        try:
            from sgk_library.elektro.commands.schema_pages import list_schemas
        except Exception:
            return
        tbl = getattr(self, "_schema_table", None)
        if not tbl:
            return

        if docs is None:
            if isinstance(doc, (list, tuple)):
                docs = list(doc)
            elif doc:
                docs = [doc]
            else:
                docs = []
        docs = [d for d in (docs or []) if d]
        docs.sort(key=lambda d: str(getattr(d, "Label", "") or getattr(d, "Name", "") or "").lower())
        self._last_docs = list(docs)

        tbl.setRowCount(0)
        row_idx = 0
        for proj_doc in docs:
            proj_name = str(getattr(proj_doc, "Label", "") or getattr(proj_doc, "Name", "") or _tr("Projekt"))

            tbl.insertRow(row_idx)
            title = QtWidgets.QTableWidgetItem(_tr("Projekt: {name}").format(name=proj_name))
            try:
                font = title.font()
                font.setBold(True)
                title.setFont(font)
            except Exception:
                pass
            try:
                title.setBackground(QtGui.QColor(235, 235, 235))
            except Exception:
                pass
            try:
                title.setFlags(title.flags() & ~QtCore.Qt.ItemIsSelectable)
            except Exception:
                pass
            tbl.setItem(row_idx, 0, title)
            tbl.setSpan(row_idx, 0, 1, 6)
            row_idx += 1

            schemas = list_schemas(proj_doc) if proj_doc else []
            for schema in schemas:
                tbl.insertRow(row_idx)
                name = getattr(schema, "SGK_schema_name", "") or getattr(schema, "Label", "") or getattr(schema, "Name", "")
                ctype_raw = str(getattr(schema, "SGK_schema_type", "") or "").strip().lower()
                if ctype_raw == "plan":
                    ctype = _tr("Plan")
                elif ctype_raw in ("disposition", "dispo"):
                    ctype = _tr("Disposition")
                else:
                    ctype = _tr("Schema")
                created = getattr(schema, "CreationDate", "") or "-"
                changed = getattr(schema, "LastModified", "") or "-"
                status = _tr("OK")
                tbl.setItem(row_idx, 0, QtWidgets.QTableWidgetItem(str(name)))
                tbl.setItem(row_idx, 1, QtWidgets.QTableWidgetItem(str(ctype)))
                tbl.setItem(row_idx, 2, QtWidgets.QTableWidgetItem(str(created)))
                tbl.setItem(row_idx, 3, QtWidgets.QTableWidgetItem(str(changed)))
                tbl.setItem(row_idx, 4, QtWidgets.QTableWidgetItem(str(status)))

                actions = QtWidgets.QWidget(self)
                row = QtWidgets.QHBoxLayout(actions)
                row.setContentsMargins(0, 0, 0, 0)
                row.setSpacing(4)
                btn_open = QtWidgets.QToolButton(actions)
                btn_open.setIcon(_icon("sgk_schema.svg"))
                btn_open.setToolTip(_tr("Oeffnen"))
                btn_copy = QtWidgets.QToolButton(actions)
                btn_copy.setIcon(_icon("sgk_page_copy.svg"))
                btn_copy.setToolTip(_tr("Kopieren"))
                btn_del = QtWidgets.QToolButton(actions)
                btn_del.setIcon(_icon("sgk_page_del.svg"))
                btn_del.setToolTip(_tr("Loeschen"))
                row.addWidget(btn_open)
                row.addWidget(btn_copy)
                row.addWidget(btn_del)
                row.addStretch(1)
                tbl.setCellWidget(row_idx, 5, actions)

                btn_open.clicked.connect(lambda _=False, s=schema, d=proj_doc: self._open_schema(s, d))
                btn_copy.clicked.connect(lambda _=False, s=schema, d=proj_doc: self._copy_schema(s, d))
                btn_del.clicked.connect(lambda _=False, s=schema, d=proj_doc: self._delete_schema(s, d))
                row_idx += 1

    def _open_schema(self, schema, doc):
        try:
            from sgk_library.elektro.commands.schema_pages import set_active_schema
            from sgk_library.elektro.ui.schema_mdi_view import open_or_focus_schema_view
            if doc and schema:
                set_active_schema(doc, schema)
                open_or_focus_schema_view(schema=schema, doc=doc)
        except Exception:
            pass

    def _copy_schema(self, schema, doc):
        try:
            from sgk_library.elektro.commands.schema_pages import copy_schema
            if doc and schema:
                copy_schema(doc, schema)
                self.refresh_schema_overview(docs=self._last_docs)
        except Exception:
            pass

    def _delete_schema(self, schema, doc):
        try:
            from sgk_library.elektro.commands.schema_pages import delete_schema
            if not (doc and schema):
                return
            delete_schema(doc, schema)
            self.refresh_schema_overview(docs=self._last_docs)
        except Exception:
            pass
