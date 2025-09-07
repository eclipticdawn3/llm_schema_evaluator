import sqlite3, json

conn = sqlite3.connect("db.sqlite3")
c = conn.cursor()

rows = c.execute("SELECT id, ts, valid, errors_json, categories FROM logs ORDER BY id").fetchall()
for r in rows:
    print("ID:", r[0], "TS:", r[1], "VALID:", r[2])
    if r[2] == 0:
        print("  errors:", json.loads(r[3]))
        print("  categories:", json.loads(r[4]))
    print("-" * 40)

conn.close()