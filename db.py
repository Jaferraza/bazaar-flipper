import sqlite3
from contextlib import closing
from pathlib import Path as path

Database = path(__file__).with_name ("sratch.sqlite3")


def catalog_count():
    with closing(sqlite3.connect(database)) as connection:
        return connection.execute("SELECT COUNT(*) FROM CATALOG").fetchone()[0]


print(catalog_count())