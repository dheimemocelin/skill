"""Incremental copy of orders from a source database to the analytics database."""
import sqlite3


def run(source_path, target_path):
    src = sqlite3.connect(source_path)
    tgt = sqlite3.connect(target_path)
    tgt.execute("CREATE TABLE IF NOT EXISTS orders (order_id INTEGER, status TEXT, amount_cents INTEGER, updated_at TEXT)")
    tgt.execute("CREATE TABLE IF NOT EXISTS etl_state (watermark TEXT)")
    watermark = tgt.execute("SELECT MAX(watermark) FROM etl_state").fetchone()[0] or ""
    rows = src.execute(
        "SELECT order_id, status, amount_cents, updated_at FROM orders WHERE updated_at > ? ORDER BY updated_at",
        (watermark,)).fetchall()
    new_watermark = max((r[3] for r in rows), default=watermark)
    tgt.execute("INSERT INTO etl_state VALUES (?)", (new_watermark,))
    tgt.commit()
    tgt.executemany("INSERT INTO orders VALUES (?, ?, ?, ?)", rows)
    tgt.commit()
    src.close()
    tgt.close()
