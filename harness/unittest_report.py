"""Run unittest discovery and write structured counts; test output goes to stderr."""

import json
import sys
import unittest


def main(start, top, report):
    # Same semantics as `python -m unittest discover -s tests` run from the workspace.
    sys.path.insert(0, top)
    suite = unittest.TestLoader().discover(start)
    result = unittest.TextTestRunner(stream=sys.stderr, verbosity=1).run(suite)
    # testsRun counts test methods only. Skips raised by fixtures (setUpClass, setUpModule)
    # and by subtests are recorded separately so they never offset executed tests.
    whole = [t for t, _ in result.skipped if isinstance(t, unittest.TestCase) and not isinstance(t, unittest.case._SubTest)]
    subtests = [t for t, _ in result.skipped if isinstance(t, unittest.case._SubTest)]
    # Failures are counted per test method; subtest and fixture failures are kept as separate evidence.
    problems = [t for t, _ in result.failures + result.errors] + list(result.unexpectedSuccesses)
    sub_failed = [t for t in problems if isinstance(t, unittest.case._SubTest)]
    methods = {(t.test_case if isinstance(t, unittest.case._SubTest) else t).id()
               for t in problems if isinstance(t, unittest.TestCase)}
    counts = {"total": result.testsRun, "skipped": len(whole), "failed": len(methods),
              "fixture_skipped": len(result.skipped) - len(whole) - len(subtests),
              "subtests_skipped": len(subtests), "subtests_failed": len(sub_failed),
              "fixture_failed": sum(not isinstance(t, unittest.TestCase) for t in problems)}
    with open(report, "w", encoding="utf-8") as stream:
        json.dump(counts, stream)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
