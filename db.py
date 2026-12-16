import sqlite3
from contextlib import closing
from pathlib import Path as path
from time import time

DATABASE = path(__file__).with_name("bazaar-dev.sqlite3")
SCHEMA = path(__file__).with_name("schema.sql")

def initialize_database(path=DATABASE):
    with closing(sqlite3.connect(path)) as connection:
        row = connection.execute("PRAGMA user_version").fetchone()
        version = row[0]

        if version == 2:
            return
        if version not in (0, 1):
            raise ValueError(f"Unsupported database version {version}")
        schema = SCHEMA.read_text(encoding="utf-8")
        connection.executescript("BEGIN;\n" + schema + "\nCOMMIT;")

def catalog_count(path=DATABASE):
    with closing(sqlite3.connect(path)) as connection:
        row = connection.execute("SELECT COUNT(*) FROM catalog").fetchone()
        return row[0]

def list_catalog():
    with closing(sqlite3.connect(DATABASE)) as connection:
        rows = connection.execute(
            "SELECT item_id, display_name FROM catalog ORDER BY display_name, item_id"
        ).fetchall()

    items = []
    for item_id, display_name in rows:
        items.append({"itemId": item_id, "displayName": display_name})
    return items

def reserve_catalog_request():
    with closing(sqlite3.connect(DATABASE)) as connection:
        with connection:
            connection.execute(
                "SELECT retry_at FROM refresh_state WHERE id = 1"
            ).fetchchone()
            now = time()
            if now < row[0]:
                return False
            row = connection.execute(
                "SELECT COUNT(*) FROM upstream_attempts WHERE attempted_at > ?",
                (now - 300,),
            ).fetchone()
            if row[0] >= 38:
                return False
            connection.execute(
                "INSERT INTO upstream_attempts (attempted_at) VALUES (?)",
                (now,),
            )
            return True

def save_rate_limit(retry_seconds):
    with closing(sqlite3.connect(DATABASE)) as connection:
        with connection:
            connection.execute("BEGIN IMMEDIATE")
            row = connection.execute(
                "SELECT rate_limit_count FROM refresh_state WHERE id = 1" 
            ).fetchone()
            count = row[0]
            if retry_seconds is None:
                retry_seconds = min(900, 60 * 2 ** min(count, 4))
            connection.execute(
                """
                UPDATE refresh_state
                SET retry_at = MAX(retry_at, ?), rate_limit_count = rate_limit_count + 1
                """,
                (time() + retry_seconds,),
            )

def save_catalog(item_ids):
    rows = []
    for item_id in item_ids:
        display_name = item_id.replace("_", " ").title()
        rows.append((item_id, display_name))
    with closing(sqlite3.connect(DATABASE)) as connection:
        with connection:
            connection.execute("DELETE FROM catalog")
            connection.executemany(
                "INSERT INTO catalog (item_id, display_name) VALUES (?, ?)",
                rows,
            )
            connection.execute(
                """
                UPDATE refresh_state
                SET retry_at = 0, rate_limit_count = 0
                WHERE id = 1 AND retry_at <= ?
                """,
                (time(),),
            )
           