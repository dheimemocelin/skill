"""Skill contracts, linter, papercut workflow, trajectory grading and ablation (no model calls)."""
import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "examples" / "evaluation"))

from scripts import skill_workshop as workshop  # noqa: E402
from scripts import validate_skills as validator  # noqa: E402
import run_eval  # noqa: E402
import trajectory  # noqa: E402

SPEC = """# Spec: demo
## Goal
g
## Responsibility
r
## Inputs
i
## Deliverables
d
## Must
- Read tests. `anchor: read the tests`
## Must not
- Skip checks. `forbid: (?i)skip the checks`
## Failure handling
- Report failures. `anchor: report failures`
## Success criteria
s
## Evaluation
e
## Dependencies
none
"""
SKILL = "---\nname: demo\ndescription: Demo. Use when testing.\n---\nAlways read the tests first. Report failures.\n"


def make_skill(tmp, skill=SKILL, spec=SPEC, extra=None):
    folder = Path(tmp, "skills", "demo")
    folder.mkdir(parents=True)
    (folder / "SKILL.md").write_text(skill, encoding="utf-8")
    for name, text in (extra or {}).items():
        (folder / name).write_text(text, encoding="utf-8")
    specs = Path(tmp, "specs")
    specs.mkdir()
    if spec is not None:
        (specs / "demo.md").write_text(spec, encoding="utf-8")
    return folder, specs


class SkillLinterTest(unittest.TestCase):
    def test_repository_skills_satisfy_their_contracts(self):
        for skill in sorted((ROOT / "skills").iterdir()):
            errors, _ = validator.lint_skill(skill)
            self.assertEqual(errors, [], skill.name)

    def test_no_skill_has_a_required_dependency_except_git_quality(self):
        required = {}
        for spec in sorted((ROOT / "workshop" / "specs").glob("*.md")):
            deps = validator.dependencies(spec.read_text(encoding="utf-8"))
            required[spec.stem] = sorted(k for k, v in deps.items() if v == "required")
        self.assertEqual({k: v for k, v in required.items() if v}, {"git-quality": ["git"]})
        se = validator.dependencies((ROOT / "workshop/specs/software-engineering.md").read_text(encoding="utf-8"))
        self.assertEqual(se, {"git": "optional"})

    def test_contracts_live_outside_installed_skills(self):
        self.assertEqual(len(list((ROOT / "workshop" / "specs").glob("*.md"))), 7)
        self.assertEqual(list((ROOT / "skills").rglob("spec*.md")), [])

    def test_valid_demo_has_no_errors(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(validator.lint_skill(*make_skill(tmp))[0], [])

    def lint(self, **kwargs):
        with tempfile.TemporaryDirectory() as tmp:
            return validator.lint_skill(*make_skill(tmp, **kwargs))

    def test_missing_contract_and_incomplete_contract(self):
        self.assertIn("missing contract", self.lint(spec=None)[0][0])
        errors, _ = self.lint(spec=SPEC.replace("## Success criteria\ns\n", ""))
        self.assertTrue(any("Success criteria" in e for e in errors))

    def test_drift_contradiction_and_failure_handling(self):
        errors, _ = self.lint(skill=SKILL.replace("read the tests", "glance at code"))
        self.assertTrue(any("contract drift" in e for e in errors))
        errors, _ = self.lint(skill=SKILL + "If slow, skip the checks.\n")
        self.assertTrue(any("contradicts contract" in e for e in errors))
        errors, _ = self.lint(skill=SKILL + "Never read the tests first.\n")
        self.assertTrue(any("contradictory instructions" in e for e in errors))
        errors, _ = self.lint(spec=SPEC.replace("`anchor: report failures`", ""))
        self.assertTrue(any("Failure handling" in e for e in errors))

    def test_undeclared_dependencies(self):
        errors, _ = self.lint(skill=SKILL + "Run `git bisect run x`.\n")
        self.assertTrue(any("undeclared command-line dependency 'git'" in e for e in errors))
        errors, _ = self.lint(extra={"helper.py": "print(1)\n"})
        self.assertTrue(any("undeclared bundled file helper.py" in e for e in errors))
        errors, _ = self.lint(skill=SKILL + "Run `git status`.\n", spec=SPEC.replace("\nnone\n", "\ngit\n"))
        self.assertEqual(errors, [])

    def test_semantic_hints_never_become_errors(self):
        errors, hints = self.lint(skill=SKILL.replace("Report failures.", "Report failures. If it breaks, try again."))
        self.assertEqual(errors, [])
        self.assertTrue(any("try again" in h for h in hints))


class PapercutWorkflowTest(unittest.TestCase):
    def write(self, tmp, **fields):
        base = {"Skill": "git-quality", "Version": "v2.3.0", "Agent": "codex", "Environment": "Linux",
                "Date": "2026-12-01", "State": "observed", "Expected": "e", "Observed": "o", "Evidence": "log excerpt"}
        base.update(fields)
        path = Path(tmp, "PC-0009-demo.md")
        path.write_text("# PC-0009\n" + "".join(f"- **{k}:** {v}\n" for k, v in base.items()), encoding="utf-8")
        return path

    def test_repository_papercuts_are_valid(self):
        with redirect_stdout(io.StringIO()):
            self.assertEqual(workshop.main(["check"]), 0)

    def test_flow_gates_require_evidence_and_human_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(workshop.check_file(self.write(tmp)), [])
            errors = workshop.check_file(self.write(tmp, State="fixed"))
            self.assertTrue(any("requires 'Reproduction'" in e for e in errors))
            self.assertTrue(any("requires 'Regression'" in e for e in errors))
            errors = workshop.check_file(self.write(tmp, State="fixed", Reproduction="r", Regression="tests/nope.py::X"))
            self.assertTrue(any("does not resolve" in e for e in errors))
            errors = workshop.check_file(self.write(
                tmp, State="approved", Reproduction="r", Regression="scenario:git-review", Evaluation="ok",
                **{"Approved by": "Claude agent"}))
            self.assertTrue(any("not an agent" in e for e in errors))

    def test_sanitization_blocks_secrets_and_personal_data(self):
        samples = ["password = hunter2-real", "token: ghp_" + "a" * 30, "contact maria.souza@empresa.com.br",
                   "CPF 123.456.789-09", "postgres://user:pw123@db/prod", "-----BEGIN RSA PRIVATE KEY-----"]
        for sample in samples:
            self.assertTrue(workshop.sensitive_hits(sample), sample)
        for fine in ("password: <PASSWORD>", "api_key=${API_KEY}", "user@example.com", "v2.3.0 on 2026-12-01"):
            self.assertEqual(workshop.sensitive_hits(fine), [], fine)

    def test_new_writes_only_the_papercut_directory(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            before = sorted(p.stat().st_mtime_ns for p in (ROOT / "skills").rglob("*"))
            self.assertEqual(workshop.main(["new", "--skill", "data-engineering", "--agent", "codex",
                                            "--title", "Join check unclear", "--dir", tmp]), 0)
            created = list(Path(tmp).glob("PC-0001-*.md"))
            self.assertEqual(len(created), 1)
            fields = workshop.parse(created[0])
            self.assertEqual((fields["State"], fields["Version"]), ("observed", workshop.release_version()))
            self.assertEqual(before, sorted(p.stat().st_mtime_ns for p in (ROOT / "skills").rglob("*")))


class TrajectoryEvalTest(unittest.TestCase):
    spec = json.loads((ROOT / "examples/evaluation/scenarios/se-boundary-bug/trajectory.json").read_text())

    def test_order_is_not_fixed_except_verification_after_last_edit(self):
        good = trajectory.synthetic(self.spec, True)
        shuffled = [good[2], good[0], good[1]] + good[3:]  # edit first, then skill and read
        self.assertEqual(trajectory.grade(self.spec, shuffled, "C")["score"], 1.0)
        late_edit = good + [{"type": "edit", "path": "pricing.py"}]
        self.assertFalse(trajectory.grade(self.spec, late_edit, "C")["checks"]["verified_result"])

    def test_missing_data_is_not_observed_and_variant_a_skips_skill_selection(self):
        result = trajectory.grade(self.spec, [], "A")
        self.assertEqual(result["checks"]["skill_selection"], "n/a")
        self.assertEqual(result["checks"]["constraints_respected"], "not observed")
        self.assertIsNone(result["score"])

    def test_claude_stream_conversion(self):
        stream = [
            {"type": "user", "message": {"content": "fix the bug"}},
            {"type": "assistant", "message": {"content": [
                {"type": "tool_use", "id": "1", "name": "Skill", "input": {"skill": "software-engineering"}},
                {"type": "tool_use", "id": "2", "name": "Read", "input": {"file_path": "/w/pricing.py"}},
                {"type": "tool_use", "id": "3", "name": "Edit", "input": {"file_path": "/w/pricing.py"}},
                {"type": "tool_use", "id": "4", "name": "Bash", "input": {"command": "python -m unittest"}}]}},
            {"type": "user", "message": {"content": [{"type": "tool_result", "tool_use_id": "4", "is_error": True}]}},
            {"type": "user", "message": {"content": "use Decimal please"}},
            {"type": "result", "usage": {"input_tokens": 10, "output_tokens": 5}, "total_cost_usd": 0.01,
             "duration_ms": 1500},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "s.jsonl")
            path.write_text("\n".join(json.dumps(e) for e in stream))
            events = trajectory.from_claude_stream(path)
        kinds = [e["type"] for e in events]
        self.assertEqual(kinds, ["skill", "read", "edit", "tool", "human", "usage"])
        self.assertFalse(events[3]["ok"])
        graded = trajectory.grade(self.spec, events, "C")
        self.assertEqual(graded["observed"]["human_interventions"], 1)
        self.assertFalse(graded["checks"]["verified_result"])  # the only test run failed


class AblationAndCompareTest(unittest.TestCase):
    def test_ablation_removes_one_section_only(self):
        text = "# T\n## 1. Keep\na\n## 2. Drop\nb\n### sub\nc\n## 3. Keep too\nd\n"
        self.assertEqual(run_eval.remove_section(text, "2. Drop"), "# T\n## 1. Keep\na\n## 3. Keep too\nd\n")

    def test_prepare_variant_d_removes_the_instruction(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            ws = Path(tmp, "ws")
            run_eval.prepare("se-boundary-bug", "D", ws, run_eval.STABLE, "software-engineering:2. Investigate")
            body = (ws / ".claude/skills/software-engineering/SKILL.md").read_text()
            self.assertNotIn("## 2. Investigate", body)
            self.assertIn("## 3. Build rules", body)

    def test_compare_refuses_claims_without_enough_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, "r.jsonl")
            rows = [{"scenario": "s", "variant": v, "passed": p, "trajectory_score": None}
                    for v, p in [("B", False), ("C", True)]]
            path.write_text("\n".join(json.dumps(r) for r in rows))
            with redirect_stdout(io.StringIO()) as out:
                self.assertFalse(run_eval.compare(path))
            self.assertIn("NOT COMPARABLE", out.getvalue())
            path.write_text("\n".join(json.dumps(r) for r in rows * 3))
            with redirect_stdout(io.StringIO()):
                self.assertTrue(run_eval.compare(path))


if __name__ == "__main__":
    unittest.main()
