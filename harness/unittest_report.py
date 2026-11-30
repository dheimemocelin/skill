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
    counts = {"total": result.testsRun, "skipped": len(whole),
              "failed": len(result.failures) + len(result.errors) + len(result.unexpectedSuccesses),
              "fixture_skipped": len(result.skipped) - len(whole) - len(subtests),
              "subtests_skipped": len(subtests)}
    with open(report, "w", encoding="utf-8") as stream:
        json.dump(counts, stream)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
