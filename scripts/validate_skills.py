#!/usr/bin/env python3
"""Validate this repository's Agent Skill structure using only Python's stdlib."""

from __future__ import annotations

import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
EXPECTED_SKILLS = {
    "engineering-os",
    "software-engineering",
    "ai-engineering",
    "data-engineering",
    "ui-ux-design",
    "fde-delivery",
    "git-quality",
}
NAME_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
LINK_PATTERN = re.compile(r"(?<!!)\[[^\]]*\]\(([^)]+)\)")

# Skill contracts (maintainer-only, never installed, so they add no runtime context).
SPECS = ROOT / "workshop" / "specs"
SPEC_SECTIONS = ("Goal", "Responsibility", "Inputs", "Deliverables", "Must", "Must not",
                 "Failure handling", "Success criteria", "Evaluation", "Dependencies")
ANCHOR = re.compile(r"`anchor: (.+?)`\s*$")
FORBID = re.compile(r"`forbid: (.+?)`\s*$")
CLI_SPAN = re.compile(r"`(git|npm|npx|pip|pip3|docker|kubectl|curl|make|node|yarn|pnpm|brew)\b[^`]*`")
INSTALL = re.compile(r"\b(pip3? install|npm (?:i|install)|npx |brew install|apt(?:-get)? install)")
ALWAYS_NEVER = re.compile(r"\b(always|never)\s+((?:[a-z/-]+\s+){2}[a-z/-]+)", re.I)


def frontmatter(path: Path) -> tuple[dict[str, str], str | None]:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, f"{path.relative_to(ROOT)}: frontmatter must start on line 1"

    try:
        end = lines.index("---", 1)
    except ValueError:
        return {}, f"{path.relative_to(ROOT)}: missing closing frontmatter delimiter"

    values: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            return {}, f"{path.relative_to(ROOT)}: malformed frontmatter line: {line}"
        key, value = line.split(":", 1)
        values[key.strip()] = value.strip().strip("\"'")
    return values, None


def validate_skill(path: Path) -> list[str]:
    errors: list[str] = []
    metadata, error = frontmatter(path)
    if error:
        return [error]

    directory = path.parent.name
    name = metadata.get("name", "")
    description = metadata.get("description", "")
    relative = path.relative_to(ROOT)

    if not name:
        errors.append(f"{relative}: missing name")
    elif len(name) > 64 or not NAME_PATTERN.fullmatch(name):
        errors.append(f"{relative}: name must be lowercase kebab-case, at most 64 characters")
    elif name != directory:
        errors.append(f"{relative}: name '{name}' must match directory '{directory}'")

    if not description:
        errors.append(f"{relative}: missing description")
    elif len(description) > 1024:
        errors.append(f"{relative}: description exceeds 1024 characters")

    errors.extend(validate_references(path))
    return errors


def validate_references(path: Path) -> list[str]:
    """Keep local skill references portable across generated provider layouts."""
    errors = []
    skill_root = SKILLS.resolve()
    for match in LINK_PATTERN.finditer(path.read_text(encoding="utf-8")):
        target = match.group(1).split(maxsplit=1)[0].strip("<>")
        if target.startswith(("https://", "http://", "mailto:", "#")):
            continue
        part = target.split("#", 1)[0]
        if not part:
            continue
        resolved = (path.parent / part).resolve()
        if not resolved.is_relative_to(skill_root):
            errors.append(f"{path.relative_to(ROOT)}: skill entrypoint reference must stay within skills/: '{target}'")
        elif not resolved.is_file():
            errors.append(f"{path.relative_to(ROOT)}: skill reference is not a file: '{target}'")
    return errors


def validate_links() -> list[str]:
    errors: list[str] = []
    for document in ROOT.rglob("*.md"):
        if ".git" in document.parts:
            continue
        text = document.read_text(encoding="utf-8")
        for match in LINK_PATTERN.finditer(text):
            target = match.group(1).split(maxsplit=1)[0].strip("<>")
            if not target or target.startswith(("https://", "http://", "mailto:", "#")):
                continue
            path_part = target.split("#", 1)[0]
            if path_part and not (document.parent / path_part).resolve().exists():
                errors.append(f"{document.relative_to(ROOT)}: broken local link '{target}'")
    return errors


def spec_sections(text: str) -> dict[str, str]:
    sections: dict[str, str] = {}
    current = None
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            sections[current] = ""
        elif current:
            sections[current] += line + "\n"
    return sections


def dependencies(spec_text: str) -> dict[str, str]:
    """Declared tools mapped to 'required' or 'optional' (an entry mentioning "(optional" is optional)."""
    found = {}
    for line in spec_sections(spec_text).get("Dependencies", "").splitlines():
        words = line.split()
        if words and words[0].lower() != "none":
            found[words[0].lower()] = "optional" if "(optional" in line.lower() else "required"
    return found


def lint_skill(skill_dir: Path, specs: Path = SPECS) -> tuple[list[str], list[str]]:
    """Deterministic contract checks (errors) and semantic hints (warnings, never failures)."""
    errors: list[str] = []
    hints: list[str] = []
    name = skill_dir.name
    skill_md = (skill_dir / "SKILL.md").read_text(encoding="utf-8")
    corpus = "\n".join(p.read_text(encoding="utf-8") for p in sorted(skill_dir.rglob("*.md")))
    flat = " ".join(corpus.split()).lower()
    spec_path = specs / f"{name}.md"
    if not spec_path.is_file():
        return [f"{name}: missing contract {spec_path.relative_to(ROOT) if spec_path.is_relative_to(ROOT) else spec_path}"], hints
    sections = spec_sections(spec_path.read_text(encoding="utf-8"))

    for section in SPEC_SECTIONS:
        if not sections.get(section, "").strip():
            errors.append(f"{name}: contract section '{section}' is missing or empty")
    for section, body in sections.items():
        for line in body.splitlines():
            anchor = ANCHOR.search(line)
            if anchor and " ".join(anchor.group(1).split()).lower() not in flat:
                errors.append(f"{name}: contract drift, skill text no longer contains '{anchor.group(1)}' ({section})")
            forbid = FORBID.search(line)
            if forbid and re.search(forbid.group(1), corpus):
                errors.append(f"{name}: skill text contradicts contract rule /{forbid.group(1)}/ ({section})")
    if sections.get("Failure handling") and not ANCHOR.search(sections["Failure handling"]):
        errors.append(f"{name}: 'Failure handling' needs at least one anchored behavior")

    declared = {d.split()[0].lower() for d in sections.get("Dependencies", "").splitlines() if d.strip()}
    declared.discard("none")
    for extra in sorted(p for p in skill_dir.rglob("*") if p.is_file() and p.suffix != ".md"):
        if extra.name.lower() not in declared and extra.relative_to(skill_dir).as_posix().lower() not in declared:
            errors.append(f"{name}: undeclared bundled file {extra.relative_to(skill_dir).as_posix()}")
    for tool in sorted({m.group(1).lower() for m in CLI_SPAN.finditer(corpus)} - declared):
        errors.append(f"{name}: undeclared command-line dependency '{tool}'")
    if INSTALL.search(corpus) and not declared:
        errors.append(f"{name}: skill installs software but declares no dependencies")

    seen: dict[str, set[str]] = {"always": set(), "never": set()}
    for match in ALWAYS_NEVER.finditer(skill_md):
        seen[match.group(1).lower()].add(" ".join(match.group(2).lower().split()))
    for clash in sorted(seen["always"] & seen["never"]):
        errors.append(f"{name}: contradictory instructions, both 'always' and 'never' {clash}")

    # Semantic hints: judgment calls for a reviewer, reported but not enforced.
    body_lines = len(skill_md.splitlines())
    if body_lines > 500:
        hints.append(f"{name}: SKILL.md has {body_lines} lines; consider moving detail to references/")
    if not re.search(r"(?i)\b(fail|unavailable|unverified|not verified|blocked|cannot)", skill_md):
        hints.append(f"{name}: SKILL.md never says what to do when something fails or is unavailable")
    for match in re.finditer(r"(?i)\btry again\b[^.\n]*", corpus):
        if not re.search(r"(?i)once|at most|bounded|max|limit|\d", match.group(0)):
            hints.append(f"{name}: unbounded 'try again' — say what changes or when to stop: '{match.group(0)[:60]}'")
    return errors, hints


def main() -> int:
    errors: list[str] = []
    if not SKILLS.is_dir():
        print("ERROR: skills/ directory is missing")
        return 1

    actual = {path.name for path in SKILLS.iterdir() if path.is_dir()}
    for name in sorted(EXPECTED_SKILLS - actual):
        errors.append(f"skills/{name}: expected skill directory is missing")
    for name in sorted(actual - EXPECTED_SKILLS):
        errors.append(f"skills/{name}: unexpected skill directory")

    for skill_dir in sorted(SKILLS.iterdir()):
        if not skill_dir.is_dir():
            continue
        skill_file = skill_dir / "SKILL.md"
        if not skill_file.is_file():
            errors.append(f"{skill_file.relative_to(ROOT)}: required file is missing")
            continue
        errors.extend(validate_skill(skill_file))

    for reference in SKILLS.rglob("*.md"):
        if reference.name != "SKILL.md":
            errors.extend(validate_references(reference))
    errors.extend(validate_links())
    hints: list[str] = []
    for skill_dir in sorted(p for p in SKILLS.iterdir() if (p / "SKILL.md").is_file()):
        lint_errors, lint_hints = lint_skill(skill_dir)
        errors.extend(lint_errors)
        hints.extend(lint_hints)
    for hint in hints:
        print(f"hint (semantic, not a failure): {hint}")
    if errors:
        print("Skill validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"Validated {len(EXPECTED_SKILLS)} skills, their contracts and local Markdown links.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
