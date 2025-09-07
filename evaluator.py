import json
import sqlite3
import argparse
import datetime
from jsonschema import Draft7Validator, ValidationError

def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)

def now_iso():
    return datetime.datetime.utcnow().isoformat() + "Z"

def categorize_error(err: ValidationError) -> str:
    mapping = {
        "required": "Missing Parameter",
        "type": "Type Mismatch",
        "enum": "Wrong Tool",
        "additionalProperties": "Unexpected Parameter"
    }
    return mapping.get(err.validator, "Other")

def setup_db(conn):
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts TEXT,
        input_json TEXT,
        valid INTEGER,
        errors_json TEXT,
        categories TEXT
    )
    """)
    conn.commit()

def validate_and_log(schema, inputs, db_path):
    validator = Draft7Validator(schema)
    conn = sqlite3.connect(db_path)
    setup_db(conn)
    c = conn.cursor()

    stats = {"total": 0, "valid": 0, "invalid": 0, "by_category": {}}

    for inst in inputs:
        stats["total"] += 1
        errors = sorted(validator.iter_errors(inst), key=lambda e: e.path)

        if not errors:
            stats["valid"] += 1
            c.execute("INSERT INTO logs (ts, input_json, valid) VALUES (?, ?, ?)",
                      (now_iso(), json.dumps(inst), 1))
            print("✅ VALID:", inst)
        else:
            stats["invalid"] += 1
            categories = [categorize_error(e) for e in errors]
            for cat in categories:
                stats["by_category"][cat] = stats["by_category"].get(cat, 0) + 1
            err_messages = [e.message for e in errors]

            c.execute("""INSERT INTO logs
                (ts, input_json, valid, errors_json, categories)
                VALUES (?, ?, ?, ?, ?)""",
                      (now_iso(), json.dumps(inst), 0,
                       json.dumps(err_messages), json.dumps(categories)))
            print("❌ INVALID:", inst)
            print("   Errors:", err_messages)
            print("   Categories:", categories)

    conn.commit()
    conn.close()
    return stats

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--schema", default="schema.json")
    parser.add_argument("--input", default="sample_outputs.json")
    parser.add_argument("--db", default="db.sqlite3")
    args = parser.parse_args()

    schema = load_json(args.schema)
    inputs = load_json(args.input)

    stats = validate_and_log(schema, inputs, args.db)

    print("\n--- SUMMARY ---")
    print(f"Total: {stats['total']}, Valid: {stats['valid']}, Invalid: {stats['invalid']}")
    print("By category:", stats["by_category"])

if __name__ == "__main__":
    main()