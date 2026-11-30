"""Allowlisted local Node tool profiles. No package install, npm shell or npx."""

import json
import os
from pathlib import Path
import shutil
import tempfile
from xml.etree import ElementTree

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
    return ["--test-reporter=junit", f"--test-reporter-destination={report}"] + args, None


def report_counts(profile, report, files=()):
    try:
        if profile == "node-test":
            total = skipped = failed = 0
            for case in ElementTree.parse(report).getroot().iter("testcase"):
                # A file that registers no test is reported as one case named after the file.
                # Node 22 omits the `file` attribute, so compare with the files passed to the gate too.
                names = {Path(f).name for f in files} | ({Path(case.get("file")).name} if case.get("file") else set())
                if len(case) == 0 and Path(case.get("name") or "").name in names:
                    continue
                total += 1
                skipped += case.find("skipped") is not None
                failed += case.find("failure") is not None or case.find("error") is not None
            return {"total": total, "skipped": skipped, "failed": failed}
        data = json.loads(Path(report).read_text(encoding="utf-8"))
        if profile == "vitest":
            counts = {"total": data["numTotalTests"], "skipped": data["numPendingTests"] + data["numTodoTests"], "failed": data["numFailedTests"]}
        else:
            stats = data["stats"]
            counts = {"total": stats["expected"] + stats["unexpected"] + stats["flaky"] + stats["skipped"], "skipped": stats["skipped"], "failed": stats["unexpected"]}
    except (OSError, ValueError, KeyError, TypeError, ElementTree.ParseError):
        return None
    if any(type(value) is not int or value < 0 for value in counts.values()):
        return None
    return counts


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
        report = Path(reports) / ("report.xml" if profile == "node-test" else "report.json")
        split = 2 if package else 1
        extra, env = reporter_args(profile, command[split + len(mandatory):], report)
        command = command[:split + len(mandatory)] + extra
        evidence, _ = process(command, cwd, gate["timeout_seconds"], env={**os.environ, **env} if env else None)
        counts = report_counts(profile, report, [a for a in args if not a.startswith("-")])
    status, reason = test_status(evidence, counts)
    result = {"status": status, "profile": profile, **evidence, "tests": counts}
    if reason:
        result["reason"] = reason
    return result
