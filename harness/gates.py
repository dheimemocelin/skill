"""Acceptance evidence, opt-in trusted tests, and explicit unavailable review gates."""

import json
from pathlib import Path
import sys
import tempfile

from .execution import BuiltinExecutor, confined_file, process
from .router import route


def test_status(evidence, counts):
    """Process success is not test execution: require structured counts with executed tests."""
    if not evidence["termination_confirmed"]:
        return "blocked", None
    if evidence["exit_code"] != 0 or evidence["timeout"]:
        return "failed", None
    if counts is None:
        return "blocked", "test_report_unavailable"
    if counts["failed"] or counts.get("fixture_failed"):
        return "failed", "test_failures_reported"
    if counts["total"] - counts["skipped"] <= 0:
        skipped = counts["skipped"] or counts.get("fixture_skipped", 0)
        return ("blocked", "all_tests_skipped") if skipped else ("failed", "no_tests_executed")
    return "passed", None


def consistent_counts(counts):
    """Reject malformed or internally inconsistent runner reports instead of trusting them."""
    if not isinstance(counts, dict) or set(counts) != {"total", "skipped", "failed"}:
        return None
    if any(type(value) is not int or value < 0 for value in counts.values()):
        return None
    if counts["skipped"] + counts["failed"] > counts["total"]:
        return None
    return counts


def read_counts(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        counts = consistent_counts({key: data[key] for key in ("total", "skipped", "failed")})
        extra = {key: data[key] for key in ("fixture_skipped", "subtests_skipped", "subtests_failed", "fixture_failed")}
        if counts is None or set(data) != set(counts) | set(extra) or any(type(v) is not int or v < 0 for v in extra.values()):
            return None
        return {**counts, **extra}
    except (OSError, ValueError, KeyError, TypeError):
        return None


def evaluate(gate, task, workspace, allow_tests=False, test_profiles=None):
    kind = gate["kind"]
    if kind == "review":
        return {"status": "blocked", "reason": "review_executor_unavailable", "references": route([], "quality-reviewer")}
    if kind == "step_succeeded":
        ok = task["steps"][gate["step"]]["status"] == "completed"
        return {"status": "passed" if ok else "failed", "step": gate["step"]}
    if kind in {"file_exists", "file_sha256"}:
        spec = {"action": {"kind": "file_exists", "path": gate["path"]}, "timeout_seconds": gate["timeout_seconds"]}
        evidence = BuiltinExecutor().execute(spec, {}, workspace, 1)
        ok = evidence["ok"] and (kind == "file_exists" or evidence.get("sha256") == gate["sha256"])
        return {"status": "passed" if ok else "failed", **evidence}
    if not allow_tests:
        return {"status": "blocked", "reason": "test_execution_requires_allow_tests"}
    if kind == "node":
        from .node_gates import evaluate_node
        return evaluate_node(gate, workspace, test_profiles)
    # Fixed commands only. Tests themselves are trusted project code, not sandboxed.
    if gate["suite"] == "skills":
        target = confined_file(workspace, "scripts/validate_skills.py")
        if not target.is_file():
            return {"status": "failed", "reason": "missing_validator"}
        evidence, _ = process([sys.executable, "-B", str(target)], Path(workspace), gate["timeout_seconds"])
        status = "passed" if evidence["exit_code"] == 0 and not evidence["timeout"] else "failed"
        if not evidence["termination_confirmed"]:
            status = "blocked"
        return {"status": status, "suite": gate["suite"], **evidence}
    target = confined_file(workspace, "tests")
    if not target.is_dir() or not any(target.rglob("test*.py")):
        return {"status": "failed", "reason": "no_tests_discovered"}
    with tempfile.TemporaryDirectory(prefix="engos-report-") as reports:
        report = Path(reports) / "unittest.json"
        runner = Path(__file__).with_name("unittest_report.py")
        command = [sys.executable, "-I", "-B", str(runner), str(target), str(Path(workspace).resolve()), str(report)]
        evidence, _ = process(command, Path(workspace), gate["timeout_seconds"])
        counts = read_counts(report)
    status, reason = test_status(evidence, counts)
    result = {"status": status, "suite": gate["suite"], **evidence, "tests": counts}
    if reason:
        result["reason"] = reason
    return result
