#!/usr/bin/env python3
"""Import Swiss postal reference data into sgk_ref_ch_postal.

Source:
- https://download.geonames.org/export/zip/CH.zip
"""

from __future__ import annotations

import csv
import io
import urllib.request
import zipfile

from sgk_library import db_settings
from sgk_library.ui import project_crm


SOURCE_URL = "https://download.geonames.org/export/zip/CH.zip"


def connect_mysql(cfg):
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


def download_rows():
    with urllib.request.urlopen(SOURCE_URL, timeout=120) as r:
        blob = r.read()
    with zipfile.ZipFile(io.BytesIO(blob), "r") as zf:
        # CH.zip contains readme.txt and CH.txt
        name = "CH.txt" if "CH.txt" in zf.namelist() else [n for n in zf.namelist() if n.lower().endswith(".txt")][0]
        content = zf.read(name).decode("utf-8", errors="replace")
    rows = []
    reader = csv.reader(io.StringIO(content), delimiter="\t")
    for rec in reader:
        if len(rec) < 12:
            continue
        rows.append(
            {
                "postal_code": (rec[1] or "").strip(),
                "locality": (rec[2] or "").strip(),
                "canton": (rec[4] or "").strip(),  # admin code1
                "country_code": (rec[0] or "CH").strip().upper()[:2],
                # GeoNames CH.txt column 8 corresponds to Swiss municipality code.
                "bfs_number": int(rec[8]) if (rec[8] or "").isdigit() else None,
                "latitude": float(rec[9]) if rec[9] else None,
                "longitude": float(rec[10]) if rec[10] else None,
            }
        )
    return rows


def main():
    cfg = db_settings.as_dict()
    conn = connect_mysql(cfg)
    try:
        project_crm.ensure_crm_schema(conn, cfg)
        rows = download_rows()
        cur = conn.cursor()
        inserted = 0
        for r in rows:
            if not r["postal_code"] or not r["locality"]:
                continue
            cur.execute(
                f"""
                INSERT INTO `{project_crm.CRM_TABLE_POSTAL}`
                    (postal_code, locality, canton, country_code, bfs_number, latitude, longitude, source)
                VALUES (%s, %s, %s, %s, %s, %s, %s, 'geonames_CH')
                ON DUPLICATE KEY UPDATE
                    canton=VALUES(canton),
                    bfs_number=VALUES(bfs_number),
                    latitude=VALUES(latitude),
                    longitude=VALUES(longitude),
                    source=VALUES(source),
                    updated_at=CURRENT_TIMESTAMP
                """,
                (
                    r["postal_code"],
                    r["locality"],
                    r["canton"],
                    r["country_code"],
                    r["bfs_number"],
                    r["latitude"],
                    r["longitude"],
                ),
            )
            inserted += 1
        conn.commit()
        print("Postal rows upserted:", inserted)
    finally:
        try:
            conn.close()
        except Exception:
            pass


if __name__ == "__main__":
    main()
