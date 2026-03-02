# -*- coding: utf-8 -*-
"""SGK ELEKTRO - DB helper (uses sgk_library.db_settings)."""


class _MySqlConnectorCursor:
    def __init__(self, cursor):
        self._cursor = cursor

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        try:
            self._cursor.close()
        except Exception:
            pass
        return False

    def __getattr__(self, name):
        return getattr(self._cursor, name)


class _MySqlConnectorCompatConn:
    """Provide a pymysql-like cursor context for mysql.connector connections."""

    def __init__(self, conn):
        self._conn = conn

    def cursor(self):
        return _MySqlConnectorCursor(self._conn.cursor(dictionary=True))

    def __getattr__(self, name):
        return getattr(self._conn, name)


def connect():
    """Return a pymysql connection using sgk_library.db_settings."""
    from sgk_library import db_settings

    cfg = {
        "host": getattr(db_settings, "HOST", "127.0.0.1"),
        "user": getattr(db_settings, "USER", ""),
        "password": getattr(db_settings, "PASSWORD", ""),
        "database": getattr(db_settings, "DATABASE", ""),
        "port": int(getattr(db_settings, "PORT", 3306)),
        "charset": getattr(db_settings, "CHARSET", "utf8mb4"),
    }

    try:
        import pymysql

        return pymysql.connect(
            host=cfg["host"],
            user=cfg["user"],
            password=cfg["password"],
            database=cfg["database"],
            port=cfg["port"],
            charset=cfg["charset"],
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True,
        )
    except Exception:
        pass

    try:
        import mysql.connector

        conn = mysql.connector.connect(
            host=cfg["host"],
            user=cfg["user"],
            password=cfg["password"],
            database=cfg["database"],
            port=cfg["port"],
            charset=cfg["charset"],
            autocommit=True,
        )
        return _MySqlConnectorCompatConn(conn)
    except Exception as e:
        raise RuntimeError(
            "No MySQL driver available. Install `pymysql` or `mysql-connector-python`."
        ) from e
