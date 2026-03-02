# -*- coding: utf-8 -*-
"""Popup: Neues Projekt.

- Insert in `project`
- Creates FCStd blob row in `project_file`
- Stores CRM role assignments (Bauherr/Eigentuemer/Architekt/Baumeister)
"""

from PySide2 import QtWidgets, QtCore
from sgk_library import db_settings
from sgk_library import meta
from sgk_library import session_state
from sgk_library.ui import project_crm
import importlib
import os
import tempfile
import hashlib
import re

try:
    import FreeCAD as App
except Exception:
    App = None

try:
    import FreeCADGui as Gui
except Exception:
    Gui = None


ROLE_KEY_TO_CODE = {
    "builder": project_crm.ROLE_CLIENT,
    "owner": project_crm.ROLE_OWNER,
    "architect": project_crm.ROLE_ARCHITECT,
    "contractor": project_crm.ROLE_CONTRACTOR,
}


def _connect_mysql(cfg):
    try:
        import mysql.connector  # type: ignore
        try:
            return mysql.connector.connect(
                host=cfg["host"],
                port=int(cfg["port"]),
                user=cfg["user"],
                password=cfg["password"],
                database=cfg["database"],
                charset=cfg.get("charset", "utf8mb4"),
                autocommit=False,
            )
        except Exception as e:
            raise RuntimeError("DB connection failed (mysql-connector): %s" % e)
    except ImportError:
        pass

    try:
        import pymysql  # type: ignore
        try:
            return pymysql.connect(
                host=cfg["host"],
                port=int(cfg["port"]),
                user=cfg["user"],
                password=cfg["password"],
                db=cfg["database"],
                charset=cfg.get("charset", "utf8mb4"),
                autocommit=False,
            )
        except Exception as e:
            raise RuntimeError("DB connection failed (pymysql): %s" % e)
    except ImportError:
        pass

    raise RuntimeError("No MySQL driver found. Install 'mysql-connector-python' or 'pymysql'.")


def _make_safe_filename(s):
    s = (s or "project").strip()
    s = re.sub(r"[^A-Za-z0-9._-]+", "_", s)
    s = s.strip("._-")
    return s or "project"


def _create_fcstd_bytes(project_name):
    if not App:
        raise RuntimeError("FreeCAD App module not available - cannot create FCStd")

    doc = App.newDocument()
    try:
        doc.Label = project_name
    except Exception:
        pass

    safe = _make_safe_filename(project_name)
    filename = "%s.FCStd" % safe
    mime = "application/vnd.freecad+zip"

    data_bytes = None
    try:
        fn = getattr(doc, "saveToString", None)
        if callable(fn):
            s = fn()
            data_bytes = s if isinstance(s, (bytes, bytearray)) else str(s).encode("utf-8", "ignore")
    except Exception:
        data_bytes = None

    if data_bytes is None:
        tmpdir = tempfile.mkdtemp(prefix="sgk_project_")
        fpath = os.path.join(tmpdir, filename)
        doc.saveAs(fpath)
        with open(fpath, "rb") as f:
            data_bytes = f.read()
        try:
            os.remove(fpath)
        except Exception:
            pass
        try:
            os.rmdir(tmpdir)
        except Exception:
            pass
        try:
            doc.FileName = ""
        except Exception:
            pass

    sha = hashlib.sha256(data_bytes).hexdigest()
    size = len(data_bytes)

    try:
        if Gui:
            Gui.activateDocument(doc.Name)
    except Exception:
        pass

    return doc.Name, filename, data_bytes, sha, size, mime


def _ensure_schema(conn, cfg):
    project_crm.ensure_crm_schema(conn, cfg)


def insert_project(data):
    """Insert project + project_file and CRM role links."""
    importlib.invalidate_caches()
    importlib.reload(db_settings)
    cfg = db_settings.as_dict()

    conn = _connect_mysql(cfg)
    cols = cfg.get("project_cols") or {}
    p_table = cfg.get("project_table", "project")

    pf_cols = cfg.get("project_file_cols") or {}
    pf_table = cfg.get("project_file_table", "project_file")

    _ensure_schema(conn, cfg)

    field_map = {
        "project_no": data.get("project_no"),
        "name": data.get("name"),
        "customer": data.get("customer"),
        "address": data.get("address"),
        "postal_code": data.get("postal_code"),
        "city": data.get("city"),
        "canton": data.get("canton"),
        "country_code": data.get("country_code") or "CH",
        "building_no": data.get("building_no"),
        "parcel_no": data.get("parcel_no"),
        "contact": data.get("contact"),
        "email": data.get("email"),
        "phone": data.get("phone"),
        "currency": data.get("currency") or "CHF",
        "notes": data.get("notes"),
        "description": data.get("description"),
        "status": data.get("status") or "draft",
    }

    p_fields = []
    p_values = []
    for k, v in field_map.items():
        col = cols.get(k, k)
        if k == "name" or (v is not None and str(v).strip() != ""):
            p_fields.append("`%s`" % col)
            p_values.append(v)

    p_sql = "INSERT INTO `%s` (%s) VALUES (%s)" % (
        p_table,
        ", ".join(p_fields),
        ", ".join(["%s"] * len(p_values)),
    )

    try:
        cur = conn.cursor()
        cur.execute(p_sql, tuple(p_values))

        project_id = None
        try:
            project_id = cur.lastrowid
        except Exception:
            pass
        if not project_id:
            cur2 = conn.cursor()
            cur2.execute("SELECT LAST_INSERT_ID()")
            project_id = cur2.fetchone()[0]
        project_id = int(project_id)

        project_name = data.get("name") or ("project_%s" % project_id)
        doc_name, filename, blob, sha, size, mime = _create_fcstd_bytes(project_name)
        data["__doc_name"] = doc_name

        pf_field_map = {
            "project_id": project_id,
            "filename": filename,
            "mime_type": mime,
            "bytes_blob": blob,
            "sha256": sha,
            "size_bytes": int(size),
        }
        pf_fields = ["`%s`" % pf_cols.get(k, k) for k in pf_field_map.keys()]
        pf_sql = "INSERT INTO `%s` (%s) VALUES (%s)" % (
            pf_table,
            ", ".join(pf_fields),
            ", ".join(["%s"] * len(pf_field_map)),
        )

        cur_pf = conn.cursor()
        cur_pf.execute(pf_sql, tuple(pf_field_map.values()))

        file_id = None
        try:
            file_id = cur_pf.lastrowid
        except Exception:
            pass
        if not file_id:
            cur3 = conn.cursor()
            cur3.execute("SELECT LAST_INSERT_ID()")
            file_id = cur3.fetchone()[0]
        file_id = int(file_id) if file_id is not None else None

        project_crm.apply_project_roles_by_org_ids(
            conn,
            project_id=project_id,
            role_org_ids={
                "client": data.get("builder_org_id"),
                "owner": data.get("owner_org_id"),
                "architect": data.get("architect_org_id"),
                "contractor": data.get("contractor_org_id"),
            },
        )

        # fallback if dialog returned plain names only
        project_crm.apply_project_roles(
            conn,
            project_id=project_id,
            role_data={
                "client": data.get("builder"),
                "owner": data.get("owner"),
                "architect": data.get("architect"),
                "contractor": data.get("contractor"),
            },
        )

        # keep project/site address in CRM address master as well
        project_crm.get_or_create_address(
            conn,
            usage_type="PROJECT",
            line1=data.get("address"),
            postal_code=data.get("postal_code"),
            locality=data.get("city"),
            canton=data.get("canton"),
            country_code=data.get("country_code") or "CH",
        )

        conn.commit()
        return project_id, file_id
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        try:
            conn.close()
        except Exception:
            pass


class OrganizationEditDialog(QtWidgets.QDialog):
    def __init__(self, parent=None, title="Firma erfassen"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.resize(560, 520)

        form = QtWidgets.QFormLayout()

        self.edName = QtWidgets.QLineEdit()
        self.edName.setPlaceholderText("Firmenname")
        form.addRow("Firma *", self.edName)

        self.edLine1 = QtWidgets.QLineEdit()
        self.edLine1.setPlaceholderText("Strasse / Hausnummer")
        form.addRow("Adresse", self.edLine1)

        row_plz = QtWidgets.QHBoxLayout()
        self.edPostal = QtWidgets.QLineEdit()
        self.edPostal.setPlaceholderText("PLZ")
        self.edPostal.setMaximumWidth(100)
        self.edCity = QtWidgets.QLineEdit()
        self.edCity.setPlaceholderText("Ort")
        self.edCanton = QtWidgets.QLineEdit()
        self.edCanton.setPlaceholderText("Kanton")
        self.edCanton.setMaximumWidth(80)
        row_plz.addWidget(self.edPostal)
        row_plz.addWidget(self.edCity, 1)
        row_plz.addWidget(self.edCanton)
        form.addRow("PLZ / Ort", row_plz)

        self.edEmail = QtWidgets.QLineEdit()
        form.addRow("E-Mail", self.edEmail)
        self.edPhone = QtWidgets.QLineEdit()
        form.addRow("Telefon", self.edPhone)
        self.edWebsite = QtWidgets.QLineEdit()
        form.addRow("Web", self.edWebsite)

        sep = QtWidgets.QLabel("Verantwortliche Person (optional)")
        sep.setStyleSheet("font-weight: bold;")
        form.addRow(sep)

        row_person = QtWidgets.QHBoxLayout()
        self.edFirst = QtWidgets.QLineEdit()
        self.edFirst.setPlaceholderText("Vorname")
        self.edLast = QtWidgets.QLineEdit()
        self.edLast.setPlaceholderText("Nachname")
        row_person.addWidget(self.edFirst)
        row_person.addWidget(self.edLast)
        form.addRow("Name", row_person)

        self.edFunction = QtWidgets.QLineEdit()
        self.edFunction.setPlaceholderText("Funktion")
        form.addRow("Funktion", self.edFunction)

        self.edPersonEmail = QtWidgets.QLineEdit()
        form.addRow("Person E-Mail", self.edPersonEmail)
        self.edPersonPhone = QtWidgets.QLineEdit()
        form.addRow("Person Telefon", self.edPersonPhone)

        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        btns.accepted.connect(self._ok)
        btns.rejected.connect(self.reject)

        lay = QtWidgets.QVBoxLayout(self)
        lay.addLayout(form)
        lay.addWidget(btns)

    def _ok(self):
        if not self.edName.text().strip():
            QtWidgets.QMessageBox.warning(self, "Fehlt", "Firma ist erforderlich.")
            return
        self.accept()

    def values(self):
        return {
            "name": self.edName.text().strip(),
            "line1": self.edLine1.text().strip() or None,
            "postal_code": self.edPostal.text().strip() or None,
            "locality": self.edCity.text().strip() or None,
            "canton": self.edCanton.text().strip() or None,
            "country_code": "CH",
            "email": self.edEmail.text().strip() or None,
            "phone": self.edPhone.text().strip() or None,
            "website": self.edWebsite.text().strip() or None,
            "person_first_name": self.edFirst.text().strip() or None,
            "person_last_name": self.edLast.text().strip() or None,
            "person_function": self.edFunction.text().strip() or None,
            "person_email": self.edPersonEmail.text().strip() or None,
            "person_phone": self.edPersonPhone.text().strip() or None,
        }


class NewProjectDialog(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Neues Projekt")
        self.setModal(True)
        self.resize(780, 720)

        self._postal_entries = []
        self._city_to_postal = {}
        self._postal_to_city = {}
        self._address_entries = []

        self._role_widgets = {}

        form = QtWidgets.QFormLayout()

        self.edProjectNo = QtWidgets.QLineEdit()
        self.edProjectNo.setPlaceholderText("z.B. 2026-001")
        form.addRow("Projekt-Nr", self.edProjectNo)

        self.edName = QtWidgets.QLineEdit()
        self.edName.setPlaceholderText("Projektname")
        form.addRow("Projektname *", self.edName)

        self._add_role_row(form, "Bauherr", "builder")
        self._add_role_row(form, "Eigentuemer", "owner")
        self._add_role_row(form, "Architekt", "architect")
        self._add_role_row(form, "Baumeister", "contractor")

        self.edCustomer = QtWidgets.QLineEdit()
        form.addRow("Kunde", self.edCustomer)

        addr_row = QtWidgets.QHBoxLayout()
        self.cbProjectAddress = QtWidgets.QComboBox()
        self.cbProjectAddress.setMinimumWidth(300)
        self.cbProjectAddress.currentIndexChanged.connect(self._on_project_address_selected)
        self.btnNewProjectAddress = QtWidgets.QPushButton("Neu Adresse")
        self.btnNewProjectAddress.setMaximumWidth(110)
        self.btnNewProjectAddress.clicked.connect(self._on_new_project_address)
        addr_row.addWidget(self.cbProjectAddress, 1)
        addr_row.addWidget(self.btnNewProjectAddress)
        form.addRow("Adress-Stamm", addr_row)

        self.edAddress = QtWidgets.QLineEdit()
        form.addRow("Projektadresse", self.edAddress)

        plz_city_row = QtWidgets.QHBoxLayout()
        self.edPostalCode = QtWidgets.QLineEdit()
        self.edPostalCode.setPlaceholderText("PLZ")
        self.edPostalCode.setMaximumWidth(100)
        self.edCity = QtWidgets.QLineEdit()
        self.edCity.setPlaceholderText("Ortschaft")
        self.edCanton = QtWidgets.QLineEdit()
        self.edCanton.setPlaceholderText("Kanton")
        self.edCanton.setMaximumWidth(80)
        plz_city_row.addWidget(self.edPostalCode)
        plz_city_row.addWidget(self.edCity, 1)
        plz_city_row.addWidget(self.edCanton)
        form.addRow("PLZ / Ort", plz_city_row)

        build_row = QtWidgets.QHBoxLayout()
        self.edBuildingNo = QtWidgets.QLineEdit()
        self.edBuildingNo.setPlaceholderText("Gebaeude-Nr. (EGID)")
        self.edParcelNo = QtWidgets.QLineEdit()
        self.edParcelNo.setPlaceholderText("Parzelle")
        build_row.addWidget(self.edBuildingNo)
        build_row.addWidget(self.edParcelNo)
        form.addRow("Gebaeude / Parzelle", build_row)

        self.edContact = QtWidgets.QLineEdit()
        form.addRow("Kontakt", self.edContact)

        self.edEmail = QtWidgets.QLineEdit()
        form.addRow("E-Mail", self.edEmail)

        self.edPhone = QtWidgets.QLineEdit()
        form.addRow("Telefon", self.edPhone)

        self.cbCurrency = QtWidgets.QComboBox()
        self.cbCurrency.setEditable(True)
        self.cbCurrency.addItems(["CHF", "EUR", "USD", "GBP"])
        self.cbCurrency.setCurrentText("CHF")
        self.cbCurrency.setMaximumWidth(120)
        form.addRow("Waehrung", self.cbCurrency)

        self.cbStatus = QtWidgets.QComboBox()
        self.cbStatus.addItems(["draft", "open", "closed"])
        self.cbStatus.setCurrentText("draft")
        form.addRow("Status", self.cbStatus)

        self.edDesc = QtWidgets.QPlainTextEdit()
        self.edDesc.setPlaceholderText("Beschreibung")
        self.edDesc.setMinimumHeight(90)
        form.addRow("Beschreibung", self.edDesc)

        self.edNotes = QtWidgets.QPlainTextEdit()
        self.edNotes.setPlaceholderText("Notizen")
        self.edNotes.setMinimumHeight(90)
        form.addRow("Notizen", self.edNotes)

        btns = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel
        )
        btns.accepted.connect(self._ok)
        btns.rejected.connect(self.reject)

        lay = QtWidgets.QVBoxLayout(self)
        lay.addLayout(form)
        lay.addWidget(btns)

        self._setup_postal_completers()
        self._load_address_options()
        self._load_organization_options()

    def _db_conn(self):
        importlib.invalidate_caches()
        importlib.reload(db_settings)
        cfg = db_settings.as_dict()
        conn = _connect_mysql(cfg)
        _ensure_schema(conn, cfg)
        return conn

    def _add_role_row(self, form, label, role_key):
        row = QtWidgets.QHBoxLayout()
        cb = QtWidgets.QComboBox()
        cb.setMinimumWidth(300)
        btn_new = QtWidgets.QPushButton("Neu erfassen")
        btn_new.setMaximumWidth(120)
        btn_new.clicked.connect(lambda _=False, rk=role_key: self._on_new_org_for_role(rk))
        row.addWidget(cb, 1)
        row.addWidget(btn_new)
        form.addRow(label, row)

        self._role_widgets[role_key] = {
            "combo": cb,
            "new_btn": btn_new,
            "role_code": ROLE_KEY_TO_CODE[role_key],
        }

    def _load_organization_options(self):
        selected = {}
        for key, w in self._role_widgets.items():
            cb = w["combo"]
            selected[key] = {
                "id": cb.currentData(),
                "text": cb.currentText(),
            }

        try:
            conn = self._db_conn()
            try:
                for key, w in self._role_widgets.items():
                    role_code = w["role_code"]
                    orgs = project_crm.list_organizations(conn, role_code=role_code, limit=2000)
                    cb = w["combo"]
                    cb.blockSignals(True)
                    cb.clear()
                    cb.addItem("", None)
                    for o in orgs:
                        cb.addItem(o.get("name") or "", o.get("id"))
                    self._restore_combo_selection(cb, selected[key].get("id"), selected[key].get("text"))
                    cb.blockSignals(False)
            finally:
                conn.close()
        except Exception:
            # Keep combos empty if DB is not available in UI bootstrap.
            pass

    def _load_address_options(self):
        selected_id = self.cbProjectAddress.currentData()
        selected_text = self.cbProjectAddress.currentText()
        try:
            conn = self._db_conn()
            try:
                entries = project_crm.list_addresses(conn, usage_type="PROJECT", limit=5000)
            finally:
                conn.close()
        except Exception:
            entries = []

        self._address_entries = entries or []
        self.cbProjectAddress.blockSignals(True)
        self.cbProjectAddress.clear()
        self.cbProjectAddress.addItem("", None)
        for e in self._address_entries:
            self.cbProjectAddress.addItem(e.get("label") or "", e.get("id"))
        self._restore_combo_selection(self.cbProjectAddress, selected_id, selected_text)
        self.cbProjectAddress.blockSignals(False)

    def _on_project_address_selected(self):
        addr_id = self.cbProjectAddress.currentData()
        if not addr_id:
            return
        entry = None
        for e in self._address_entries:
            if e.get("id") == addr_id:
                entry = e
                break
        if not entry:
            return
        if not self.edAddress.text().strip():
            self.edAddress.setText(entry.get("line1") or "")
        if not self.edPostalCode.text().strip():
            self.edPostalCode.setText(entry.get("postal_code") or "")
        if not self.edCity.text().strip():
            self.edCity.setText(entry.get("locality") or "")
        if not self.edCanton.text().strip():
            self.edCanton.setText(entry.get("canton") or "")

    def _on_new_project_address(self):
        dlg = QtWidgets.QDialog(self)
        dlg.setWindowTitle("Projektadresse erfassen")
        dlg.setModal(True)
        form = QtWidgets.QFormLayout(dlg)

        ed_line1 = QtWidgets.QLineEdit()
        ed_line1.setPlaceholderText("Strasse / Hausnummer")
        form.addRow("Adresse", ed_line1)
        ed_plz = QtWidgets.QLineEdit()
        ed_city = QtWidgets.QLineEdit()
        row = QtWidgets.QHBoxLayout()
        row.addWidget(ed_plz)
        row.addWidget(ed_city)
        form.addRow("PLZ / Ort", row)
        ed_canton = QtWidgets.QLineEdit()
        form.addRow("Kanton", ed_canton)

        btns = QtWidgets.QDialogButtonBox(QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel)
        form.addRow(btns)
        btns.accepted.connect(dlg.accept)
        btns.rejected.connect(dlg.reject)

        if dlg.exec_() != QtWidgets.QDialog.Accepted:
            return

        try:
            conn = self._db_conn()
            try:
                addr_id = project_crm.get_or_create_address(
                    conn,
                    usage_type="PROJECT",
                    line1=ed_line1.text().strip() or None,
                    postal_code=ed_plz.text().strip() or None,
                    locality=ed_city.text().strip() or None,
                    canton=ed_canton.text().strip() or None,
                    country_code="CH",
                )
                conn.commit()
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Adress-Stamm", str(e))
            return

        self._load_address_options()
        idx = self.cbProjectAddress.findData(addr_id)
        if idx >= 0:
            self.cbProjectAddress.setCurrentIndex(idx)
        self.edAddress.setText(ed_line1.text().strip())
        self.edPostalCode.setText(ed_plz.text().strip())
        self.edCity.setText(ed_city.text().strip())
        self.edCanton.setText(ed_canton.text().strip())

    @staticmethod
    def _restore_combo_selection(combo, selected_id, selected_text):
        if selected_id:
            idx = combo.findData(selected_id)
            if idx >= 0:
                combo.setCurrentIndex(idx)
                return
        if selected_text:
            idx = combo.findText(selected_text)
            if idx >= 0:
                combo.setCurrentIndex(idx)
                return
        combo.setCurrentIndex(0)

    def _on_new_org_for_role(self, role_key):
        dlg = OrganizationEditDialog(self, title="Firma erfassen (%s)" % role_key)
        if dlg.exec_() != QtWidgets.QDialog.Accepted:
            return
        d = dlg.values()

        try:
            conn = self._db_conn()
            try:
                org_id = project_crm.upsert_organization_with_address(
                    conn,
                    d.get("name"),
                    line1=d.get("line1"),
                    postal_code=d.get("postal_code"),
                    locality=d.get("locality"),
                    canton=d.get("canton"),
                    country_code=d.get("country_code") or "CH",
                    email=d.get("email"),
                    phone=d.get("phone"),
                    website=d.get("website"),
                )
                if d.get("person_last_name"):
                    project_crm.upsert_person(
                        conn,
                        org_id=org_id,
                        first_name=d.get("person_first_name"),
                        last_name=d.get("person_last_name"),
                        function_title=d.get("person_function"),
                        email=d.get("person_email"),
                        phone=d.get("person_phone"),
                    )
                conn.commit()
            finally:
                conn.close()
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "CRM", str(e))
            return

        self._load_organization_options()
        cb = self._role_widgets[role_key]["combo"]
        idx = cb.findData(org_id)
        if idx >= 0:
            cb.setCurrentIndex(idx)

    def _setup_postal_completers(self):
        try:
            conn = self._db_conn()
            try:
                entries = project_crm.list_postal_entries(conn, limit=50000)
            finally:
                conn.close()
        except Exception:
            entries = []

        self._postal_entries = entries or []
        if not self._postal_entries:
            return

        postal_labels = []
        city_labels = []
        city_to_postal = {}
        postal_to_city = {}
        for e in self._postal_entries:
            plz = (e.get("postal_code") or "").strip()
            city = (e.get("locality") or "").strip()
            canton = (e.get("canton") or "").strip()
            if not plz or not city:
                continue
            postal_labels.append(("%s %s (%s)" % (plz, city, canton)) if canton else ("%s %s" % (plz, city)))
            city_labels.append("%s (%s)" % (city, plz))
            city_to_postal.setdefault(city.lower(), set()).add((plz, canton))
            postal_to_city.setdefault(plz, set()).add((city, canton))

        self._city_to_postal = city_to_postal
        self._postal_to_city = postal_to_city

        cm_plz = QtWidgets.QCompleter(sorted(set(postal_labels)), self)
        cm_plz.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
        cm_plz.setFilterMode(QtCore.Qt.MatchContains)
        self.edPostalCode.setCompleter(cm_plz)

        cm_city = QtWidgets.QCompleter(sorted(set(city_labels)), self)
        cm_city.setCaseSensitivity(QtCore.Qt.CaseInsensitive)
        cm_city.setFilterMode(QtCore.Qt.MatchContains)
        self.edCity.setCompleter(cm_city)

        self.edPostalCode.editingFinished.connect(self._autofill_city_for_postal)
        self.edCity.editingFinished.connect(self._autofill_postal_for_city)

    def _autofill_city_for_postal(self):
        raw = (self.edPostalCode.text() or "").strip()
        plz = raw.split(" ", 1)[0]
        if not plz:
            return
        matches = list(self._postal_to_city.get(plz, []))
        if len(matches) == 1:
            city, canton = matches[0]
            if not self.edCity.text().strip():
                self.edCity.setText(city)
            if canton and not self.edCanton.text().strip():
                self.edCanton.setText(canton)

    def _autofill_postal_for_city(self):
        city = (self.edCity.text() or "").strip()
        if "(" in city and city.endswith(")"):
            city = city.split("(", 1)[0].strip()
        if not city:
            return
        matches = list(self._city_to_postal.get(city.lower(), []))
        if len(matches) == 1:
            plz, canton = matches[0]
            if not self.edPostalCode.text().strip():
                self.edPostalCode.setText(plz)
            if canton and not self.edCanton.text().strip():
                self.edCanton.setText(canton)

    def _ok(self):
        if not self.edName.text().strip():
            QtWidgets.QMessageBox.warning(self, "Fehlt", "Projektname ist erforderlich.")
            return
        self.accept()

    def _set_role_combo(self, role_key, org_id=None, org_name=None):
        cb = self._role_widgets[role_key]["combo"]
        if org_id:
            idx = cb.findData(org_id)
            if idx >= 0:
                cb.setCurrentIndex(idx)
                return
        if org_name:
            idx = cb.findText(org_name)
            if idx >= 0:
                cb.setCurrentIndex(idx)
                return

    def set_values(self, data):
        data = data or {}
        self.edProjectNo.setText((data.get("project_no") or "").strip())
        self.edName.setText((data.get("name") or "").strip())

        self._set_role_combo("builder", data.get("builder_org_id"), data.get("builder"))
        self._set_role_combo("owner", data.get("owner_org_id"), data.get("owner"))
        self._set_role_combo("architect", data.get("architect_org_id"), data.get("architect"))
        self._set_role_combo("contractor", data.get("contractor_org_id"), data.get("contractor"))

        self.edCustomer.setText((data.get("customer") or "").strip())
        self.edAddress.setText((data.get("address") or "").strip())
        self.edPostalCode.setText((data.get("postal_code") or "").strip())
        self.edCity.setText((data.get("city") or "").strip())
        self.edCanton.setText((data.get("canton") or "").strip())
        # best effort select address from address master
        address_text = (data.get("address") or "").strip().lower()
        postal_code = (data.get("postal_code") or "").strip()
        city = (data.get("city") or "").strip().lower()
        if address_text or postal_code or city:
            for idx in range(self.cbProjectAddress.count()):
                aid = self.cbProjectAddress.itemData(idx)
                if not aid:
                    continue
                entry = next((e for e in self._address_entries if e.get("id") == aid), None)
                if not entry:
                    continue
                ok = True
                if address_text and (entry.get("line1") or "").strip().lower() != address_text:
                    ok = False
                if ok and postal_code and (entry.get("postal_code") or "").strip() != postal_code:
                    ok = False
                if ok and city and (entry.get("locality") or "").strip().lower() != city:
                    ok = False
                if ok:
                    self.cbProjectAddress.setCurrentIndex(idx)
                    break
        self.edBuildingNo.setText((data.get("building_no") or "").strip())
        self.edParcelNo.setText((data.get("parcel_no") or "").strip())
        self.edContact.setText((data.get("contact") or "").strip())
        self.edEmail.setText((data.get("email") or "").strip())
        self.edPhone.setText((data.get("phone") or "").strip())
        try:
            self.cbCurrency.setCurrentText((data.get("currency") or "CHF").strip() or "CHF")
        except Exception:
            pass
        try:
            self.cbStatus.setCurrentText((data.get("status") or "draft").strip() or "draft")
        except Exception:
            pass
        self.edDesc.setPlainText((data.get("description") or "").strip())
        self.edNotes.setPlainText((data.get("notes") or "").strip())

    def _get_role_org(self, role_key):
        cb = self._role_widgets[role_key]["combo"]
        org_id = cb.currentData()
        name = cb.currentText().strip() or None
        return org_id, name

    def values(self):
        builder_id, builder_name = self._get_role_org("builder")
        owner_id, owner_name = self._get_role_org("owner")
        architect_id, architect_name = self._get_role_org("architect")
        contractor_id, contractor_name = self._get_role_org("contractor")

        return {
            "project_no": self.edProjectNo.text().strip() or None,
            "name": self.edName.text().strip(),
            "builder_org_id": builder_id,
            "owner_org_id": owner_id,
            "architect_org_id": architect_id,
            "contractor_org_id": contractor_id,
            "builder": builder_name,
            "owner": owner_name,
            "architect": architect_name,
            "contractor": contractor_name,
            "customer": self.edCustomer.text().strip() or None,
            "project_address_id": self.cbProjectAddress.currentData(),
            "address": self.edAddress.text().strip() or None,
            "postal_code": self.edPostalCode.text().strip() or None,
            "city": self.edCity.text().strip() or None,
            "canton": self.edCanton.text().strip() or None,
            "country_code": "CH",
            "building_no": self.edBuildingNo.text().strip() or None,
            "parcel_no": self.edParcelNo.text().strip() or None,
            "contact": self.edContact.text().strip() or None,
            "email": self.edEmail.text().strip() or None,
            "phone": self.edPhone.text().strip() or None,
            "currency": (self.cbCurrency.currentText() or "").strip() or "CHF",
            "status": (self.cbStatus.currentText() or "").strip() or "draft",
            "description": self.edDesc.toPlainText().strip() or None,
            "notes": self.edNotes.toPlainText().strip() or None,
        }


def run_new_project_popup(parent=None):
    dlg = NewProjectDialog(parent)
    if dlg.exec_() != QtWidgets.QDialog.Accepted:
        return None
    data = dlg.values()

    project_id, file_id = insert_project(data)
    data["project_id"] = project_id
    data["project_file_id"] = file_id

    try:
        if App and data.get("__doc_name"):
            doc = App.getDocument(data.get("__doc_name"))
            if doc:
                meta.set_project_link(doc, project_id, file_id)
                try:
                    session_state.register_doc(doc.Name, project_id, file_id)
                except Exception:
                    pass
                try:
                    doc.FileName = ""
                except Exception:
                    pass
                try:
                    doc.Modified = False
                except Exception:
                    pass
                try:
                    from sgk_library.elektro.ui.elplaner_main import refresh_elplaner_rules
                    refresh_elplaner_rules(doc)
                except Exception:
                    pass
    except Exception:
        pass

    return project_id, data
