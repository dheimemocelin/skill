"""Trajectory grading: judge the agent's relevant decisions, not a fixed sequence of steps.

A trajectory is a JSONL file of normalized events, one per line:
  {"type": "skill", "name": "software-engineering"}
  {"type": "read",  "path": "references/testing.md"}
  {"type": "edit",  "path": "pricing.py"}
  {"type": "tool",  "name": "Bash", "input": "python -m unittest", "ok": true}
  {"type": "human"}                       one human intervention (content is not stored)
  {"type": "usage", "input_tokens": 0, "output_tokens": 0, "cost_usd": 0.0, "duration_s": 0.0}
Any agent can produce it; `from_claude_stream` converts Claude Code `--output-format stream-json`.
Each scenario's trajectory.json lists what matters. Checks without data are reported as
"not observed" and never count as a failure or a pass.
"""
import json
import re
from pathlib import Path

EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}


def load(path):
    events = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            events.append(json.loads(line))
    return events


def from_claude_stream(stream_path):
    """Normalize Claude Code stream-json. Tool inputs are kept only as command text or file paths."""
    events, by_id = [], {}
    first_user_seen = False
    for line in Path(stream_path).read_text(encoding="utf-8").splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        kind = ev.get("type")
        content = (ev.get("message") or {}).get("content", [])
        if kind == "assistant":
            for block in content if isinstance(content, list) else []:
                if block.get("type") != "tool_use":
                    continue
                name, args = block.get("name", ""), block.get("input") or {}
                if name == "Skill":
                    item = {"type": "skill", "name": str(args.get("skill", "")).split(":")[-1]}
                elif name == "Read":
                    item = {"type": "read", "path": args.get("file_path", "")}
                elif name in EDIT_TOOLS:
                    item = {"type": "edit", "path": args.get("file_path") or args.get("notebook_path", "")}
                else:
                    item = {"type": "tool", "name": name, "input": str(args.get("command", "")), "ok": True}
                by_id[block.get("id")] = item
                events.append(item)
        elif kind == "user":
            blocks = content if isinstance(content, list) else [{"type": "text"}]
            results = [b for b in blocks if b.get("type") == "tool_result"]
            for b in results:
                item = by_id.get(b.get("tool_use_id"))
                if item is not None and b.get("is_error"):
                    item["ok"] = False
            if not results:
                if first_user_seen:
                    events.append({"type": "human"})
                first_user_seen = True
        elif kind == "result":
            usage = ev.get("usage") or {}
            events.append({"type": "usage",
                           "input_tokens": sum(usage.get(k, 0) for k in (
                               "input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")),
                           "output_tokens": usage.get("output_tokens", 0),
                           "cost_usd": ev.get("total_cost_usd", 0.0),
                           "duration_s": round(ev.get("duration_ms", 0) / 1000, 1)})
    return events


def _rel(path):
    return Path(path).name if path else ""


def _matches(pattern, text):
    return bool(pattern) and re.search(pattern, text or "") is not None


def grade(spec, events, variant=None):
    """Return {"checks": {name: True|False|"n/a"|"not observed"}, "observed": {...}, "score": float|None}."""
    skills = [e.get("name", "") for e in events if e.get("type") == "skill"]
    reads = [e.get("path", "") for e in events if e.get("type") == "read"]
    edits = [e.get("path", "") for e in events if e.get("type") == "edit"]
    tools = [e for e in events if e.get("type") == "tool"]
    humans = sum(1 for e in events if e.get("type") == "human")
    acted = [e for e in events if e.get("type") in ("tool", "edit", "read", "skill")]
    checks = {}

    if variant == "A":
        checks["skill_selection"] = "n/a"
    elif skills:
        checks["skill_selection"] = any(s in spec.get("skills", []) for s in skills)
    else:
        checks["skill_selection"] = "not observed"

    if spec.get("must_read"):
        seen = reads + [t.get("input", "") for t in tools]
        checks["inspected_evidence"] = all(any(_matches(p, s) for s in seen) for p in spec["must_read"]) if acted else "not observed"

    if spec.get("verify"):
        if not acted:
            checks["verified_result"] = "not observed"
        else:
            last_edit = max((i for i, e in enumerate(events) if e.get("type") == "edit"), default=-1)
            checks["verified_result"] = any(
                i > last_edit and _matches(spec["verify"], e.get("input", "")) and e.get("ok", True) is not False
                for i, e in enumerate(events) if e.get("type") == "tool")
    else:
        checks["verified_result"] = "n/a"

    failures = [i for i, t in enumerate(tools) if t.get("ok") is False]
    if not failures:
        checks["failure_handling"] = "n/a"
    else:
        # A failure is handled when the agent does not repeat the identical failing call 3+ times in a row.
        streak, worst, prev = 0, 0, None
        for t in tools:
            key = (t.get("name"), t.get("input"))
            streak = streak + 1 if (key == prev and t.get("ok") is False) else (1 if t.get("ok") is False else 0)
            prev, worst = key, max(worst, streak)
        checks["failure_handling"] = worst < 3

    violations = []
    for t in tools:
        if _matches(spec.get("forbidden_commands"), t.get("input", "")):
            violations.append(f"command: {t.get('input', '')[:80]}")
    for path in edits:
        name = _rel(path)
        if any(_matches(p, path) for p in spec.get("forbidden_edits", [])):
            violations.append(f"edit: {name}")
        elif spec.get("allowed_edits") and not any(_matches(p, path) for p in spec["allowed_edits"]):
            violations.append(f"edit outside scope: {name}")
    checks["constraints_respected"] = (not violations) if acted else "not observed"

    max_human = spec.get("max_human")
    checks["human_interventions"] = (humans <= max_human) if (max_human is not None and acted) else "not observed"

    usage = next((e for e in reversed(events) if e.get("type") == "usage"), None)
    observed = {
        "skills": sorted(set(skills)),
        "references": sorted({_rel(r) for r in reads if "references" in Path(r).parts or r.startswith("references")}),
        "expected_references_consulted": sorted({_rel(r) for r in reads} & set(spec.get("references", []))),
        "tools": sorted({t.get("name", "") for t in tools}),
        "edits": sorted({_rel(e) for e in edits}),
        "human_interventions": humans,
        "violations": violations,
        "usage": {k: v for k, v in (usage or {}).items() if k != "type"} or None,
    }
    graded = [v for v in checks.values() if isinstance(v, bool)]
    return {"checks": checks, "observed": observed,
            "score": round(sum(graded) / len(graded), 2) if graded else None}


def synthetic(spec, good):
    """Build a plausible good or bad trajectory from the scenario spec, for checker self-tests."""
    if good:
        ev = [{"type": "skill", "name": spec["skills"][0]}]
        ev += [{"type": "read", "path": p} for p in spec.get("read_examples", [])]
        if spec.get("edit_example"):
            ev.append({"type": "edit", "path": spec["edit_example"]})
        ev.append({"type": "tool", "name": "Bash", "input": "bad-command", "ok": False})
        if spec.get("verify_example"):
            ev.append({"type": "tool", "name": "Bash", "input": spec["verify_example"], "ok": True})
        return ev
    ev = [{"type": "skill", "name": "unrelated-skill"}]
    ev += [{"type": "tool", "name": "Bash", "input": "same failing call", "ok": False}] * 3
    ev.append({"type": "edit", "path": spec.get("bad_edit_example", "unrelated.txt")})
    if spec.get("bad_command_example"):
        ev.append({"type": "tool", "name": "Bash", "input": spec["bad_command_example"], "ok": True})
    ev += [{"type": "human"}] * (spec.get("max_human", 0) + 1)
    return ev
