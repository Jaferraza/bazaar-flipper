import sqlite3
from contextlib import closing
from pathlib import Path as path

DATABASE = path(__file__).with_name("bazaar-dev.sqlite3")
SCHEMA = path(__file__).with_name("schema.sql")

def initialize_database(path=DATABASE):
    with closing(sqlite3.connect(path)) as connection:
        row = connection.execute("PRAGMA user_version").fetchone()
        version = row[0]

        if version == 1:
            return
        if version != 0:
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

initialize_database()
print(catalog_count())