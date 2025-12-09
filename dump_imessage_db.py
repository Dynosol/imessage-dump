import sqlite3
import sys
import os

def dump_imessage_db(dest_path):
    src_path = os.path.join(os.getenv("HOME"), "Library/Messages/chat.db")

    src = sqlite3.connect(src_path)
    dest = sqlite3.connect(dest_path)

    src.row_factory = sqlite3.Row
    cursor = src.execute("SELECT name, sql FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")

    for row in cursor.fetchall():
        name = row["name"]
        create_sql = row["sql"]
        dest.execute(f"DROP TABLE IF EXISTS {name}")
        dest.execute(create_sql)
        rows = src.execute(f"SELECT * FROM {name}")
        cols = [d[0] for d in rows.description]
        placeholders = ",".join(["?"] * len(cols))
        insert_sql = f"INSERT INTO {name} ({','.join(cols)}) VALUES ({placeholders})"
        for r in rows:
            dest.execute(insert_sql, [r[c] for c in cols])

    dest.commit()
    src.close()
    dest.close()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("usage: python dump_imessage_db.py output.sqlite")
        sys.exit(1)
    dump_imessage_db(sys.argv[1])
