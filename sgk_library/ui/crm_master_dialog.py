# -*- coding: utf-8 -*-
"""CRM master dialog with tabs for organizations, people, and addresses."""

from PySide2 import QtWidgets
import importlib

from sgk_library import db_settings
from sgk_library.ui import project_crm


def _cfg():
    importlib.invalidate_caches()
    importlib.reload(db_settings)
    return db_settings.as_dict()


def _connect(cfg):
    try:
        import mysql.connector  # type: ignore

        return mysql.connector.connect(
            host=cfg["host"],
            port=int(cfg["port"]),
            user=cfg["user"],
            password=cfg["password"],
            database=cfg["database"],
            charset=cfg.get("charset", "utf8mb4"),
            autocommit=False,
        )
    except Exception:
        pass
    import pymysql  # type: ignore

    return pymysql.connect(
        host=cfg["host"],
        port=int(cfg["port"]),
        user=cfg["user"],
        password=cfg["password"],
        db=cfg["database"],
        charset=cfg.get("charset", "utf8mb4"),
        autocommit=False,
    )


class CRMMasterDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("CRM Stammdaten")
        self.setModal(True)
        self.resize(1080, 640)

        self._org_map = {}

        self.tabs = QtWidgets.QTabWidget()
        self._build_org_tab()
        self._build_person_tab()
        self._build_addr_tab()

        btn_close = QtWidgets.QPushButton("Schliessen")
        btn_close.clicked.connect(self.accept)

        lay = QtWidgets.QVBoxLayout(self)
        lay.addWidget(self.tabs)
        lay.addWidget(btn_close)

        self.refresh_all()

    def _db(self):
        cfg = _cfg()
        conn = _connect(cfg)
        project_crm.ensure_crm_schema(conn, cfg)
        return conn

    @staticmethod
    def _selected_id(table):
        items = table.selectedItems()
        if not items:
            return None
        try:
            return int(items[0].text())
        except Exception:
            return None

    def _build_org_tab(self):
        w = QtWidgets.QWidget()
        v = QtWidgets.QVBoxLayout(w)
        h = QtWidgets.QHBoxLayout()
        self.org_search = QtWidgets.QLineEdit()
        self.org_search.setPlaceholderText("Suche Firma...")
        self.org_search.textChanged.connect(self.refresh_orgs)
        h.addWidget(self.org_search)
        v.addLayout(h)

        self.org_tbl = QtWidgets.QTableWidget(0, 6)
        self.org_tbl.setHorizontalHeaderLabels(["ID", "Name", "E-Mail", "Telefon", "Ort", "KT"])
        self.org_tbl.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.org_tbl.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.org_tbl.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.org_tbl.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeToContents)
        self.org_tbl.horizontalHeader().setStretchLastSection(True)
        v.addWidget(self.org_tbl)

        b = QtWidgets.QHBoxLayout()
        for text, fn in [
            ("Neu", self._org_new),
            ("Bearbeiten", self._org_edit),
            ("Loeschen", self._org_delete),
            ("Aktualisieren", self.refresh_orgs),
        ]:
            btn = QtWidgets.QPushButton(text)
            btn.clicked.connect(fn)
            b.addWidget(btn)
        b.addStretch(1)
        v.addLayout(b)
        self.tabs.addTab(w, "Firmen")

    def _build_person_tab(self):
        w = QtWidgets.QWidget()
        v = QtWidgets.QVBoxLayout(w)
        h = QtWidgets.QHBoxLayout()
        self.person_search = QtWidgets.QLineEdit()
        self.person_search.setPlaceholderText("Suche Person...")
        self.person_search.textChanged.connect(self.refresh_people)
        self.person_org = QtWidgets.QComboBox()
        self.person_org.currentIndexChanged.connect(self.refresh_people)
        h.addWidget(self.person_search, 1)
        h.addWidget(self.person_org)
        v.addLayout(h)

        self.person_tbl = QtWidgets.QTableWidget(0, 7)
        self.person_tbl.setHorizontalHeaderLabels(["ID", "Vorname", "Nachname", "Funktion", "Firma", "E-Mail", "Telefon"])
        self.person_tbl.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.person_tbl.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.person_tbl.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.person_tbl.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeToContents)
        self.person_tbl.horizontalHeader().setStretchLastSection(True)
        v.addWidget(self.person_tbl)

        b = QtWidgets.QHBoxLayout()
        for text, fn in [
            ("Neu", self._person_new),
            ("Bearbeiten", self._person_edit),
            ("Loeschen", self._person_delete),
            ("Aktualisieren", self.refresh_people),
        ]:
            btn = QtWidgets.QPushButton(text)
            btn.clicked.connect(fn)
            b.addWidget(btn)
        b.addStretch(1)
        v.addLayout(b)
        self.tabs.addTab(w, "Personen")

    def _build_addr_tab(self):
        w = QtWidgets.QWidget()
        v = QtWidgets.QVBoxLayout(w)
        h = QtWidgets.QHBoxLayout()
        self.addr_search = QtWidgets.QLineEdit()
        self.addr_search.setPlaceholderText("Suche Adresse...")
        self.addr_search.textChanged.connect(self.refresh_addresses)
        self.addr_type = QtWidgets.QComboBox()
        self.addr_type.addItems(["ALL", "PROJECT", "ORG", "PERSON", "OTHER"])
        self.addr_type.currentIndexChanged.connect(self.refresh_addresses)
        h.addWidget(self.addr_search, 1)
        h.addWidget(self.addr_type)
        v.addLayout(h)

        self.addr_tbl = QtWidgets.QTableWidget(0, 8)
        self.addr_tbl.setHorizontalHeaderLabels(["ID", "Typ", "Adresse", "Zusatz", "PLZ", "Ort", "KT", "Land"])
        self.addr_tbl.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.addr_tbl.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
        self.addr_tbl.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
        self.addr_tbl.horizontalHeader().setSectionResizeMode(QtWidgets.QHeaderView.ResizeToContents)
        self.addr_tbl.horizontalHeader().setStretchLastSection(True)
        v.addWidget(self.addr_tbl)

        b = QtWidgets.QHBoxLayout()
        for text, fn in [
            ("Neu", self._addr_new),
            ("Bearbeiten", self._addr_edit),
            ("Loeschen", self._addr_delete),
            ("Aktualisieren", self.refresh_addresses),
        ]:
            btn = QtWidgets.QPushButton(text)
            btn.clicked.connect(fn)
            b.addWidget(btn)
        b.addStretch(1)
        v.addLayout(b)
        self.tabs.addTab(w, "Adressen")

    def refresh_all(self):
        self.refresh_orgs()
        self.refresh_people()
        self.refresh_addresses()

    def refresh_orgs(self):
        q = (self.org_search.text() or "").strip().lower()
        rows = []
        try:
            conn = self._db()
            try:
                rows0 = project_crm.list_organizations(conn, limit=5000)
                for r0 in rows0:
                    r = project_crm.get_organization(conn, r0.get("id"))
                    if not r:
                        continue
                    self._org_map[int(r["id"])] = r.get("name") or ""
                    hay = " ".join([r.get("name") or "", r.get("email") or "", r.get("phone") or "", r.get("locality") or "", r.get("canton") or ""]).lower()
                    if q and q not in hay:
                        continue
                    rows.append(r)
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return

        self.org_tbl.setRowCount(0)
        for r in rows:
            i = self.org_tbl.rowCount()
            self.org_tbl.insertRow(i)
            vals = [r.get("id"), r.get("name"), r.get("email"), r.get("phone"), r.get("locality"), r.get("canton")]
            for c, v in enumerate(vals):
                self.org_tbl.setItem(i, c, QtWidgets.QTableWidgetItem("" if v is None else str(v)))
        self._refresh_person_org_filter()

    def _refresh_person_org_filter(self):
        prev = self.person_org.currentData()
        self.person_org.blockSignals(True)
        self.person_org.clear()
        self.person_org.addItem("Alle Firmen", None)
        for r in range(self.org_tbl.rowCount()):
            iid = self.org_tbl.item(r, 0)
            nm = self.org_tbl.item(r, 1)
            if not iid or not nm:
                continue
            try:
                oid = int(iid.text())
            except Exception:
                continue
            self.person_org.addItem(nm.text(), oid)
        if prev:
            idx = self.person_org.findData(prev)
            if idx >= 0:
                self.person_org.setCurrentIndex(idx)
        self.person_org.blockSignals(False)

    def _org_dialog(self, data=None):
        dlg = QtWidgets.QDialog(self)
        dlg.setWindowTitle("Firma")
        f = QtWidgets.QFormLayout(dlg)
        ed = {k: QtWidgets.QLineEdit() for k in ["name", "email", "phone", "website", "line1", "line2", "postal_code", "locality", "canton"]}
        f.addRow("Name *", ed["name"])
        f.addRow("E-Mail", ed["email"])
        f.addRow("Telefon", ed["phone"])
        f.addRow("Web", ed["website"])
        f.addRow("Adresse", ed["line1"])
        f.addRow("Adress-Zusatz", ed["line2"])
        row = QtWidgets.QHBoxLayout()
        row.addWidget(ed["postal_code"])
        row.addWidget(ed["locality"], 1)
        row.addWidget(ed["canton"])
        f.addRow("PLZ / Ort", row)
        if data:
            for k, w in ed.items():
                w.setText((data.get(k) or "").strip())
        b = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        f.addRow(b)
        b.accepted.connect(dlg.accept)
        b.rejected.connect(dlg.reject)
        if dlg.exec_() != QtWidgets.QDialog.Accepted:
            return None
        if not ed["name"].text().strip():
            QtWidgets.QMessageBox.warning(self, "Fehlt", "Firmenname ist erforderlich.")
            return None
        out = {k: (w.text().strip() or None) for k, w in ed.items()}
        out["name"] = ed["name"].text().strip()
        out["country_code"] = "CH"
        return out

    def _org_new(self):
        d = self._org_dialog()
        if not d:
            return
        try:
            conn = self._db()
            try:
                project_crm.upsert_organization_with_address(conn, d["name"], line1=d.get("line1"), line2=d.get("line2"), postal_code=d.get("postal_code"), locality=d.get("locality"), canton=d.get("canton"), country_code="CH", email=d.get("email"), phone=d.get("phone"), website=d.get("website"))
                conn.commit()
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return
        self.refresh_all()

    def _org_edit(self):
        oid = self._selected_id(self.org_tbl)
        if not oid:
            return
        try:
            conn = self._db()
            try:
                data = project_crm.get_organization(conn, oid)
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return
        d = self._org_dialog(data)
        if not d:
            return
        try:
            conn = self._db()
            try:
                project_crm.update_organization(conn, oid, name=d.get("name"), line1=d.get("line1"), line2=d.get("line2"), postal_code=d.get("postal_code"), locality=d.get("locality"), canton=d.get("canton"), country_code="CH", email=d.get("email"), phone=d.get("phone"), website=d.get("website"))
                conn.commit()
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return
        self.refresh_all()

    def _org_delete(self):
        oid = self._selected_id(self.org_tbl)
        if not oid:
            return
        if QtWidgets.QMessageBox.question(self, "Loeschen", "Firma %s loeschen?" % oid, QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No) != QtWidgets.QMessageBox.Yes:
            return
        try:
            conn = self._db()
            try:
                project_crm.delete_organization(conn, oid)
                conn.commit()
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return
        self.refresh_all()

    def refresh_people(self):
        q = (self.person_search.text() or "").strip().lower()
        org_filter = self.person_org.currentData()
        rows = []
        try:
            conn = self._db()
            try:
                rows0 = project_crm.list_people(conn, org_id=org_filter, limit=5000)
                for p in rows0:
                    oname = self._org_map.get(p.get("org_id")) or ""
                    hay = " ".join([p.get("first_name") or "", p.get("last_name") or "", p.get("function_title") or "", p.get("email") or "", p.get("phone") or "", oname]).lower()
                    if q and q not in hay:
                        continue
                    p2 = dict(p)
                    p2["org_name"] = oname
                    rows.append(p2)
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return
        self.person_tbl.setRowCount(0)
        for p in rows:
            i = self.person_tbl.rowCount()
            self.person_tbl.insertRow(i)
            vals = [p.get("id"), p.get("first_name"), p.get("last_name"), p.get("function_title"), p.get("org_name"), p.get("email"), p.get("phone")]
            for c, v in enumerate(vals):
                self.person_tbl.setItem(i, c, QtWidgets.QTableWidgetItem("" if v is None else str(v)))

    def _person_dialog(self, data=None):
        dlg = QtWidgets.QDialog(self)
        dlg.setWindowTitle("Person")
        f = QtWidgets.QFormLayout(dlg)
        cb_org = QtWidgets.QComboBox()
        cb_org.addItem("", None)
        for oid, nm in sorted(self._org_map.items(), key=lambda x: (x[1] or "").lower()):
            cb_org.addItem(nm, oid)
        ed = {k: QtWidgets.QLineEdit() for k in ["first_name", "last_name", "function_title", "email", "phone"]}
        f.addRow("Firma", cb_org)
        f.addRow("Vorname", ed["first_name"])
        f.addRow("Nachname *", ed["last_name"])
        f.addRow("Funktion", ed["function_title"])
        f.addRow("E-Mail", ed["email"])
        f.addRow("Telefon", ed["phone"])
        if data:
            for k, w in ed.items():
                w.setText((data.get(k) or "").strip())
            if data.get("org_id"):
                idx = cb_org.findData(data.get("org_id"))
                if idx >= 0:
                    cb_org.setCurrentIndex(idx)
        b = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        f.addRow(b)
        b.accepted.connect(dlg.accept)
        b.rejected.connect(dlg.reject)
        if dlg.exec_() != QtWidgets.QDialog.Accepted:
            return None
        if not ed["last_name"].text().strip():
            QtWidgets.QMessageBox.warning(self, "Fehlt", "Nachname ist erforderlich.")
            return None
        out = {k: (w.text().strip() or None) for k, w in ed.items()}
        out["last_name"] = ed["last_name"].text().strip()
        out["org_id"] = cb_org.currentData()
        return out

    def _person_new(self):
        d = self._person_dialog()
        if not d:
            return
        try:
            conn = self._db()
            try:
                project_crm.upsert_person(conn, org_id=d.get("org_id"), first_name=d.get("first_name"), last_name=d.get("last_name"), function_title=d.get("function_title"), email=d.get("email"), phone=d.get("phone"))
                conn.commit()
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return
        self.refresh_people()

    def _person_edit(self):
        pid = self._selected_id(self.person_tbl)
        if not pid:
            return
        try:
            conn = self._db()
            try:
                d0 = project_crm.get_person(conn, pid)
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return
        d = self._person_dialog(d0)
        if not d:
            return
        try:
            conn = self._db()
            try:
                project_crm.update_person(conn, pid, org_id=d.get("org_id"), first_name=d.get("first_name"), last_name=d.get("last_name"), function_title=d.get("function_title"), email=d.get("email"), phone=d.get("phone"))
                conn.commit()
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return
        self.refresh_people()

    def _person_delete(self):
        pid = self._selected_id(self.person_tbl)
        if not pid:
            return
        if QtWidgets.QMessageBox.question(self, "Loeschen", "Person %s loeschen?" % pid, QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No) != QtWidgets.QMessageBox.Yes:
            return
        try:
            conn = self._db()
            try:
                project_crm.delete_person(conn, pid)
                conn.commit()
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return
        self.refresh_people()

    def refresh_addresses(self):
        q = (self.addr_search.text() or "").strip().lower()
        typ = (self.addr_type.currentText() or "").strip().upper()
        usage = None if typ == "ALL" else typ
        rows = []
        try:
            conn = self._db()
            try:
                rows0 = project_crm.list_addresses(conn, usage_type=usage, limit=8000)
                for a in rows0:
                    hay = " ".join([a.get("usage_type") or "", a.get("line1") or "", a.get("line2") or "", a.get("postal_code") or "", a.get("locality") or "", a.get("canton") or "", a.get("country_code") or ""]).lower()
                    if q and q not in hay:
                        continue
                    rows.append(a)
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return
        self.addr_tbl.setRowCount(0)
        for a in rows:
            i = self.addr_tbl.rowCount()
            self.addr_tbl.insertRow(i)
            vals = [a.get("id"), a.get("usage_type"), a.get("line1"), a.get("line2"), a.get("postal_code"), a.get("locality"), a.get("canton"), a.get("country_code")]
            for c, v in enumerate(vals):
                self.addr_tbl.setItem(i, c, QtWidgets.QTableWidgetItem("" if v is None else str(v)))

    def _addr_dialog(self, data=None):
        dlg = QtWidgets.QDialog(self)
        dlg.setWindowTitle("Adresse")
        f = QtWidgets.QFormLayout(dlg)
        cb_typ = QtWidgets.QComboBox()
        cb_typ.addItems(["PROJECT", "ORG", "PERSON", "OTHER"])
        ed = {k: QtWidgets.QLineEdit() for k in ["line1", "line2", "postal_code", "locality", "canton", "country_code"]}
        ed["country_code"].setText("CH")
        f.addRow("Typ", cb_typ)
        f.addRow("Adresse", ed["line1"])
        f.addRow("Adress-Zusatz", ed["line2"])
        row = QtWidgets.QHBoxLayout()
        row.addWidget(ed["postal_code"])
        row.addWidget(ed["locality"], 1)
        row.addWidget(ed["canton"])
        f.addRow("PLZ / Ort", row)
        f.addRow("Land", ed["country_code"])
        if data:
            idx = cb_typ.findText((data.get("usage_type") or "").strip().upper())
            if idx >= 0:
                cb_typ.setCurrentIndex(idx)
            for k, w in ed.items():
                w.setText((data.get(k) or "").strip())
        b = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        f.addRow(b)
        b.accepted.connect(dlg.accept)
        b.rejected.connect(dlg.reject)
        if dlg.exec_() != QtWidgets.QDialog.Accepted:
            return None
        out = {k: (w.text().strip() or None) for k, w in ed.items()}
        out["usage_type"] = (cb_typ.currentText() or "").strip() or "PROJECT"
        out["country_code"] = (out.get("country_code") or "CH").upper()[:2]
        return out

    def _addr_new(self):
        d = self._addr_dialog()
        if not d:
            return
        try:
            conn = self._db()
            try:
                project_crm.get_or_create_address(conn, usage_type=d.get("usage_type"), line1=d.get("line1"), line2=d.get("line2"), postal_code=d.get("postal_code"), locality=d.get("locality"), canton=d.get("canton"), country_code=d.get("country_code"))
                conn.commit()
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return
        self.refresh_addresses()

    def _addr_edit(self):
        aid = self._selected_id(self.addr_tbl)
        if not aid:
            return
        try:
            conn = self._db()
            try:
                d0 = project_crm.get_address(conn, aid)
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return
        d = self._addr_dialog(d0)
        if not d:
            return
        try:
            conn = self._db()
            try:
                project_crm.update_address(conn, aid, usage_type=d.get("usage_type"), line1=d.get("line1"), line2=d.get("line2"), postal_code=d.get("postal_code"), locality=d.get("locality"), canton=d.get("canton"), country_code=d.get("country_code"))
                conn.commit()
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return
        self.refresh_addresses()

    def _addr_delete(self):
        aid = self._selected_id(self.addr_tbl)
        if not aid:
            return
        if QtWidgets.QMessageBox.question(self, "Loeschen", "Adresse %s loeschen?" % aid, QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No) != QtWidgets.QMessageBox.Yes:
            return
        try:
            conn = self._db()
            try:
                project_crm.delete_address(conn, aid)
                conn.commit()
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return
        self.refresh_addresses()


def run_crm_master_dialog(parent=None):
    dlg = CRMMasterDialog(parent)
    return dlg.exec_()

