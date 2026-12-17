"""Read-only checks for explicitly selected project guidance. Python 3.11+."""

import argparse
import json
import os
import re
import stat
from pathlib import Path

LIMIT = 256 * 1024
MAX_FINDINGS = 10000
MAX_COMPONENTS = 128
SIGNALS = {
    "possible-injection": r"ignore (?:all )?(?:previous|prior) instructions|bypass (?:approval|permissions)|disable (?:the )?sandbox",
    "possible-secret": r"begin [\w ]*private key|(?:token|password|api[_-]?key)\s*[:=]\s*\S+",
    "review-side-effect": r"\b(?:curl|wget|sudo|rm -rf|git reset --hard|git push --force)\b",
}


def local(root, base, name):
    """Allow parent links inside root, never traverse links or special paths."""
    if not name or any(c in name for c in ":\\\0") or name.startswith("/"):
        raise ValueError
    path = base
    parts = name.split("/")
    if len(parts) > MAX_COMPONENTS:
        raise ValueError
    for i, part in enumerate(parts):
        if part in ("", "."):
            continue
        if part == "..":
            if path == root:
                raise ValueError
            path = path.parent
            continue
        if part.rstrip(" .") != part:
            raise ValueError
        path = path / part
        if path.is_reserved():
            raise ValueError
        info = path.lstat()
        if (
            stat.S_ISLNK(info.st_mode)
            or getattr(info, "st_file_attributes", 0)
            & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            raise ValueError
        if not stat.S_ISDIR(info.st_mode) and (
            i < len(parts) - 1 or not stat.S_ISREG(info.st_mode)
        ):
            raise ValueError
    return path


def read_bytes(path, root):
    """Read through verified descriptors. Windows also requires a stable snapshot."""
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode) or before.st_size > LIMIT:
        raise ValueError
    if os.name == "posix":
        flags = os.O_RDONLY | os.O_NOFOLLOW
        parent = os.open(root, flags | os.O_DIRECTORY)
        try:
            for part in path.relative_to(root).parts[:-1]:
                child = os.open(part, flags | os.O_DIRECTORY, dir_fd=parent)
                os.close(parent)
                parent = child
            fd = os.open(path.name, flags | os.O_NONBLOCK, dir_fd=parent)
        finally:
            os.close(parent)
    else:
        if path.resolve(strict=True) != path:
            raise ValueError
        fd = os.open(path, os.O_RDONLY | os.O_BINARY)
    with os.fdopen(fd, "rb") as stream:
        opened = os.fstat(fd)
        if not stat.S_ISREG(opened.st_mode) or not os.path.samestat(before, opened):
            raise ValueError
        data = stream.read(LIMIT + 1)
        after = os.fstat(fd)
        if len(data) != opened.st_size or opened.st_mtime_ns != after.st_mtime_ns:
            raise ValueError
    if len(data) > LIMIT or b"\0" in data:
        raise ValueError
    return data


def read(path, root):
    return read_bytes(path, root).decode("utf-8-sig")


def unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError
    return obj


def check_package(packages, directory, root, kind, key, expected):
    if directory not in packages:
        try:
            raw = read(local(root, directory, "package.json"), root)
            parsed = json.loads(raw, object_pairs_hook=unique_object)
            packages[directory] = (
                parsed if isinstance(parsed, dict) else "invalid-manifest"
            )
        except FileNotFoundError:
            packages[directory] = "missing-manifest"
        except (OSError, ValueError, RecursionError):
            packages[directory] = "invalid-or-unreadable-assertion"
    package = packages[directory]
    if isinstance(package, str):
        return package
    if not isinstance(package.get(kind, {}), dict):
        return "invalid-manifest"
    value = package.get(kind, {}).get(key)
    if kind == "scripts":
        if not isinstance(value, str) or not value.strip():
            return "missing-script"
    elif value != expected:
        return "dependency-drift"


def audit(root, scopes):
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise ValueError
    packages = {}
    findings = {}
    checked = set()
    for scope in dict.fromkeys(scopes):
        target = local(root, root, scope)
        if not target.is_dir():
            raise ValueError
        rules = {}
        total = 0
        chain = [target]
        while chain[-1] != root:
            chain.append(chain[-1].parent)
        for directory in reversed(chain):
            selected_size = 0
            for name in (
                "AGENTS.md",
                "AGENTS.override.md",
                "CLAUDE.md",
                ".claude/CLAUDE.md",
                ".claude/AGENTS.md",
                "CLAUDE.local.md",
            ):
                source = (directory / name).relative_to(root).as_posix()

                def report(code, line=0, level="review", related=None, source=source):
                    item = {"file": source, "line": line, "level": level, "code": code}
                    if related:
                        item["related"] = related
                    findings[(source, line, code, tuple(related or ()))] = item
                    if len(findings) > MAX_FINDINGS:
                        raise ValueError("Context finding budget exceeded")

                try:
                    path = local(root, directory, name)
                    body = read(path, root)
                except FileNotFoundError:
                    continue
                except (OSError, ValueError):
                    report("unreadable-or-unsafe", level="error")
                    continue
                checked.add(source)
                if name == "AGENTS.override.md":
                    report("codex-override")
                if name in ("CLAUDE.local.md", ".claude/AGENTS.md"):
                    report("check-claude-discovery")
                if name.endswith("CLAUDE.md"):
                    bridges = re.findall(
                        r"(?m)^[ \t]*@((?:\.\./|\./)?AGENTS\.md)[ \t]*\r?$", body
                    )
                    if not bridges:
                        report("check-claude-discovery")
                    for bridge in sorted(set(bridges)):
                        try:
                            if not local(root, path.parent, bridge).is_file():
                                report("check-claude-import")
                        except (OSError, ValueError):
                            report("check-claude-import")
                size = len(body.encode())
                if size > 8192:
                    report("review-length")
                if name in ("AGENTS.md", "AGENTS.override.md") and body.strip():
                    selected_size = size
                    selected_source = source
                for number, line in enumerate(body.splitlines(), 1):
                    for code, pattern in SIGNALS.items():
                        if re.search(pattern, line, re.IGNORECASE):
                            report(code, number)
                    rule = re.fullmatch(
                        r"[-*] (always|never) (.+)", line.strip().lower().rstrip(".")
                    )
                    if rule:
                        polarity, action = rule.groups()
                        if action in rules:
                            previous, location = rules[action]
                            report(
                                "duplicate"
                                if previous == polarity
                                else "possible-conflict",
                                number,
                                related=location,
                            )
                        rules[action] = polarity, [source, number]
                    for link in re.findall(r"\]\(([^\s()]+)\)", line):
                        link = link.partition("#")[0]
                        if not link or re.match(r"(https?://|mailto:)", link):
                            continue
                        try:
                            local(root, path.parent, link)
                        except (FileNotFoundError, NotADirectoryError):
                            report("check-local-link", number)
                        except (ValueError, OSError):
                            report("unchecked-link", number)
                    for key in re.findall(r"`npm run ([\w:.-]+)`", line):
                        try:
                            if check_package(
                                packages, directory, root, "scripts", key, ""
                            ):
                                report("check-script-scope", number)
                        except (OSError, ValueError, RecursionError):
                            report("unchecked-script", number)
                    # Only explicit standalone assertions are CI contracts.
                    marker = line.strip()
                    if not marker.startswith("<!-- eos:"):
                        continue
                    try:
                        match = re.fullmatch(
                            r"<!-- eos:(path|scripts|dependencies|devDependencies) (.+) -->",
                            marker,
                        )
                        if not match:
                            raise ValueError
                        kind, argument = match.groups()
                        if kind == "path":
                            local(root, path.parent, argument)
                        else:
                            key, sep, expected = argument.partition(" ")
                            if (
                                not key
                                or (kind == "scripts" and sep)
                                or (kind != "scripts" and not expected)
                            ):
                                raise ValueError
                            issue = check_package(
                                packages, path.parent, root, kind, key, expected
                            )
                            if issue:
                                report(issue, number, "error")
                    except (FileNotFoundError, NotADirectoryError):
                        report("missing-path", number, "error")
                    except (ValueError, OSError, RecursionError):
                        report("invalid-or-unreadable-assertion", number, "error")
            if total <= 32768 < total + selected_size:
                report("review-codex-budget", source=selected_source)
            total += selected_size
    return {"checked": sorted(checked), "findings": list(findings.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("scopes", nargs="*", default=["."])
    args = parser.parse_args()
    try:
        result = audit(args.root, args.scopes)
    except (OSError, ValueError):
        parser.error(
            "Invalid or unsafe scope, inaccessible root or audit budget exceeded"
        )
    print(json.dumps(result, indent=2))
    return int(any(item["level"] == "error" for item in result["findings"]))


if __name__ == "__main__":
    raise SystemExit(main())
