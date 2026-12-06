`load.py` copies orders incrementally from a source SQLite database into a target database, and finance reports duplicated orders after status updates, plus orders that never arrive. Records can arrive up to one day late (their `updated_at` is older than the newest one already loaded). Fix `load.py` so that:
- each order appears once in the target with its latest version;
- re-running the load gives the same result;
- late records within one day and records sharing the watermark timestamp are not lost;
- the watermark only advances when the data is committed.

Keep the signature `run(source_path, target_path)` and use only the Python standard library. Add a test that proves the fix.
