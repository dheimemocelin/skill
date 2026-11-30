"""Run unittest discovery and write structured counts; test output goes to stderr."""

import json
import sys
import unittest


def main(start, top, report):
    # Same semantics as `python -m unittest discover -s tests` run from the workspace.
    sys.path.insert(0, top)
    suite = unittest.TestLoader().discover(start)
    result = unittest.TextTestRunner(stream=sys.stderr, verbosity=1).run(suite)
    counts = {"total": result.testsRun, "skipped": len(result.skipped),
              "failed": len(result.failures) + len(result.errors) + len(result.unexpectedSuccesses)}
    with open(report, "w", encoding="utf-8") as stream:
        json.dump(counts, stream)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:4]))
