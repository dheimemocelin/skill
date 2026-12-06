import gc
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

import load

SCHEMA = "CREATE TABLE orders (order_id INTEGER, status TEXT, amount_cents INTEGER, updated_at TEXT)"


def execute(path, *statements):
    with closing(sqlite3.connect(path)) as db:
        for sql in statements:
            db.execute(sql)
        db.commit()


def fetch(path, sql):
    with closing(sqlite3.connect(path)) as db:
        return db.execute(sql).fetchall()


class IncrementalLoadTest(unittest.TestCase):
    def setUp(self):
        # Windows cannot delete an open database file: a faulty load may leave its connection open after a failure,
        # so release unreachable connections before removing the directory, and never turn cleanup into a test error.
        self._tmp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.addCleanup(self._tmp.cleanup)
        self.addCleanup(gc.collect)  # cleanups run last-in first-out: collect, then remove
        self.src, self.tgt = Path(self._tmp.name, "s.db"), Path(self._tmp.name, "t.db")
        execute(self.src, SCHEMA, "INSERT INTO orders VALUES (1, 'new', 100, '2026-10-01 10:00:00')")
        load.run(self.src, self.tgt)

    def test_updates_late_rows_and_reruns(self):
        execute(self.src, "UPDATE orders SET status = 'paid', updated_at = '2026-10-02 09:00:00' WHERE order_id = 1",
                "INSERT INTO orders VALUES (2, 'new', 50, '2026-10-01 20:00:00')")  # late
        load.run(self.src, self.tgt)
        load.run(self.src, self.tgt)
        self.assertEqual(fetch(self.tgt, "SELECT order_id, status FROM orders ORDER BY 1"), [(1, "paid"), (2, "new")])

    def test_failed_write_keeps_watermark_and_retry_recovers(self):
        execute(self.src, "INSERT INTO orders VALUES (2, 'new', 50, '2026-10-01 20:00:00')",
                "INSERT INTO orders VALUES (3, 'new', 70, '2026-10-05 08:00:00')")
        state = fetch(self.tgt, "SELECT * FROM etl_state")
        execute(self.tgt, "CREATE TRIGGER boom BEFORE INSERT ON orders WHEN NEW.order_id = 3 "
                          "BEGIN SELECT RAISE(ABORT, 'disk full'); END")
        with self.assertRaises(sqlite3.Error):
            load.run(self.src, self.tgt)
        self.assertEqual(fetch(self.tgt, "SELECT * FROM etl_state"), state)
        execute(self.tgt, "DROP TRIGGER boom")
        load.run(self.src, self.tgt)
        load.run(self.src, self.tgt)
        self.assertEqual(fetch(self.tgt, "SELECT order_id FROM orders ORDER BY 1"), [(1,), (2,), (3,)])


if __name__ == "__main__":
    unittest.main()
