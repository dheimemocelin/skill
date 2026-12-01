"""Real Node runtime tests; package entrypoint fixtures are NOT framework smoke tests."""
import json
from pathlib import Path
import shutil
import tempfile
import time
import unittest
from unittest.mock import patch

from harness.gates import evaluate
from harness.model import HarnessError
from harness.node_gates import PROFILES, TEST_PROFILES, evaluate_node, report_counts, validate_gate
from harness.orchestrator import Orchestrator


def gate(profile="node-test", **extra):
    return {"id": "node", "kind": "node", "criterion": "Tests pass", "profile": profile,
            "timeout_seconds": 10, **extra}


class NodeGatesTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()

    def test_authorization_before_discovery(self):
        with patch("harness.node_gates.shutil.which") as find:
            self.assertEqual(evaluate(gate(), {}, self.root)["status"], "blocked")
            self.assertEqual(evaluate_node(gate(), self.root, {"vitest"})["reason"], "profile_not_authorized")
            find.assert_not_called()

    def test_missing_node_and_tool(self):
        with patch("harness.node_gates.shutil.which", return_value=None):
            self.assertEqual(evaluate_node(gate(), self.root)["reason"], "node_unavailable")
        with patch("harness.node_gates.shutil.which", return_value="node.exe"):
            self.assertEqual(evaluate_node(gate("vitest"), self.root)["reason"], "tool_not_installed")

    def test_reject_commands_flags_and_paths(self):
        for candidate in [gate("npm"), gate([]), gate(args=["--help"]), gate(args=["--eval=bad"]),
                          gate(cwd="../outside"), gate(args=["../private"]), gate(args="shell"),
                          gate("vitest", args=["--passWithNoTests"]), gate("build", args=["custom.js"])]:
            with self.subTest(candidate=candidate), self.assertRaises(HarnessError):
                validate_gate(candidate)

    def test_all_framework_entrypoints_are_structured(self):
        for profile, (package, binary, mandatory) in PROFILES.items():
            if not package:
                continue
            directory = self.root / "node_modules" / package
            directory.mkdir(parents=True, exist_ok=True)
            (directory / "package.json").write_text(json.dumps({"bin": {binary: "cli.js"}}))
            (directory / "cli.js").write_text("// unit fixture, not the framework")
            with patch("harness.node_gates.shutil.which", return_value="node.exe"), patch("harness.node_gates.process", return_value=({"exit_code": 0, "timeout": False, "termination_confirmed": True}, None)) as run:
                result = evaluate_node(gate(profile), self.root)
                # Without a structured report, a test runner's exit 0 is not proof of execution.
                expected = ("blocked", "test_report_unavailable") if profile in TEST_PROFILES else ("passed", None)
                self.assertEqual((result["status"], result.get("reason")), expected)
                argv = run.call_args.args[0]
                self.assertEqual(argv[:2], ["node.exe", str(directory / "cli.js")])
                self.assertEqual(argv[2:2 + len(mandatory)], mandatory)

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_real_node_success_failure_and_recovery(self):
        file = self.root / "example.cjs"
        file.write_text("require('node:test')('example', () => { throw Error('private detail'); });")
        h = Orchestrator(self.root)
        task = h.create("Validate synthetic Node project", {"steps": [{"id": "inspect", "action": {"kind": "file_exists", "path": "example.cjs"}}], "gates": [gate(args=["example.cjs"])]})
        self.assertEqual(h.run(task["id"])["state"], "blocked")
        failed = h.run(task["id"], resume=True, allow_tests=True)
        self.assertEqual(failed["state"], "failed")
        self.assertNotEqual(failed["gates"]["node"]["exit_code"], 0)
        self.assertNotIn("private detail", h.context.path(task["id"]).read_text())
        file.write_text("require('node:test')('example', () => {});")
        final = h.run(task["id"], resume=True, allow_tests=True)
        self.assertEqual(final["state"], "completed")
        # The inspected file changed, so its earlier evidence is not reused.
        self.assertEqual(final["steps"]["inspect"]["attempts"], 2)
        self.assertEqual(final["gates"]["node"]["tests"], {"total": 1, "skipped": 0, "failed": 0})

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_real_node_file_without_tests_never_passes(self):
        (self.root / "empty.test.cjs").write_text("console.log('no tests registered');")
        result = evaluate_node(gate(args=["empty.test.cjs"]), self.root)
        self.assertEqual((result["status"], result["reason"]), ("failed", "no_tests_executed"))

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_real_node_only_skipped_tests_never_passes(self):
        (self.root / "skip.test.cjs").write_text("require('node:test')('a', {skip: true}, () => {});")
        result = evaluate_node(gate(args=["skip.test.cjs"]), self.root)
        self.assertEqual((result["status"], result["reason"]), ("blocked", "all_tests_skipped"))

    def write(self, name, data):
        path = self.root / name
        path.write_text(data if isinstance(data, str) else json.dumps(data))
        return path

    def test_framework_reports_are_parsed(self):
        vitest = {"numTotalTests": 2, "numPassedTests": 1, "numFailedTests": 0, "numPendingTests": 1, "numTodoTests": 0}
        self.assertEqual(report_counts("vitest", self.write("v.json", vitest)), {"total": 2, "skipped": 1, "failed": 0})
        playwright = {"stats": {"expected": 2, "unexpected": 1, "flaky": 0, "skipped": 1}}
        self.assertEqual(report_counts("playwright", self.write("p.json", playwright)), {"total": 4, "skipped": 1, "failed": 1})
        node = {"total": 1, "skipped": 0, "failed": 0, "placeholders": 1}
        self.assertEqual(report_counts("node-test", self.write("n.json", node)), {"total": 1, "skipped": 0, "failed": 0})

    def test_malformed_or_inconsistent_reports_are_rejected(self):
        cases = {
            "broken json": ("vitest", "{"),
            "missing file": ("node-test", None),
            "vitest parts do not sum": ("vitest", {"numTotalTests": 3, "numPassedTests": 1, "numFailedTests": 0, "numPendingTests": 0, "numTodoTests": 0}),
            "vitest float": ("vitest", {"numTotalTests": 1.0, "numPassedTests": 1, "numFailedTests": 0, "numPendingTests": 0, "numTodoTests": 0}),
            "playwright string": ("playwright", {"stats": {"expected": "1", "unexpected": 0, "flaky": 0, "skipped": 0}}),
            "node skips exceed total": ("node-test", {"total": 1, "skipped": 2, "failed": 0, "placeholders": 0}),
            "node unknown key": ("node-test", {"total": 1, "skipped": 0, "failed": 0, "placeholders": 0, "x": 1}),
            "node negative placeholders": ("node-test", {"total": 1, "skipped": 0, "failed": 0, "placeholders": -1}),
            "node junit xml": ("node-test", "<testsuites><testcase name='a'/></testsuites>"),
            "playwright bool expected": ("playwright", {"stats": {"expected": True, "unexpected": 0, "flaky": 0, "skipped": 0}}),
            "playwright bool unexpected": ("playwright", {"stats": {"expected": 1, "unexpected": False, "flaky": 0, "skipped": 0}}),
            "playwright negative flaky": ("playwright", {"stats": {"expected": 2, "unexpected": 0, "flaky": -1, "skipped": 0}}),
            "playwright float skipped": ("playwright", {"stats": {"expected": 1, "unexpected": 0, "flaky": 0, "skipped": 0.0}}),
            "playwright missing counter": ("playwright", {"stats": {"expected": 1, "unexpected": 0, "skipped": 0}}),
        }
        for name, (profile, data) in cases.items():
            with self.subTest(name):
                path = self.root / "missing.json" if data is None else self.write("r.json", data)
                self.assertIsNone(report_counts(profile, path))

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_real_node_test_named_like_its_file_is_counted(self):
        (self.root / "same.test.cjs").write_text("require('node:test')('same.test.cjs', () => {});")
        result = evaluate_node(gate(args=["same.test.cjs"]), self.root)
        self.assertEqual((result["status"], result["tests"]), ("passed", {"total": 1, "skipped": 0, "failed": 0}))

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_real_node_failing_todo_and_skip_are_not_failures(self):
        (self.root / "todo.test.cjs").write_text(
            "const t = require('node:test');"
            "t('todo fails', {todo: true}, () => { throw Error('expected'); });"
            "t('skip', {skip: true}, () => { throw Error('never runs'); }); t('ok', () => {});")
        result = evaluate_node(gate(args=["todo.test.cjs"]), self.root)
        self.assertEqual((result["status"], result["exit_code"], result["tests"]), ("passed", 0, {"total": 3, "skipped": 2, "failed": 0}))

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_real_node_genuine_failure_is_still_counted(self):
        (self.root / "fail.test.cjs").write_text(
            "const t = require('node:test'); t('todo', {todo: true}, () => {}); t('bad', () => { throw Error('x'); });")
        result = evaluate_node(gate(args=["fail.test.cjs"]), self.root)
        self.assertEqual((result["status"], result["tests"]), ("failed", {"total": 2, "skipped": 1, "failed": 1}))

    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_real_node_mixed_results_are_counted_from_runner_events(self):
        (self.root / "mixed.test.cjs").write_text(
            "const t = require('node:test');"
            "t('skip', {skip: true}, () => {}); t('todo', {todo: true}, () => {}); t('pass', () => {});"
            "t.describe('suite', () => { t.it('inner', () => {}); });")
        result = evaluate_node(gate(args=["mixed.test.cjs"]), self.root)
        self.assertEqual((result["status"], result["tests"]), ("passed", {"total": 4, "skipped": 2, "failed": 0}))


    @unittest.skipUnless(shutil.which("node"), "Node unavailable")
    def test_timeout_stops_child_process(self):
        from harness.execution import process
        (self.root / "child.cjs").write_text("setTimeout(() => require('fs').writeFileSync('escaped.txt', 'bad'), 1500);")
        (self.root / "parent.cjs").write_text("require('child_process').spawn(process.execPath, ['child.cjs'], {stdio:'ignore'}); setTimeout(() => {}, 5000);")
        evidence, _ = process([shutil.which("node"), "parent.cjs"], self.root, 0.5)
        self.assertTrue(evidence["timeout"])
        # POSIX may conservatively report a surviving zombie; it must never pass.
        time.sleep(1.5)
        self.assertFalse((self.root / "escaped.txt").exists())

    def test_uncertain_gate_requires_confirmation(self):
        h = Orchestrator(self.root)
        task = h.create("Test recovery", {"steps": [{"id": "inspect", "action": {"kind": "fixture"}}], "gates": [gate()]})
        with patch("harness.orchestrator.evaluate", return_value={"status": "blocked", "termination_confirmed": False}):
            h.run(task["id"], allow_tests=True)
        with patch("harness.orchestrator.evaluate", return_value={"status": "passed"}) as run:
            self.assertEqual(h.run(task["id"], resume=True, allow_tests=True)["state"], "blocked")
            run.assert_not_called()
            self.assertEqual(h.run(task["id"], resume=True, allow_tests=True, confirmed_gates=["node"])["state"], "completed")
