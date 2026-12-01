// Node test runner reporter: structured counts from native events, no output parsing.
// A file that registers no test is reported by Node as one passing "test" named after
// the file. It is recognised by being the only test enqueued for that file, so a real
// test that happens to share the file's name is still counted.
export default async function* report(source) {
  const enqueued = new Map();
  const results = [];
  for await (const event of source) {
    const data = event.data ?? {};
    if (event.type === "test:enqueue" && data.nesting === 0) {
      enqueued.set(data.file, (enqueued.get(data.file) ?? 0) + 1);
    } else if ((event.type === "test:pass" || event.type === "test:fail") && data.details?.type !== "suite") {
      // Skipped and TODO tests are classified first: a failing TODO does not fail the run.
      const skipped = Boolean(data.skip || data.todo);
      results.push({ file: data.file, nesting: data.nesting, skipped,
                     failed: event.type === "test:fail" && !skipped });
    }
  }
  const counts = { total: 0, skipped: 0, failed: 0, placeholders: 0 };
  for (const result of results) {
    if (result.nesting === 0 && !result.failed && enqueued.get(result.file) === 1) {
      counts.placeholders += 1;
      continue;
    }
    counts.total += 1;
    counts.skipped += result.skipped ? 1 : 0;
    counts.failed += result.failed ? 1 : 0;
  }
  yield JSON.stringify(counts) + "\n";
}
