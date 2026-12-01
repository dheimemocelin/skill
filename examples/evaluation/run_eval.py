"""Reproducible A/B/C evaluation scenarios for Engineering OS skills.

Variants:  A = no skills,  B = skills from a Git ref (default: the stable tag),  C = skills from this checkout.

Commands (standard library only; nothing here calls a model):
  self-test                       Each checker must fail on the untouched fixture and pass on the reference solution.
  prepare <scenario> <A|B|C> <dir> [--ref TAG]
                                  Create a workspace: the fixture, task.md, and the variant's skills in
                                  .claude/skills and .agents/skills. Run your agent there with task.md as the prompt.
  check <scenario> <dir>          Grade a workspace and print a JSON result.
  context [--ref TAG]             Measure the instruction text each variant can load (words and characters).
"""
import json
import shutil
import subprocess
import sys
import tarfile
import tempfile
from io import BytesIO
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCENARIOS = HERE / "scenarios"
STABLE = "v2.1.1"


def scenario_names():
    return sorted(p.name for p in SCENARIOS.iterdir() if (p / "check.py").is_file())


def check(name, workspace):
    out = subprocess.run([sys.executable, "-I", str(SCENARIOS / name / "check.py"), str(workspace)],
                         capture_output=True, text=True, timeout=120)
    try:
        return json.loads(out.stdout.strip().splitlines()[-1])
    except (IndexError, ValueError):
        return {"scenario": name, "passed": False, "score": 0.0, "error": out.stderr[-500:]}


def skills_from_ref(ref, dest):
    data = subprocess.run(["git", "archive", "--format=tar", ref, "skills"], cwd=ROOT,
                          capture_output=True, check=True).stdout
    with tarfile.open(fileobj=BytesIO(data)) as tar, tempfile.TemporaryDirectory() as tmp:
        tar.extractall(tmp, filter="data")
        shutil.copytree(Path(tmp, "skills"), dest)


def install_skills(variant, workspace, ref):
    if variant == "A":
        return
    for target in (".claude/skills", ".agents/skills"):
        dest = workspace / target
        if variant == "B":
            skills_from_ref(ref, dest)
        else:
            shutil.copytree(ROOT / "skills", dest)


def prepare(name, variant, workspace, ref):
    workspace = Path(workspace)
    if workspace.exists() and any(workspace.iterdir()):
        sys.exit(f"refusing to use non-empty directory: {workspace}")
    shutil.copytree(SCENARIOS / name / "fixture", workspace, dirs_exist_ok=True)
    shutil.copy(SCENARIOS / name / "task.md", workspace / "TASK.md")
    install_skills(variant, workspace, ref)
    subprocess.run(["git", "init", "-q"], cwd=workspace, check=True)
    print(f"prepared {name} variant {variant} in {workspace}; prompt: TASK.md")


def self_test():
    ok = True
    for name in scenario_names():
        with tempfile.TemporaryDirectory() as raw, tempfile.TemporaryDirectory() as ref:
            shutil.copytree(SCENARIOS / name / "fixture", raw, dirs_exist_ok=True)
            shutil.copytree(SCENARIOS / name / "fixture", ref, dirs_exist_ok=True)
            shutil.copytree(SCENARIOS / name / "reference", ref, dirs_exist_ok=True)
            before, after = check(name, raw), check(name, ref)
        good = not before.get("passed") and after.get("passed")
        ok &= bool(good)
        print(f"{'ok ' if good else 'BAD'} {name}: fixture score {before.get('score', 0):.2f} (must fail), "
              f"reference score {after.get('score', 0):.2f} (must pass)")
    return ok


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


def main(argv):
    ref = argv[argv.index("--ref") + 1] if "--ref" in argv else STABLE
    args = [a for i, a in enumerate(argv) if a != "--ref" and (i == 0 or argv[i - 1] != "--ref")]
    if args[:1] == ["self-test"]:
        sys.exit(0 if self_test() else 1)
    if args[:1] == ["prepare"] and len(args) == 4 and args[2] in "ABC":
        return prepare(args[1], args[2], args[3], ref)
    if args[:1] == ["check"] and len(args) == 3:
        print(json.dumps(check(args[1], Path(args[2]).resolve())))
        return
    if args[:1] == ["context"]:
        return context(ref)
    sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
