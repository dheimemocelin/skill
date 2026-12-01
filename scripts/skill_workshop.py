#!/usr/bin/env python3
"""Skill Workshop: local papercut reports for evidence-based skill maintenance (stdlib only).

  new   --skill NAME --agent AGENT --title TEXT [--model M] [--dir DIR]
        Create a papercut from the template, with version, date and operating system filled in.
  check [FILES...] [--dir DIR]
        Validate fields, the improvement-flow gates and sanitization. Exit 1 on any error.
  status [--dir DIR]
        One line per papercut: id, skill, state, regression link.

Flow: observed -> reproduced -> fixed -> evaluated -> approved -> released. Each state needs the evidence of
the previous steps. Approval must come from a person. This tool only reads and writes papercut files: it never
edits skills, sends data anywhere or publishes anything.
"""
from __future__ import annotations

import argparse
import datetime
import platform
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DIR = ROOT / "workshop" / "papercuts"
HISTORY = ROOT / "workshop" / "history.md"
SKILLS = sorted(p.name for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").is_file())
STATES = ["observed", "reproduced", "fixed", "evaluated", "approved", "released"]
FIELDS = ["Skill", "Version", "Agent", "Model", "Environment", "Date", "State", "Expected", "Observed",
          "Evidence", "Reproduction", "Suggested fix", "Regression", "Evaluation", "Approved by", "Released in"]
GATES = {"reproduced": ["Reproduction"], "fixed": ["Regression"], "evaluated": ["Evaluation"],
         "approved": ["Approved by"], "released": ["Released in"]}
NOT_HUMAN = re.compile(r"(?i)^(agent|ai|bot|claude|codex|gpt|chatgpt|copilot|auto(mated|matic)?)\b")

# Sanitization: block secrets and personal identifiers. Placeholders such as <TOKEN> are fine.
SENSITIVE = [
    ("private key", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("access token", re.compile(r"\b(AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9_-]{20,}|xox[abpr]-[A-Za-z0-9-]{10,})")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.eyJ[A-Za-z0-9_-]{10,}")),
    ("credential assignment", re.compile(
        r"(?i)\b(password|passwd|senha|secret|token|api[_-]?key)\b\s*[:=]\s*(?![<\s*]|\$\{|\$[A-Z_]|none\b|redacted)\S{4,}")),
    ("connection string with password", re.compile(r"\b[a-z+]+://[^/\s:@]+:[^@\s<]{3,}@")),
    ("e-mail address", re.compile(r"\b[A-Za-z0-9._%+-]+@(?!example\.(?:com|org)\b)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")),
    ("CPF", re.compile(r"\b\d{3}\.\d{3}\.\d{3}-\d{2}\b")),
    ("CNPJ", re.compile(r"\b\d{2}\.\d{3}\.\d{3}/\d{4}-\d{2}\b")),
    ("phone number", re.compile(r"(?<!\d)(\+?55\s?)?\(?\d{2}\)?\s?9?\d{4}-\d{4}(?!\d)")),
    ("card number", re.compile(r"(?<!\d)(?:\d{4}[ -]){3}\d{4}(?!\d)")),
]


def release_version() -> str:
    for line in (ROOT / "CHANGELOG.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"## (\d+\.\d+\.\d+)", line)
        if m:
            return f"v{m.group(1)}"
    return "unknown"


def parse(path: Path) -> dict[str, str]:
    fields: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^- \*\*(.+?):\*\*\s*(.*)$", line)
        if m and m.group(1) in FIELDS:
            fields[m.group(1)] = m.group(2).strip()
    return fields


def regression_exists(link: str) -> bool:
    """Accept `tests/file.py::Name` (class or function present) or `scenario:<name>` (an eval scenario)."""
    if link.startswith("scenario:"):
        return (ROOT / "examples" / "evaluation" / "scenarios" / link.split(":", 1)[1].strip()).is_dir()
    path, _, name = link.partition("::")
    target = ROOT / path.strip()
    if not target.is_file() or not target.resolve().is_relative_to(ROOT):
        return False
    return not name or re.search(rf"\b(class|def)\s+{re.escape(name.strip())}\b", target.read_text(encoding="utf-8")) is not None


def sensitive_hits(text: str) -> list[str]:
    return [label for label, pattern in SENSITIVE if pattern.search(text)]


def check_file(path: Path) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    f = parse(path)
    where = path.name
    for label in sensitive_hits(text):
        errors.append(f"{where}: contains a possible {label}; remove it or use a placeholder such as <TOKEN>")
    for key in ("Skill", "Version", "Agent", "Environment", "Date", "State", "Expected", "Observed", "Evidence"):
        if not f.get(key):
            errors.append(f"{where}: '{key}' is required")
    if f.get("Skill") and f["Skill"] not in SKILLS:
        errors.append(f"{where}: unknown skill '{f['Skill']}'")
    state = f.get("State", "")
    if state not in STATES:
        errors.append(f"{where}: State must be one of {', '.join(STATES)}")
        return errors
    for gate_state, keys in GATES.items():
        if STATES.index(state) >= STATES.index(gate_state):
            for key in keys:
                if not f.get(key):
                    errors.append(f"{where}: state '{state}' requires '{key}'")
    if STATES.index(state) >= STATES.index("fixed") and f.get("Regression") and not regression_exists(f["Regression"]):
        errors.append(f"{where}: regression link '{f['Regression']}' does not resolve to a test or scenario")
    if f.get("Approved by") and NOT_HUMAN.match(f["Approved by"]):
        errors.append(f"{where}: approval must name a person or role, not an agent")
    if state == "released":
        version = f.get("Released in", "").lstrip("v")
        if not re.search(rf"^## {re.escape(version)}\b", (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"), re.M):
            errors.append(f"{where}: 'Released in' must match a CHANGELOG release")
        pc_id = path.stem.split("-", 2)[:2]
        if HISTORY.is_file() and "-".join(pc_id) not in HISTORY.read_text(encoding="utf-8"):
            errors.append(f"{where}: released papercuts must be listed in workshop/history.md")
    return errors


def papercuts(directory: Path) -> list[Path]:
    return sorted(p for p in directory.glob("PC-*.md")) if directory.is_dir() else []


def cmd_new(args) -> int:
    if args.skill not in SKILLS:
        print(f"unknown skill {args.skill!r}; choose one of: {', '.join(SKILLS)}")
        return 1
    directory = Path(args.dir)
    directory.mkdir(parents=True, exist_ok=True)
    numbers = [int(m.group(1)) for p in papercuts(directory) if (m := re.match(r"PC-(\d+)", p.name))]
    pc_id = f"PC-{max(numbers, default=0) + 1:04d}"
    slug = re.sub(r"[^a-z0-9]+", "-", args.title.lower()).strip("-")[:40] or "papercut"
    path = directory / f"{pc_id}-{slug}.md"
    values = {"Skill": args.skill, "Version": release_version(), "Agent": args.agent, "Model": args.model or "",
              "Environment": f"{platform.system()} {platform.release().split('-')[0]}",
              "Date": datetime.date.today().isoformat(), "State": "observed"}
    lines = [f"# {pc_id}: {args.title}", ""]
    lines += [f"- **{k}:** {values.get(k, '')}".rstrip() for k in FIELDS]
    lines += ["", "## Notes", "", "Sanitized excerpts only: no credentials, personal data or confidential business data.", ""]
    path.write_text("\n".join(lines), encoding="utf-8")
    print(f"created {path}")
    return 0


def cmd_check(args) -> int:
    files = [Path(f) for f in args.files] or papercuts(Path(args.dir))
    errors = [e for f in files for e in check_file(f)]
    for e in errors:
        print(f"ERROR {e}")
    print(f"checked {len(files)} papercut(s): {'ok' if not errors else f'{len(errors)} error(s)'}")
    return 1 if errors else 0


def cmd_status(args) -> int:
    for path in papercuts(Path(args.dir)):
        f = parse(path)
        print(f"{path.stem[:7]}  {f.get('Skill', '?'):22} {f.get('State', '?'):11} {f.get('Regression') or '-'}")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    new = sub.add_parser("new")
    new.add_argument("--skill", required=True)
    new.add_argument("--agent", required=True)
    new.add_argument("--title", required=True)
    new.add_argument("--model")
    new.add_argument("--dir", default=str(DEFAULT_DIR))
    chk = sub.add_parser("check")
    chk.add_argument("files", nargs="*")
    chk.add_argument("--dir", default=str(DEFAULT_DIR))
    st = sub.add_parser("status")
    st.add_argument("--dir", default=str(DEFAULT_DIR))
    args = parser.parse_args(argv)
    return {"new": cmd_new, "check": cmd_check, "status": cmd_status}[args.command](args)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
