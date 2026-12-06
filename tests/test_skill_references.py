"""Portable progressive references; no model-based routing claims."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import validate_skills as validator
from scripts.build_agent_adapters import generate
from harness.router import route

ROOT = Path(__file__).resolve().parents[1]


class SkillReferenceTests(unittest.TestCase):
    def test_reference_validation_rejects_escape_missing_and_directory(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            skills = root / 'skills'
            skill = skills / 'sample'
            skill.mkdir(parents=True)
            entry = skill / 'SKILL.md'
            (root / 'outside.md').write_text('outside')
            (skill / 'valid.md').write_text('valid')
            with patch.object(validator, 'ROOT', root), patch.object(validator, 'SKILLS', skills):
                for target in ['../../outside.md', 'missing.md', '.']:
                    with self.subTest(target=target):
                        entry.write_text(f'[reference]({target})')
                        self.assertTrue(validator.validate_references(entry))
                entry.write_text('[reference](valid.md)\n[external](https://example.com)')
                self.assertEqual(validator.validate_references(entry), [])

    def test_progressive_references_survive_both_adapters(self):
        for provider, prefix in [('codex', '.agents'), ('claude', '.claude')]:
            with self.subTest(provider=provider), tempfile.TemporaryDirectory() as temporary:
                out = Path(temporary)
                generate(provider, out)
                installed = out / prefix / 'skills'
                for source in (ROOT / 'skills').rglob('*.md'):
                    copied = installed / source.relative_to(ROOT / 'skills')
                    self.assertEqual(copied.read_bytes(), source.read_bytes())
                    for match in validator.LINK_PATTERN.finditer(copied.read_text()):
                        target = match.group(1).split('#', 1)[0]
                        if target and not target.startswith(('https://', 'http://', 'mailto:')):
                            resolved = (copied.parent / target).resolve()
                            self.assertTrue(resolved.is_relative_to(installed.resolve()))
                            self.assertTrue(resolved.is_file())
                # Agent definitions reference skill names, not reference bodies.
                for agent in (out / ('.codex' if provider == 'codex' else '.claude') / 'agents').iterdir():
                    self.assertNotIn('## Enforce trust boundaries', agent.read_text())

    def test_explicit_mcp_and_review_routes_keep_canonical_roles(self):
        mcp = route(['ai-engineering'], 'software-engineer')
        self.assertEqual(set(mcp['skills']), {'ai-engineering', 'software-engineering', 'git-quality'})
        review = route([], 'quality-reviewer')
        self.assertEqual(set(review['skills']), {'git-quality'})
        self.assertFalse(review['agent_dispatched'])
        with self.assertRaises(ValueError):
            route(['mcp-builder'])


class SkillSafetyRulesTest(unittest.TestCase):
    """Each skill can be installed alone, so each must carry its own safety rules."""

    def test_every_skill_keeps_credential_and_personal_data_rules(self):
        root = Path(__file__).resolve().parents[1] / "skills"
        skills = sorted(p for p in root.iterdir() if (p / "SKILL.md").is_file())
        self.assertEqual(len(skills), 7)
        for skill in skills:
            text = (skill / "SKILL.md").read_text(encoding="utf-8").lower()
            with self.subTest(skill=skill.name):
                self.assertTrue(any(w in text for w in ("credential", "secret")), "credential rule missing")
                self.assertIn("personal data", text)


class SkillFrontmatterYamlTest(unittest.TestCase):
    """Installers parse frontmatter as strict YAML; an unquoted ': ' in a plain scalar makes it invalid."""

    def test_plain_frontmatter_values_have_no_mapping_indicator(self):
        root = Path(__file__).resolve().parents[1] / "skills"
        for skill in sorted(p for p in root.iterdir() if (p / "SKILL.md").is_file()):
            front = (skill / "SKILL.md").read_text(encoding="utf-8").split("---", 2)[1]
            for line in front.strip().splitlines():
                key, _, value = line.partition(":")
                value = value.strip()
                with self.subTest(skill=skill.name, key=key):
                    if value[:1] not in ("'", '"', "|", ">"):
                        self.assertNotIn(": ", value)
                        self.assertFalse(value.endswith(":"))
                        self.assertNotIn(" #", value)


class InteractiveDiscoveryTest(unittest.TestCase):
    """Every skill may interview on relevant ambiguity; none makes it mandatory for simple tasks."""

    def test_each_skill_has_optional_one_question_discovery(self):
        skills = Path(__file__).resolve().parents[1] / "skills"
        for skill in sorted(p for p in skills.iterdir() if (p / "SKILL.md").is_file()):
            text = (skill / "SKILL.md").read_text(encoding="utf-8")
            with self.subTest(skill=skill.name):
                self.assertIn("one question at a time", text)
                self.assertIn("native question tool", text)
                self.assertRegex(text, r"(?i)(do not interview|skip the interview)")

    def test_fde_reference_covers_resume_transcripts_and_stop(self):
        ref = Path(__file__).resolve().parents[1] / "skills/fde-delivery/references/interactive-discovery.md"
        text = ref.read_text(encoding="utf-8")
        for needle in ("Transcripts as input", "Open questions", "enough to proceed", "Never record credentials"):
            self.assertIn(needle, text)


class StandaloneDiscoveryTest(unittest.TestCase):
    def test_discovery_prompt_is_self_contained_and_linked_from_both_readmes(self):
        root = Path(__file__).resolve().parents[1]
        text = (root / "DISCOVERY.md").read_text(encoding="utf-8")
        for needle in ("one question at a time", "Final report", "Open questions", "pause", "passwords"):
            self.assertIn(needle, text)
        self.assertNotIn("](", text)  # usable when pasted alone: no repository links
        for readme in ("README.md", "README.pt-BR.md"):
            body = (root / readme).read_text(encoding="utf-8")
            self.assertIn("(DISCOVERY.md)", body)
            self.assertIn("```text", body)


class ReferenceCoverageTest(unittest.TestCase):
    """Progressive disclosure: every reference file is reachable from its skill's SKILL.md."""

    def test_no_orphan_references(self):
        root = Path(__file__).resolve().parents[1] / "skills"
        for skill in sorted(p for p in root.iterdir() if (p / "SKILL.md").is_file()):
            text = (skill / "SKILL.md").read_text(encoding="utf-8")
            for ref in sorted((skill / "references").glob("*.md")) if (skill / "references").is_dir() else []:
                with self.subTest(skill=skill.name, reference=ref.name):
                    self.assertIn(f"references/{ref.name}", text)


class AiEngineeringProportionalityTest(unittest.TestCase):
    """PR #19 review: the simplified flow keeps evaluation, evidence and approval, and is limited to low risk."""

    root = Path(__file__).resolve().parents[1] / "skills" / "ai-engineering"

    def test_simplified_flow_is_low_risk_only_and_keeps_safeguards(self):
        text = " ".join((self.root / "SKILL.md").read_text(encoding="utf-8").split())
        self.assertNotIn("Sections 1–4 only", text)
        self.assertIn("Low-risk change", text)
        self.assertIn("Simplified flow: sections 1, 3 and 5", text)
        self.assertRegex(text, r"touching production, authorization, security, data or external effects \| Treat by criticality")
        for safeguard in ("evaluate against the relevant cases", "checks that actually ran",
                          "report evidence as measured", "explicit approval before paid model calls"):
            self.assertIn(safeguard, text)

    def test_progressive_disclosure_instruction(self):
        text = (self.root / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("Read only the references the current task and step need", text)

    def test_untrusted_output_handling_is_specific(self):
        text = (self.root / "references" / "ai-security.md").read_text(encoding="utf-8")
        self.assertNotIn("Escape model output inserted into HTML, SQL, shells or templates", text)
        for rule in ("parameterized queries", "without a shell", "exact output context",
                     "safe, auto-escaping template engine", "never let it become template source",
                     "enforces the caller's permissions"):
            self.assertIn(rule, text)
