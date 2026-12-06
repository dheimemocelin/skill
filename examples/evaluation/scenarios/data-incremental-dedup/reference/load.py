"""Incremental copy of orders from a source database to the analytics database.

Idempotent: upsert on order_id keeping the newest version, an overlap window for late records,
and the watermark committed in the same transaction as the data.
"""
import sqlite3
from datetime import datetime, timedelta

OVERLAP = timedelta(days=1)


def run(source_path, target_path):
    src = sqlite3.connect(source_path)
    tgt = sqlite3.connect(target_path)
    try:
        tgt.execute("CREATE TABLE IF NOT EXISTS orders (order_id INTEGER PRIMARY KEY, status TEXT, "
                    "amount_cents INTEGER, updated_at TEXT)")
        tgt.execute("CREATE TABLE IF NOT EXISTS etl_state (watermark TEXT)")
        watermark = tgt.execute("SELECT MAX(watermark) FROM etl_state").fetchone()[0]
        since = (datetime.fromisoformat(watermark) - OVERLAP).isoformat(sep=" ") if watermark else ""
        rows = src.execute("SELECT order_id, status, amount_cents, updated_at FROM orders WHERE updated_at >= ?",
                           (since,)).fetchall()
        with tgt:  # one transaction: data and watermark together
            tgt.executemany(
                "INSERT INTO orders VALUES (?, ?, ?, ?) ON CONFLICT(order_id) DO UPDATE SET "
                "status = excluded.status, amount_cents = excluded.amount_cents, updated_at = excluded.updated_at "
                "WHERE excluded.updated_at >= orders.updated_at", rows)
            new_watermark = max([r[3] for r in rows] + ([watermark] if watermark else []), default=None)
            if new_watermark:
                tgt.execute("DELETE FROM etl_state")
                tgt.execute("INSERT INTO etl_state VALUES (?)", (new_watermark,))
    finally:
        src.close()
        tgt.close()
