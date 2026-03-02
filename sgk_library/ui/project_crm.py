# -*- coding: utf-8 -*-
"""Project CRM helper: schema bootstrap + role/address/postal helpers."""

from __future__ import annotations

import re


CRM_TABLE_ADDRESS = "sgk_crm_address"
CRM_TABLE_PERSON = "sgk_crm_person"
CRM_TABLE_ORG = "sgk_crm_organization"
CRM_TABLE_PROJECT_ROLE = "sgk_crm_project_role"
CRM_TABLE_POSTAL = "sgk_ref_ch_postal"

ROLE_CLIENT = "CLIENT"
ROLE_OWNER = "OWNER"
ROLE_ARCHITECT = "ARCHITECT"
ROLE_CONTRACTOR = "CONTRACTOR"

ROLE_CODES = [ROLE_CLIENT, ROLE_OWNER, ROLE_ARCHITECT, ROLE_CONTRACTOR]


def _clean(v):
    if v is None:
        return None
    if isinstance(v, str):
        t = v.strip()
        return t or None
    return v


def _clean_country(v):
    cc = (v or "CH").strip().upper()
    if not cc:
        cc = "CH"
    return cc[:2]


def _column_exists(cur, database, table_name, column_name):
    cur.execute(
        """
        SELECT 1
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s AND COLUMN_NAME=%s
        LIMIT 1
        """,
        (database, table_name, column_name),
    )
    return cur.fetchone() is not None


def _maybe_add_column(cur, database, table_name, column_name, column_sql):
    if _column_exists(cur, database, table_name, column_name):
        return False
    cur.execute(f"ALTER TABLE `{table_name}` ADD COLUMN `{column_name}` {column_sql}")
    return True


def ensure_crm_schema(conn, cfg):
    """Create CRM/reference tables and add project extra columns if missing."""
    database = cfg.get("database")
    p_table = cfg.get("project_table", "project")
    p_cols = cfg.get("project_cols") or {}
    col_building_no = p_cols.get("building_no", "building_no")
    col_parcel_no = p_cols.get("parcel_no", "parcel_no")
    col_postal_code = p_cols.get("postal_code", "postal_code")
    col_city = p_cols.get("city", "city")
    col_canton = p_cols.get("canton", "canton")
    col_country = p_cols.get("country_code", "country_code")

    cur = conn.cursor()
    try:
        cur.execute(
            f"""
            CREATE TABLE IF NOT EXISTS `{CRM_TABLE_ADDRESS}` (
                id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                line1 VARCHAR(255) NULL,
                line2 VARCHAR(255) NULL,
                postal_code VARCHAR(16) NULL,
                locality VARCHAR(128) NULL,
                canton VARCHAR(16) NULL,
                country_code VARCHAR(2) NOT NULL DEFAULT 'CH',
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                KEY idx_addr_postal_locality (postal_code, locality),
                KEY idx_addr_locality (locality)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
        cur.execute(
            f"""
            CREATE TABLE IF NOT EXISTS `{CRM_TABLE_ORG}` (
                id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                name VARCHAR(191) NOT NULL,
                address_id BIGINT UNSIGNED NULL,
                email VARCHAR(255) NULL,
                phone VARCHAR(64) NULL,
                website VARCHAR(255) NULL,
                note TEXT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                UNIQUE KEY uq_org_name (name),
                KEY idx_org_address (address_id),
                CONSTRAINT fk_org_address FOREIGN KEY (address_id)
                    REFERENCES `{CRM_TABLE_ADDRESS}`(id) ON DELETE SET NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
        cur.execute(
            f"""
            CREATE TABLE IF NOT EXISTS `{CRM_TABLE_PERSON}` (
                id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                first_name VARCHAR(128) NULL,
                last_name VARCHAR(128) NOT NULL,
                address_id BIGINT UNSIGNED NULL,
                org_id BIGINT UNSIGNED NULL,
                email VARCHAR(255) NULL,
                phone VARCHAR(64) NULL,
                note TEXT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                KEY idx_person_last_name (last_name),
                KEY idx_person_address (address_id),
                KEY idx_person_org (org_id),
                CONSTRAINT fk_person_address FOREIGN KEY (address_id)
                    REFERENCES `{CRM_TABLE_ADDRESS}`(id) ON DELETE SET NULL,
                CONSTRAINT fk_person_org FOREIGN KEY (org_id)
                    REFERENCES `{CRM_TABLE_ORG}`(id) ON DELETE SET NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
        cur.execute(
            f"""
            CREATE TABLE IF NOT EXISTS `{CRM_TABLE_PROJECT_ROLE}` (
                id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                project_id BIGINT UNSIGNED NOT NULL,
                role_code VARCHAR(32) NOT NULL,
                organization_id BIGINT UNSIGNED NULL,
                person_id BIGINT UNSIGNED NULL,
                address_id BIGINT UNSIGNED NULL,
                note TEXT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                UNIQUE KEY uq_project_role (project_id, role_code),
                KEY idx_prj_role_project (project_id),
                KEY idx_prj_role_org (organization_id),
                KEY idx_prj_role_person (person_id),
                KEY idx_prj_role_address (address_id),
                CONSTRAINT fk_prj_role_org FOREIGN KEY (organization_id)
                    REFERENCES `{CRM_TABLE_ORG}`(id) ON DELETE SET NULL,
                CONSTRAINT fk_prj_role_person FOREIGN KEY (person_id)
                    REFERENCES `{CRM_TABLE_PERSON}`(id) ON DELETE SET NULL,
                CONSTRAINT fk_prj_role_address FOREIGN KEY (address_id)
                    REFERENCES `{CRM_TABLE_ADDRESS}`(id) ON DELETE SET NULL
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
        cur.execute(
            f"""
            CREATE TABLE IF NOT EXISTS `{CRM_TABLE_POSTAL}` (
                id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
                postal_code VARCHAR(16) NOT NULL,
                locality VARCHAR(128) NOT NULL,
                canton VARCHAR(16) NULL,
                country_code VARCHAR(2) NOT NULL DEFAULT 'CH',
                bfs_number INT NULL,
                latitude DECIMAL(10,7) NULL,
                longitude DECIMAL(10,7) NULL,
                source VARCHAR(64) NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                PRIMARY KEY (id),
                UNIQUE KEY uq_postal_locality_country (postal_code, locality, country_code),
                KEY idx_postal_code (postal_code),
                KEY idx_locality (locality)
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )

        _maybe_add_column(cur, database, p_table, col_building_no, "VARCHAR(64) NULL")
        _maybe_add_column(cur, database, p_table, col_parcel_no, "VARCHAR(128) NULL")
        _maybe_add_column(cur, database, p_table, col_postal_code, "VARCHAR(16) NULL")
        _maybe_add_column(cur, database, p_table, col_city, "VARCHAR(128) NULL")
        _maybe_add_column(cur, database, p_table, col_canton, "VARCHAR(16) NULL")
        _maybe_add_column(cur, database, p_table, col_country, "VARCHAR(2) NULL DEFAULT 'CH'")
        _maybe_add_column(cur, database, CRM_TABLE_ADDRESS, "usage_type", "VARCHAR(32) NULL")
        _maybe_add_column(cur, database, CRM_TABLE_PERSON, "function_title", "VARCHAR(128) NULL")
    finally:
        try:
            cur.close()
        except Exception:
            pass


def get_or_create_address(
    conn,
    line1=None,
    line2=None,
    postal_code=None,
    locality=None,
    canton=None,
    country_code="CH",
    usage_type=None,
):
    line1 = _clean(line1)
    line2 = _clean(line2)
    postal_code = _clean(postal_code)
    locality = _clean(locality)
    canton = _clean(canton)
    country_code = _clean_country(country_code)

    if not any([line1, line2, postal_code, locality, canton]):
        return None

    cur = conn.cursor()
    try:
        cur.execute(
            f"""
            SELECT id
            FROM `{CRM_TABLE_ADDRESS}`
            WHERE COALESCE(line1,'')=%s
              AND COALESCE(line2,'')=%s
              AND COALESCE(postal_code,'')=%s
              AND COALESCE(locality,'')=%s
              AND COALESCE(canton,'')=%s
              AND COALESCE(country_code,'')=%s
            LIMIT 1
            """,
            (line1 or "", line2 or "", postal_code or "", locality or "", canton or "", country_code or ""),
        )
        row = cur.fetchone()
        if row:
            addr_id = int(row[0])
            if usage_type:
                cur.execute(
                    f"""
                    UPDATE `{CRM_TABLE_ADDRESS}`
                    SET usage_type=COALESCE(%s, usage_type), updated_at=CURRENT_TIMESTAMP
                    WHERE id=%s
                    """,
                    (_clean(usage_type), addr_id),
                )
            return addr_id

        cur.execute(
            f"""
            INSERT INTO `{CRM_TABLE_ADDRESS}` (usage_type, line1, line2, postal_code, locality, canton, country_code)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (_clean(usage_type), line1, line2, postal_code, locality, canton, country_code),
        )
        try:
            return int(cur.lastrowid)
        except Exception:
            cur.execute("SELECT LAST_INSERT_ID()")
            row2 = cur.fetchone()
            return int(row2[0]) if row2 else None
    finally:
        try:
            cur.close()
        except Exception:
            pass


def _normalize_org_name(name):
    return re.sub(r"\s+", " ", (name or "").strip())


def get_or_create_organization(conn, name, address_id=None, email=None, phone=None):
    name = _normalize_org_name(name)
    if not name:
        return None

    cur = conn.cursor()
    try:
        cur.execute(f"SELECT id FROM `{CRM_TABLE_ORG}` WHERE name=%s LIMIT 1", (name,))
        row = cur.fetchone()
        if row:
            org_id = int(row[0])
            cur.execute(
                f"""
                UPDATE `{CRM_TABLE_ORG}`
                SET address_id=COALESCE(%s, address_id),
                    email=COALESCE(%s, email),
                    phone=COALESCE(%s, phone),
                    updated_at=CURRENT_TIMESTAMP
                WHERE id=%s
                """,
                (_clean(address_id), _clean(email), _clean(phone), org_id),
            )
            return org_id

        cur.execute(
            f"""
            INSERT INTO `{CRM_TABLE_ORG}` (name, address_id, email, phone)
            VALUES (%s, %s, %s, %s)
            """,
            (name, address_id, _clean(email), _clean(phone)),
        )
        try:
            return int(cur.lastrowid)
        except Exception:
            cur.execute("SELECT LAST_INSERT_ID()")
            row2 = cur.fetchone()
            return int(row2[0]) if row2 else None
    finally:
        try:
            cur.close()
        except Exception:
            pass


def set_project_role_organization(conn, project_id, role_code, organization_name, address_id=None):
    role = (role_code or "").strip().upper()
    if role not in ROLE_CODES:
        return

    cur = conn.cursor()
    try:
        org_name = _normalize_org_name(organization_name)
        if not org_name:
            cur.execute(
                f"DELETE FROM `{CRM_TABLE_PROJECT_ROLE}` WHERE project_id=%s AND role_code=%s",
                (int(project_id), role),
            )
            return

        org_id = get_or_create_organization(conn, org_name, address_id=address_id)
        cur.execute(
            f"""
            INSERT INTO `{CRM_TABLE_PROJECT_ROLE}` (project_id, role_code, organization_id, person_id, address_id, note)
            VALUES (%s, %s, %s, NULL, %s, NULL)
            ON DUPLICATE KEY UPDATE
                organization_id=VALUES(organization_id),
                person_id=NULL,
                address_id=VALUES(address_id),
                updated_at=CURRENT_TIMESTAMP
            """,
            (int(project_id), role, org_id, address_id),
        )
    finally:
        try:
            cur.close()
        except Exception:
            pass


def get_project_role_names(conn, project_id):
    out = {}
    cur = conn.cursor()
    try:
        cur.execute(
            f"""
            SELECT pr.role_code, o.name
            FROM `{CRM_TABLE_PROJECT_ROLE}` pr
            LEFT JOIN `{CRM_TABLE_ORG}` o ON o.id = pr.organization_id
            WHERE pr.project_id=%s
            """,
            (int(project_id),),
        )
        for role_code, org_name in cur.fetchall() or []:
            if role_code:
                out[str(role_code).upper()] = org_name or ""
    finally:
        try:
            cur.close()
        except Exception:
            pass
    return out


def apply_project_roles(conn, project_id, role_data, address_id=None):
    role_data = role_data or {}
    set_project_role_organization(conn, project_id, ROLE_CLIENT, role_data.get("client"), address_id=address_id)
    set_project_role_organization(conn, project_id, ROLE_OWNER, role_data.get("owner"), address_id=address_id)
    set_project_role_organization(conn, project_id, ROLE_ARCHITECT, role_data.get("architect"), address_id=address_id)
    set_project_role_organization(conn, project_id, ROLE_CONTRACTOR, role_data.get("contractor"), address_id=address_id)


def set_project_role_organization_id(conn, project_id, role_code, organization_id):
    role = (role_code or "").strip().upper()
    if role not in ROLE_CODES:
        return

    cur = conn.cursor()
    try:
        if not organization_id:
            cur.execute(
                f"DELETE FROM `{CRM_TABLE_PROJECT_ROLE}` WHERE project_id=%s AND role_code=%s",
                (int(project_id), role),
            )
            return
        cur.execute(
            f"""
            INSERT INTO `{CRM_TABLE_PROJECT_ROLE}` (project_id, role_code, organization_id, person_id, address_id, note)
            VALUES (%s, %s, %s, NULL, NULL, NULL)
            ON DUPLICATE KEY UPDATE
                organization_id=VALUES(organization_id),
                updated_at=CURRENT_TIMESTAMP
            """,
            (int(project_id), role, int(organization_id)),
        )
    finally:
        try:
            cur.close()
        except Exception:
            pass


def apply_project_roles_by_org_ids(conn, project_id, role_org_ids):
    role_org_ids = role_org_ids or {}
    set_project_role_organization_id(conn, project_id, ROLE_CLIENT, role_org_ids.get("client"))
    set_project_role_organization_id(conn, project_id, ROLE_OWNER, role_org_ids.get("owner"))
    set_project_role_organization_id(conn, project_id, ROLE_ARCHITECT, role_org_ids.get("architect"))
    set_project_role_organization_id(conn, project_id, ROLE_CONTRACTOR, role_org_ids.get("contractor"))


def get_project_role_org_ids(conn, project_id):
    out = {}
    cur = conn.cursor()
    try:
        cur.execute(
            f"""
            SELECT role_code, organization_id
            FROM `{CRM_TABLE_PROJECT_ROLE}`
            WHERE project_id=%s
            """,
            (int(project_id),),
        )
        for role_code, org_id in cur.fetchall() or []:
            if role_code:
                out[str(role_code).upper()] = int(org_id) if org_id else None
    finally:
        try:
            cur.close()
        except Exception:
            pass
    return out


def list_organizations(conn, role_code=None, limit=1000):
    role = (role_code or "").strip().upper()
    cur = conn.cursor()
    try:
        if role in ROLE_CODES:
            cur.execute(
                f"""
                SELECT
                    o.id,
                    o.name,
                    MAX(CASE WHEN pr.role_code=%s THEN 1 ELSE 0 END) AS role_hit,
                    COUNT(pr.id) AS use_count
                FROM `{CRM_TABLE_ORG}` o
                LEFT JOIN `{CRM_TABLE_PROJECT_ROLE}` pr ON pr.organization_id = o.id
                GROUP BY o.id, o.name
                ORDER BY role_hit DESC, use_count DESC, o.name ASC
                LIMIT %s
                """,
                (role, int(limit)),
            )
        else:
            cur.execute(
                f"""
                SELECT o.id, o.name, 0 AS role_hit, 0 AS use_count
                FROM `{CRM_TABLE_ORG}` o
                ORDER BY o.name ASC
                LIMIT %s
                """,
                (int(limit),),
            )
        rows = cur.fetchall() or []
        out = []
        for r in rows:
            out.append(
                {
                    "id": int(r[0]),
                    "name": (r[1] or "").strip(),
                    "role_hit": int(r[2] or 0),
                    "use_count": int(r[3] or 0),
                }
            )
        return out
    finally:
        try:
            cur.close()
        except Exception:
            pass


def get_organization(conn, org_id):
    if not org_id:
        return None
    cur = conn.cursor()
    try:
        cur.execute(
            f"""
            SELECT
                o.id, o.name, o.email, o.phone, o.website,
                a.line1, a.line2, a.postal_code, a.locality, a.canton, a.country_code
            FROM `{CRM_TABLE_ORG}` o
            LEFT JOIN `{CRM_TABLE_ADDRESS}` a ON a.id = o.address_id
            WHERE o.id=%s
            LIMIT 1
            """,
            (int(org_id),),
        )
        row = cur.fetchone()
        if not row:
            return None
        return {
            "id": int(row[0]),
            "name": row[1] or "",
            "email": row[2] or "",
            "phone": row[3] or "",
            "website": row[4] or "",
            "line1": row[5] or "",
            "line2": row[6] or "",
            "postal_code": row[7] or "",
            "locality": row[8] or "",
            "canton": row[9] or "",
            "country_code": row[10] or "CH",
        }
    finally:
        try:
            cur.close()
        except Exception:
            pass


def update_organization(
    conn,
    org_id,
    *,
    name=None,
    line1=None,
    line2=None,
    postal_code=None,
    locality=None,
    canton=None,
    country_code="CH",
    email=None,
    phone=None,
    website=None,
):
    if not org_id:
        return False
    address_id = get_or_create_address(
        conn,
        usage_type="ORG",
        line1=line1,
        line2=line2,
        postal_code=postal_code,
        locality=locality,
        canton=canton,
        country_code=country_code,
    )
    cur = conn.cursor()
    try:
        cur.execute(
            f"""
            UPDATE `{CRM_TABLE_ORG}`
            SET name=COALESCE(%s, name),
                address_id=COALESCE(%s, address_id),
                email=COALESCE(%s, email),
                phone=COALESCE(%s, phone),
                website=COALESCE(%s, website),
                updated_at=CURRENT_TIMESTAMP
            WHERE id=%s
            """,
            (
                _clean(name),
                address_id,
                _clean(email),
                _clean(phone),
                _clean(website),
                int(org_id),
            ),
        )
        return cur.rowcount >= 0
    finally:
        try:
            cur.close()
        except Exception:
            pass


def delete_organization(conn, org_id):
    if not org_id:
        return False
    cur = conn.cursor()
    try:
        cur.execute(f"DELETE FROM `{CRM_TABLE_ORG}` WHERE id=%s", (int(org_id),))
        return cur.rowcount > 0
    finally:
        try:
            cur.close()
        except Exception:
            pass


def upsert_organization_with_address(
    conn,
    name,
    *,
    line1=None,
    line2=None,
    postal_code=None,
    locality=None,
    canton=None,
    country_code="CH",
    email=None,
    phone=None,
    website=None,
):
    address_id = get_or_create_address(
        conn,
        usage_type="ORG",
        line1=line1,
        line2=line2,
        postal_code=postal_code,
        locality=locality,
        canton=canton,
        country_code=country_code,
    )
    org_id = get_or_create_organization(conn, name, address_id=address_id, email=email, phone=phone)
    if not org_id:
        return None
    cur = conn.cursor()
    try:
        cur.execute(
            f"""
            UPDATE `{CRM_TABLE_ORG}`
            SET address_id=COALESCE(%s, address_id),
                email=COALESCE(%s, email),
                phone=COALESCE(%s, phone),
                website=COALESCE(%s, website),
                updated_at=CURRENT_TIMESTAMP
            WHERE id=%s
            """,
            (
                address_id,
                _clean(email),
                _clean(phone),
                _clean(website),
                int(org_id),
            ),
        )
    finally:
        try:
            cur.close()
        except Exception:
            pass
    return int(org_id)


def list_addresses(conn, usage_type=None, limit=2000):
    cur = conn.cursor()
    try:
        if usage_type:
            cur.execute(
                f"""
                SELECT id, usage_type, line1, line2, postal_code, locality, canton, country_code
                FROM `{CRM_TABLE_ADDRESS}`
                WHERE usage_type=%s
                ORDER BY locality ASC, line1 ASC
                LIMIT %s
                """,
                ((usage_type or "").strip().upper(), int(limit)),
            )
        else:
            cur.execute(
                f"""
                SELECT id, usage_type, line1, line2, postal_code, locality, canton, country_code
                FROM `{CRM_TABLE_ADDRESS}`
                ORDER BY locality ASC, line1 ASC
                LIMIT %s
                """,
                (int(limit),),
            )
        rows = cur.fetchall() or []
        out = []
        for r in rows:
            line1 = (r[2] or "").strip()
            postal = (r[4] or "").strip()
            locality = (r[5] or "").strip()
            canton = (r[6] or "").strip()
            label = ", ".join([p for p in [line1, (" ".join([postal, locality]).strip())] if p])
            if canton:
                label = ("%s (%s)" % (label, canton)).strip()
            out.append(
                {
                    "id": int(r[0]),
                    "usage_type": (r[1] or "").strip(),
                    "line1": line1,
                    "line2": (r[3] or "").strip(),
                    "postal_code": postal,
                    "locality": locality,
                    "canton": canton,
                    "country_code": (r[7] or "").strip(),
                    "label": label,
                }
            )
        return out
    finally:
        try:
            cur.close()
        except Exception:
            pass


def get_address(conn, address_id):
    if not address_id:
        return None
    cur = conn.cursor()
    try:
        cur.execute(
            f"""
            SELECT id, usage_type, line1, line2, postal_code, locality, canton, country_code
            FROM `{CRM_TABLE_ADDRESS}`
            WHERE id=%s
            LIMIT 1
            """,
            (int(address_id),),
        )
        r = cur.fetchone()
        if not r:
            return None
        return {
            "id": int(r[0]),
            "usage_type": (r[1] or "").strip(),
            "line1": (r[2] or "").strip(),
            "line2": (r[3] or "").strip(),
            "postal_code": (r[4] or "").strip(),
            "locality": (r[5] or "").strip(),
            "canton": (r[6] or "").strip(),
            "country_code": (r[7] or "").strip(),
        }
    finally:
        try:
            cur.close()
        except Exception:
            pass


def update_address(
    conn,
    address_id,
    *,
    usage_type=None,
    line1=None,
    line2=None,
    postal_code=None,
    locality=None,
    canton=None,
    country_code=None,
):
    if not address_id:
        return False
    cur = conn.cursor()
    try:
        cur.execute(
            f"""
            UPDATE `{CRM_TABLE_ADDRESS}`
            SET usage_type=COALESCE(%s, usage_type),
                line1=COALESCE(%s, line1),
                line2=COALESCE(%s, line2),
                postal_code=COALESCE(%s, postal_code),
                locality=COALESCE(%s, locality),
                canton=COALESCE(%s, canton),
                country_code=COALESCE(%s, country_code),
                updated_at=CURRENT_TIMESTAMP
            WHERE id=%s
            """,
            (
                _clean(usage_type.upper() if isinstance(usage_type, str) else usage_type),
                _clean(line1),
                _clean(line2),
                _clean(postal_code),
                _clean(locality),
                _clean(canton),
                _clean_country(country_code) if country_code else None,
                int(address_id),
            ),
        )
        return cur.rowcount >= 0
    finally:
        try:
            cur.close()
        except Exception:
            pass


def delete_address(conn, address_id):
    if not address_id:
        return False
    cur = conn.cursor()
    try:
        cur.execute(f"DELETE FROM `{CRM_TABLE_ADDRESS}` WHERE id=%s", (int(address_id),))
        return cur.rowcount > 0
    finally:
        try:
            cur.close()
        except Exception:
            pass


def upsert_person(
    conn,
    *,
    org_id=None,
    first_name=None,
    last_name=None,
    function_title=None,
    email=None,
    phone=None,
    address_id=None,
):
    first_name = _clean(first_name)
    last_name = _clean(last_name)
    function_title = _clean(function_title)
    email = _clean(email)
    phone = _clean(phone)
    if not last_name:
        return None

    cur = conn.cursor()
    try:
        cur.execute(
            f"""
            SELECT id
            FROM `{CRM_TABLE_PERSON}`
            WHERE COALESCE(first_name,'')=%s
              AND COALESCE(last_name,'')=%s
              AND COALESCE(org_id,0)=%s
            LIMIT 1
            """,
            (first_name or "", last_name or "", int(org_id or 0)),
        )
        row = cur.fetchone()
        if row:
            person_id = int(row[0])
            cur.execute(
                f"""
                UPDATE `{CRM_TABLE_PERSON}`
                SET function_title=COALESCE(%s, function_title),
                    email=COALESCE(%s, email),
                    phone=COALESCE(%s, phone),
                    address_id=COALESCE(%s, address_id),
                    updated_at=CURRENT_TIMESTAMP
                WHERE id=%s
                """,
                (function_title, email, phone, address_id, person_id),
            )
            return person_id

        cur.execute(
            f"""
            INSERT INTO `{CRM_TABLE_PERSON}` (first_name, last_name, function_title, org_id, address_id, email, phone)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (first_name, last_name, function_title, org_id, address_id, email, phone),
        )
        try:
            return int(cur.lastrowid)
        except Exception:
            cur.execute("SELECT LAST_INSERT_ID()")
            row2 = cur.fetchone()
            return int(row2[0]) if row2 else None
    finally:
        try:
            cur.close()
        except Exception:
            pass


def list_people(conn, org_id=None, limit=1000):
    cur = conn.cursor()
    try:
        if org_id:
            cur.execute(
                f"""
                SELECT id, first_name, last_name, function_title, email, phone, org_id
                FROM `{CRM_TABLE_PERSON}`
                WHERE org_id=%s
                ORDER BY last_name ASC, first_name ASC
                LIMIT %s
                """,
                (int(org_id), int(limit)),
            )
        else:
            cur.execute(
                f"""
                SELECT id, first_name, last_name, function_title, email, phone, org_id
                FROM `{CRM_TABLE_PERSON}`
                ORDER BY last_name ASC, first_name ASC
                LIMIT %s
                """,
                (int(limit),),
            )
        rows = cur.fetchall() or []
        out = []
        for r in rows:
            out.append(
                {
                    "id": int(r[0]),
                    "first_name": r[1] or "",
                    "last_name": r[2] or "",
                    "function_title": r[3] or "",
                    "email": r[4] or "",
                    "phone": r[5] or "",
                    "org_id": int(r[6]) if r[6] else None,
                }
            )
        return out
    finally:
        try:
            cur.close()
        except Exception:
            pass


def get_person(conn, person_id):
    if not person_id:
        return None
    cur = conn.cursor()
    try:
        cur.execute(
            f"""
            SELECT id, first_name, last_name, function_title, email, phone, org_id, address_id
            FROM `{CRM_TABLE_PERSON}`
            WHERE id=%s
            LIMIT 1
            """,
            (int(person_id),),
        )
        row = cur.fetchone()
        if not row:
            return None
        return {
            "id": int(row[0]),
            "first_name": row[1] or "",
            "last_name": row[2] or "",
            "function_title": row[3] or "",
            "email": row[4] or "",
            "phone": row[5] or "",
            "org_id": int(row[6]) if row[6] else None,
            "address_id": int(row[7]) if row[7] else None,
        }
    finally:
        try:
            cur.close()
        except Exception:
            pass


def update_person(
    conn,
    person_id,
    *,
    org_id=None,
    first_name=None,
    last_name=None,
    function_title=None,
    email=None,
    phone=None,
    address_id=None,
):
    if not person_id:
        return False
    cur = conn.cursor()
    try:
        cur.execute(
            f"""
            UPDATE `{CRM_TABLE_PERSON}`
            SET org_id=COALESCE(%s, org_id),
                first_name=COALESCE(%s, first_name),
                last_name=COALESCE(%s, last_name),
                function_title=COALESCE(%s, function_title),
                email=COALESCE(%s, email),
                phone=COALESCE(%s, phone),
                address_id=COALESCE(%s, address_id),
                updated_at=CURRENT_TIMESTAMP
            WHERE id=%s
            """,
            (
                int(org_id) if org_id else None,
                _clean(first_name),
                _clean(last_name),
                _clean(function_title),
                _clean(email),
                _clean(phone),
                int(address_id) if address_id else None,
                int(person_id),
            ),
        )
        return cur.rowcount >= 0
    finally:
        try:
            cur.close()
        except Exception:
            pass


def delete_person(conn, person_id):
    if not person_id:
        return False
    cur = conn.cursor()
    try:
        cur.execute(f"DELETE FROM `{CRM_TABLE_PERSON}` WHERE id=%s", (int(person_id),))
        return cur.rowcount > 0
    finally:
        try:
            cur.close()
        except Exception:
            pass


def list_postal_entries(conn, limit=50000):
    cur = conn.cursor()
    try:
        cur.execute(
            f"""
            SELECT postal_code, locality, canton, country_code
            FROM `{CRM_TABLE_POSTAL}`
            ORDER BY postal_code ASC, locality ASC
            LIMIT %s
            """,
            (int(limit),),
        )
        rows = cur.fetchall() or []
        out = []
        for r in rows:
            out.append(
                {
                    "postal_code": (r[0] or "").strip(),
                    "locality": (r[1] or "").strip(),
                    "canton": (r[2] or "").strip(),
                    "country_code": (r[3] or "").strip(),
                }
            )
        return out
    finally:
        try:
            cur.close()
        except Exception:
            pass
