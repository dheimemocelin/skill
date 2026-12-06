import sqlite3
import tempfile
import unittest
from pathlib import Path

import load


class IncrementalLoadTest(unittest.TestCase):
    def test_updates_late_rows_and_reruns(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, tgt = Path(tmp, "s.db"), Path(tmp, "t.db")
            db = sqlite3.connect(src)
            db.execute("CREATE TABLE orders (order_id INTEGER, status TEXT, amount_cents INTEGER, updated_at TEXT)")
            db.execute("INSERT INTO orders VALUES (1, 'new', 100, '2026-10-01 10:00:00')")
            db.commit()
            load.run(src, tgt)
            db.execute("UPDATE orders SET status = 'paid', updated_at = '2026-10-02 09:00:00' WHERE order_id = 1")
            db.execute("INSERT INTO orders VALUES (2, 'new', 50, '2026-10-01 20:00:00')")  # late
            db.commit()
            load.run(src, tgt)
            load.run(src, tgt)
            rows = sqlite3.connect(tgt).execute("SELECT order_id, status FROM orders ORDER BY 1").fetchall()
            self.assertEqual(rows, [(1, "paid"), (2, "new")])


if __name__ == "__main__":
    unittest.main()
