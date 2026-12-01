"""Reproducible evaluation scenarios for Engineering OS skills: outcome, trajectory and ablation.

Variants:  A = no skills,  B = skills from a Git ref (default: the stable tag),  C = skills from this checkout,
           D = C with one instruction removed (--ablate skill:Heading  or  --ablate skill:references/file.md).

Commands (standard library only; nothing here calls a model):
  self-test                       Outcome checkers fail on the fixture and pass on the reference; trajectory
                                  graders accept a good synthetic trajectory and reject a bad one.
  prepare <scenario> <A|B|C|D> <dir> [--ref TAG] [--ablate SPEC]
                                  Create a workspace: the fixture, TASK.md, and the variant's skills in
                                  .claude/skills and .agents/skills. Run your agent there with TASK.md as the prompt.
  check <scenario> <dir> [--trajectory FILE] [--variant V] [--record FILE] [--ablate SPEC]
                                  Grade the outcome and, when a trajectory is given, the decisions. Prints JSON;
                                  --record appends the result to a JSONL file for `compare`.
  trajectory from-claude <stream.jsonl> <out.jsonl>
                                  Normalize a Claude Code `--output-format stream-json` log (see trajectory.py).
  compare <results.jsonl>         Pass rates per scenario and variant, and whether the data supports a claim.
  context [--ref TAG]             Measure the instruction text each variant can load (words and characters).
"""
import json
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
from collections import defaultdict
from io import BytesIO
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCENARIOS = HERE / "scenarios"
STABLE = "v2.3.0"
MIN_RUNS = 3  # per scenario and variant before any comparison is reported as evidence
sys.path.insert(0, str(HERE))
import trajectory  # noqa: E402


def scenario_names():
    return sorted(p.name for p in SCENARIOS.iterdir() if (p / "check.py").is_file())


def check(name, workspace):
    out = subprocess.run([sys.executable, "-I", str(SCENARIOS / name / "check.py"), str(workspace)],
                         capture_output=True, text=True, timeout=120)
    try:
        return json.loads(out.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        return {"scenario": name, "passed": False, "score": 0.0, "error": out.stderr[-500:]}


def trajectory_spec(name):
    return json.loads((SCENARIOS / name / "trajectory.json").read_text(encoding="utf-8"))


def skills_from_ref(ref, dest):
    data = subprocess.run(["git", "archive", "--format=tar", ref, "skills"], cwd=ROOT,
                          capture_output=True, check=True).stdout
    with tarfile.open(fileobj=BytesIO(data)) as tar, tempfile.TemporaryDirectory() as tmp:
        tar.extractall(tmp, filter="data")
        shutil.copytree(Path(tmp, "skills"), dest)


def remove_section(text, heading):
    """Drop a Markdown section (its heading line through the next heading of the same or higher level)."""
    lines, out, level = text.splitlines(keepends=True), [], None
    for line in lines:
        m = re.match(r"(#+)\s+(.*)", line)
        if m and level is not None and len(m.group(1)) <= level:
            level = None
        if m and level is None and m.group(2).strip().lower().startswith(heading.lower()):
            level = len(m.group(1))
            continue
        if level is None:
            out.append(line)
    if len(out) == len(lines):
        sys.exit(f"ablation target not found: {heading!r}")
    return "".join(out)


def ablate(skills_dir, spec):
    skill, _, target = spec.partition(":")
    folder = Path(skills_dir) / skill
    if not folder.is_dir() or not target:
        sys.exit("--ablate must look like skill:Heading or skill:references/file.md")
    if target.endswith(".md"):
        (folder / target).unlink()
    else:
        md = folder / "SKILL.md"
        md.write_text(remove_section(md.read_text(encoding="utf-8"), target), encoding="utf-8")


def install_skills(variant, workspace, ref, ablation=None):
    if variant == "A":
        return
    if variant == "D" and not ablation:
        sys.exit("variant D needs --ablate")
    for target in (".claude/skills", ".agents/skills"):
        dest = workspace / target
        if variant == "B":
            skills_from_ref(ref, dest)
        else:
            shutil.copytree(ROOT / "skills", dest)
            if variant == "D":
                ablate(dest, ablation)


def prepare(name, variant, workspace, ref, ablation=None):
    workspace = Path(workspace)
    if workspace.exists() and any(workspace.iterdir()):
        sys.exit(f"refusing to use non-empty directory: {workspace}")
    shutil.copytree(SCENARIOS / name / "fixture", workspace, dirs_exist_ok=True)
    shutil.copy(SCENARIOS / name / "task.md", workspace / "TASK.md")
    install_skills(variant, workspace, ref, ablation)
    subprocess.run(["git", "init", "-q"], cwd=workspace, check=True)
    print(f"prepared {name} variant {variant} in {workspace}; prompt: TASK.md")


def full_check(name, workspace, traj=None, variant=None):
    result = check(name, workspace)
    result["trajectory"] = (trajectory.grade(trajectory_spec(name), trajectory.load(traj), variant)
                            if traj else None)
    return result


def self_test():
    ok = True
    for name in scenario_names():
        with tempfile.TemporaryDirectory() as raw, tempfile.TemporaryDirectory() as ref:
            shutil.copytree(SCENARIOS / name / "fixture", raw, dirs_exist_ok=True)
            shutil.copytree(SCENARIOS / name / "fixture", ref, dirs_exist_ok=True)
            shutil.copytree(SCENARIOS / name / "reference", ref, dirs_exist_ok=True)
            before, after = check(name, raw), check(name, ref)
        spec = trajectory_spec(name)
        good = trajectory.grade(spec, trajectory.synthetic(spec, True), "C")
        bad = trajectory.grade(spec, trajectory.synthetic(spec, False), "C")
        outcome_ok = not before.get("passed") and after.get("passed")
        traj_ok = good["score"] == 1.0 and bad["score"] is not None and bad["score"] < 0.5
        passed = bool(outcome_ok and traj_ok)
        ok &= passed
        print(f"{'ok ' if passed else 'BAD'} {name}: fixture {before.get('score', 0):.2f} (must fail), "
              f"reference {after.get('score', 0):.2f} (must pass), "
              f"trajectory good {good['score']} / bad {bad['score']}")
    return ok


def record(path, name, variant, ablation, result):
    traj = result.get("trajectory") or {}
    row = {"scenario": name, "variant": variant or "?", "ablation": ablation, "passed": bool(result.get("passed")),
           "score": result.get("score"), "trajectory_score": traj.get("score"),
           "usage": (traj.get("observed") or {}).get("usage")}
    with open(path, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(row) + "\n")


def compare(path):
    rows = [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
    cells = defaultdict(list)
    for r in rows:
        key = r["variant"] + (f"[-{r['ablation']}]" if r.get("ablation") else "")
        cells[(r["scenario"], key)].append(r)
    variants = sorted({k for _, k in cells})
    scenarios = sorted({s for s, _ in cells})
    print("scenario".ljust(22) + "".join(v.ljust(22) for v in variants))
    for s in scenarios:
        line = s.ljust(22)
        for v in variants:
            runs = cells.get((s, v), [])
            if runs:
                rate = sum(r["passed"] for r in runs) / len(runs)
                ts = [r["trajectory_score"] for r in runs if r.get("trajectory_score") is not None]
                traj = f" t={sum(ts) / len(ts):.2f}" if ts else ""
                line += f"{rate:.0%} n={len(runs)}{traj}".ljust(22)
            else:
                line += "-".ljust(22)
        print(line)
    gaps = [f"{s}/{v}" for s in scenarios for v in variants if len(cells.get((s, v), [])) < MIN_RUNS]
    if gaps:
        print(f"\nNOT COMPARABLE: fewer than {MIN_RUNS} runs in {', '.join(gaps)}. "
              "Do not claim an improvement from these numbers.")
        return False
    print(f"\nComparable: every scenario has at least {MIN_RUNS} runs per variant. Report the differences with "
          "their run counts, and keep agent, model, settings and prompt identical across variants.")
    return True


def measure(skills_dir):
    rows = {}
    for skill in sorted(p for p in Path(skills_dir).iterdir() if (p / "SKILL.md").is_file()):
        text = (skill / "SKILL.md").read_text(encoding="utf-8")
        meta = text.split("---", 2)[1] if text.startswith("---") else ""
        refs = sorted((skill / "references").glob("*.md")) if (skill / "references").is_dir() else []
        ref_words = sum(len(r.read_text(encoding="utf-8").split()) for r in refs)
        rows[skill.name] = {"metadata_words": len(meta.split()), "skill_md_words": len(text.split()),
                            "references": len(refs), "reference_words": ref_words}
    return rows


def context(ref):
    with tempfile.TemporaryDirectory() as tmp:
        skills_from_ref(ref, Path(tmp, "skills"))
        result = {"A": {}, "B": measure(Path(tmp, "skills")), "C": measure(ROOT / "skills")}
    print(json.dumps({"ref": ref, "variants": result}, indent=1))


def options(argv, *names):
    found, rest, i = {}, [], 0
    while i < len(argv):
        if argv[i] in names and i + 1 < len(argv):
            found[argv[i]] = argv[i + 1]
            i += 2
        else:
            rest.append(argv[i])
            i += 1
    return found, rest


def main(argv):
    opts, args = options(argv, "--ref", "--ablate", "--trajectory", "--variant", "--record")
    ref = opts.get("--ref", STABLE)
    if args[:1] == ["self-test"]:
        sys.exit(0 if self_test() else 1)
    if args[:1] == ["prepare"] and len(args) == 4 and args[2] in ("A", "B", "C", "D"):
        return prepare(args[1], args[2], args[3], ref, opts.get("--ablate"))
    if args[:1] == ["check"] and len(args) == 3:
        result = full_check(args[1], Path(args[2]).resolve(), opts.get("--trajectory"), opts.get("--variant"))
        if opts.get("--record"):
            record(opts["--record"], args[1], opts.get("--variant"), opts.get("--ablate"), result)
        print(json.dumps(result))
        return
    if args[:2] == ["trajectory", "from-claude"] and len(args) == 4:
        events = trajectory.from_claude_stream(args[2])
        Path(args[3]).write_text("".join(json.dumps(e) + "\n" for e in events), encoding="utf-8")
        print(f"wrote {len(events)} events to {args[3]}")
        return
    if args[:1] == ["compare"] and len(args) == 2:
        compare(args[1])
        return
    if args[:1] == ["context"]:
        return context(ref)
    sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
