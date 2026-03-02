# -*- coding: utf-8 -*-
"""SGK Library - DB Settings example (copy to db_settings.py and fill values)."""

# Connection settings
DRIVER = "mysql"
HOST = "127.0.0.1"
PORT = 3306
USER = "your_user"
PASSWORD = "your_password"
DATABASE = "SGK_Library"
CHARSET = "utf8mb4"

# Project table schema
PROJECT_TABLE = "project"
PROJECT_PK = "id"

PROJECT_COLS = {
    "project_no": "project_no",
    "name": "name",
    "customer": "customer",
    "address": "address",
    "postal_code": "postal_code",
    "city": "city",
    "canton": "canton",
    "country_code": "country_code",
    "building_no": "building_no",
    "parcel_no": "parcel_no",
    "contact": "contact",
    "email": "email",
    "phone": "phone",
    "currency": "currency",
    "notes": "notes",
    "description": "description",
    "status": "status",
    "created_at": "created_at",
    "updated_at": "updated_at",
}

# Project file table schema
PROJECT_FILE_TABLE = "project_file"
PROJECT_FILE_PK = "id"

PROJECT_FILE_COLS = {
    "project_id": "project_id",
    "filename": "filename",
    "mime_type": "mime_type",
    "bytes_blob": "bytes_blob",
    "sha256": "sha256",
    "size_bytes": "size_bytes",
    "created_at": "created_at",
}


def as_dict():
    return {
        "driver": DRIVER,
        "host": HOST,
        "port": PORT,
        "user": USER,
        "password": PASSWORD,
        "database": DATABASE,
        "charset": CHARSET,
        "project_table": PROJECT_TABLE,
        "project_pk": PROJECT_PK,
        "project_cols": PROJECT_COLS,
        "project_file_table": PROJECT_FILE_TABLE,
        "project_file_pk": PROJECT_FILE_PK,
        "project_file_cols": PROJECT_FILE_COLS,
    }


get_settings = as_dict
