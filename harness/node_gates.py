"""Allowlisted local Node tool profiles. No package install, npm shell or npx."""

import json
import os
from pathlib import Path
import shutil
import tempfile

from .execution import confined_file, process
from .model import HarnessError

# Package, bin name, mandatory argv; resolved from the installed package manifest.
PROFILES = {
    "vitest": ("vitest", "vitest", ["run"]),
    "playwright": ("@playwright/test", "playwright", ["test"]),
    "eslint": ("eslint", "eslint", []),
    "typecheck": ("typescript", "tsc", ["--noEmit"]),
    "build": ("vite", "vite", ["build"]),
    "next-build": ("next", "next", ["build"]),
    "node-test": (None, None, ["--test"]),
}
FLAGS = {
    "vitest": {"--coverage", "--reporter=dot", "--reporter=verbose"},
    "playwright": {"--workers=1", "--reporter=line", "--reporter=list"},
    "eslint": {"--max-warnings=0"},
    "typecheck": set(), "build": set(), "next-build": set(), "node-test": set(),
}


# Test runners whose exit status alone cannot prove that tests executed.
TEST_PROFILES = {"vitest", "playwright", "node-test"}


def reporter_args(profile, args, report):
    """Add a machine-readable report written outside the workspace."""
    if profile == "vitest":
        return args + ["--reporter=json", f"--outputFile.json={report}"], None
    if profile == "playwright":
        chosen = [a.split("=", 1)[1] for a in args if a.startswith("--reporter=")] or ["list"]
        kept = [a for a in args if not a.startswith("--reporter=")]
        return kept + [f"--reporter={chosen[-1]},json"], {"PLAYWRIGHT_JSON_OUTPUT_NAME": str(report)}
    reporter = Path(__file__).with_name("node_test_report.mjs").resolve().as_uri()
    return [f"--test-reporter={reporter}", f"--test-reporter-destination={report}"] + args, None


def report_counts(profile, report):
    from .gates import consistent_counts
    try:
        data = json.loads(Path(report).read_text(encoding="utf-8"))
        if profile == "node-test":
            # Written by node_test_report.mjs; placeholders are files that registered no test.
            if set(data) != {"total", "skipped", "failed", "placeholders"} or type(data["placeholders"]) is not int or data["placeholders"] < 0:
                return None
            counts = {key: data[key] for key in ("total", "skipped", "failed")}
        elif profile == "vitest":
            parts = [data[key] for key in ("numPassedTests", "numFailedTests", "numPendingTests", "numTodoTests")]
            if any(type(value) is not int for value in parts + [data["numTotalTests"]]) or sum(parts) != data["numTotalTests"]:
                return None
            counts = {"total": data["numTotalTests"], "skipped": data["numPendingTests"] + data["numTodoTests"], "failed": data["numFailedTests"]}
        else:
            stats = {key: data["stats"][key] for key in ("expected", "unexpected", "flaky", "skipped")}
            # Validate each counter before summing: bool is an int subclass and would sum silently.
            if any(type(value) is not int or value < 0 for value in stats.values()):
                return None
            counts = {"total": sum(stats.values()), "skipped": stats["skipped"], "failed": stats["unexpected"]}
    except (OSError, ValueError, KeyError, TypeError):
        return None
    return consistent_counts(counts)


def validate_gate(gate):
    from .planner import relative
    profile = gate["profile"]
    if not isinstance(profile, str) or profile not in PROFILES:
        raise HarnessError("Unknown Node test profile")
    relative(gate.get("cwd", "."))
    args = gate.get("args", [])
    if not isinstance(args, list) or len(args) > 32:
        raise HarnessError("Node args must be an array of at most 32 entries")
    for argument in args:
        if not isinstance(argument, str) or not argument or "\x00" in argument:
            raise HarnessError("Invalid Node argument")
        if argument.startswith("-"):
            if argument not in FLAGS[profile]:
                raise HarnessError("Node option is not allowlisted")
        elif profile in {"build", "next-build", "typecheck"}:
            raise HarnessError("Select the project with cwd for this profile")
        else:
            relative(argument)


def evaluate_node(gate, workspace, allowed_profiles=None):
    profile = gate["profile"]
    if allowed_profiles is not None and profile not in allowed_profiles:
        return {"status": "blocked", "reason": "profile_not_authorized"}
    node = shutil.which("node")
    if not node or Path(node).suffix.lower() in {".cmd", ".bat", ".ps1"}:
        return {"status": "blocked", "reason": "node_unavailable"}
    cwd = confined_file(workspace, gate.get("cwd", "."))
    if not cwd.is_dir():
        return {"status": "blocked", "reason": "cwd_missing"}
    args = gate.get("args", [])
    for argument in args:
        if not argument.startswith("-"):
            confined_file(cwd, argument)
    package, binary, mandatory = PROFILES[profile]
    if package:
        manifest = confined_file(workspace, str((cwd / "node_modules" / package / "package.json").relative_to(Path(workspace))).replace("\\", "/"))
        if not manifest.is_file():
            return {"status": "blocked", "reason": "tool_not_installed"}
        try:
            data = json.loads(manifest.read_text(encoding="utf-8"))
            entry = data["bin"] if isinstance(data["bin"], str) else data["bin"][binary]
            from .planner import relative
            relative(entry)
            script = (manifest.parent / entry).resolve()
            if not script.is_relative_to(manifest.parent) or not script.is_file():
                raise ValueError()
        except (ValueError, KeyError, TypeError):
            return {"status": "blocked", "reason": "invalid_tool_manifest"}
        command = [node, str(script), *mandatory, *args]
        if profile == "eslint" and not args:
            command.append(".")
    else:
        if not args or any(not confined_file(cwd, arg).is_file() for arg in args):
            return {"status": "blocked", "reason": "test_files_missing"}
        command = [node, *mandatory, *args]
    if profile not in TEST_PROFILES:
        # Lint, typecheck and build are checks, not test runs: exit status is the evidence.
        evidence, _ = process(command, cwd, gate["timeout_seconds"])
        status = "passed" if evidence["exit_code"] == 0 and not evidence["timeout"] else "failed"
        if not evidence["termination_confirmed"]:
            status = "blocked"
        return {"status": status, "profile": profile, **evidence}
    from .gates import test_status
    with tempfile.TemporaryDirectory(prefix="engos-report-") as reports:
        report = Path(reports) / "report.json"
        split = 2 if package else 1
        extra, env = reporter_args(profile, command[split + len(mandatory):], report)
        command = command[:split + len(mandatory)] + extra
        evidence, _ = process(command, cwd, gate["timeout_seconds"], env={**os.environ, **env} if env else None)
        counts = report_counts(profile, report)
    status, reason = test_status(evidence, counts)
    result = {"status": status, "profile": profile, **evidence, "tests": counts}
    if reason:
        result["reason"] = reason
    return result
