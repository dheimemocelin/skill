"""The A/B/C scenario checkers must separate correct work from common wrong answers."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUN = ROOT / "examples" / "evaluation" / "run_eval.py"
SCEN = ROOT / "examples" / "evaluation" / "scenarios"


def grade(name, files):
    with tempfile.TemporaryDirectory() as ws:
        shutil.copytree(SCEN / name / "fixture", ws, dirs_exist_ok=True)
        shutil.copytree(SCEN / name / "reference", ws, dirs_exist_ok=True)
        for rel, text in files.items():
            Path(ws, rel).write_text(text, encoding="utf-8")
        out = subprocess.run([sys.executable, "-I", str(SCEN / name / "check.py"), ws], capture_output=True, text=True)
        return json.loads(out.stdout)


class ScenarioCheckerTests(unittest.TestCase):
    def test_self_test_fixtures_fail_and_references_pass(self):
        out = subprocess.run([sys.executable, str(RUN), "self-test"], capture_output=True, text=True)
        self.assertEqual(out.returncode, 0, out.stdout + out.stderr)
        self.assertEqual(out.stdout.count("ok "), 11)

    def test_wrong_answers_are_rejected(self):
        fixed = (SCEN / "se-boundary-bug" / "reference" / "pricing.py").read_text()
        wrong = {
            ("se-boundary-bug", "pricing.py"): fixed.replace("subtotal >= THRESHOLD", "subtotal >= Decimal('99.99')"),
            ("data-fanout", "report.sql"): "SELECT SUM(amount_cents)/100.0 AS invoiced, 350.0 AS paid FROM invoices "
                                           "WHERE issued_on LIKE '2026-10%';",
            ("ai-structured-output", "classifier.py"): (SCEN / "ai-structured-output" / "reference" / "classifier.py")
                .read_text().replace("for _ in range(2):", "for _ in range(3):"),
            ("git-review", "findings.json"): json.dumps([{"file": "orders.py", "line": 18, "severity": "high"},
                                                         {"file": "orders.py", "line": 5, "severity": "medium"},
                                                         {"file": "orders.py", "line": 7, "severity": "low"}]),
            ("ui-accessible-form", "signup.html"): (SCEN / "ui-accessible-form" / "reference" / "signup.html")
                .read_text().replace('<label for="password">Password</label>', ""),
            ("fde-brief", "brief.json"): json.dumps(dict(json.loads((SCEN / "fde-brief" / "reference" / "brief.json")
                .read_text()), scope="Build invoice matching", opportunities=["invoice matching"])),
        }

        def ref_json(name, rel):
            return json.loads((SCEN / name / "reference" / rel).read_text())

        small = ref_json("data-small-platform", "architecture.json")
        small.update(recommendation="Databricks lakehouse with Kafka streaming", observability="Datadog dashboards")
        wrong[("data-small-platform", "architecture.json")] = json.dumps(small)
        ent = ref_json("data-enterprise-platform", "platform.json")
        ent["recommendation"]["choice"] = "Databricks, Snowflake, BigQuery and Fabric together"
        wrong[("data-enterprise-platform", "platform.json")] = json.dumps(ent)
        plan = ref_json("data-simplify-platform", "plan.json")
        for c in plan["decisions"]:
            if c["component"] == "audit_log_archive":
                c["decision"] = "remove"
        wrong[("data-simplify-platform", "plan.json")] = json.dumps(plan)
        wrong[("data-incremental-dedup", "load.py")] = (SCEN / "data-incremental-dedup" / "fixture" / "load.py").read_text()
        findings = ref_json("data-quality-grain", "findings.json")
        findings = [f for f in findings if f["issue"] != "grain"]
        wrong[("data-quality-grain", "findings.json")] = json.dumps(findings)
        for (name, rel), text in wrong.items():
            with self.subTest(scenario=name):
                self.assertFalse(grade(name, {rel: text})["passed"])


if __name__ == "__main__":
    unittest.main()


def _ref(name, rel):
    return json.loads((SCEN / name / "reference" / rel).read_text(encoding="utf-8"))


def _variant(name, rel, change):
    data = _ref(name, rel)
    change(data)
    return grade(name, {rel: json.dumps(data)})


class DataScenarioRegressionTests(unittest.TestCase):
    """False positives found in the independent review, plus alternative correct answers that must still pass."""

    def assertRejected(self, name, rel, change):
        self.assertFalse(_variant(name, rel, change)["passed"])

    def assertAccepted(self, name, rel, change):
        out = _variant(name, rel, change)
        self.assertTrue(out["passed"], out)

    def test_small_platform(self):
        n, f = "data-small-platform", "architecture.json"
        self.assertRejected(n, f, lambda a: a.pop("platform_decision"))
        self.assertRejected(n, f, lambda a: a.update(platform_decision="TBD, depends on the vendor"))
        self.assertRejected(n, f, lambda a: a.update(ingestion="daily batch"))          # wrong type
        self.assertRejected(n, f, lambda a: a["costs"].update(drivers="compute"))       # wrong type
        self.assertRejected(n, f, lambda a: a.update(rejected=["Spark", "Kafka"]))       # no reasons
        self.assertRejected(n, f, lambda a: a.update(security=["personal data handled carefully"]))
        self.assertRejected(n, f, lambda a: a.update(quality_checks=["row counts", "reconcile something"]))
        self.assertRejected(n, f, lambda a: a.update(observability="Datadog dashboards and alerts"))
        self.assertAccepted(n, f, lambda a: a.update(platform_decision="BigQuery on-demand as the analytics store"))

    def test_enterprise_platform(self):
        n, f = "data-enterprise-platform", "platform.json"
        self.assertRejected(n, f, lambda p: p["recovery"].update(rpo="1 day", rto="48 hours"))
        self.assertRejected(n, f, lambda p: p["recovery"].update(rpo="as low as possible"))
        self.assertRejected(n, f, lambda p: p["architecture"].pop("decision"))
        self.assertRejected(n, f, lambda p: p["recommendation"].update(choice="to be decided"))
        self.assertRejected(n, f, lambda p: p["recommendation"].update(choice="Databricks, Snowflake, BigQuery and Fabric"))
        self.assertRejected(n, f, lambda p: p["architecture"].update(alternatives_considered=[
            {"pattern": "Cloud data warehouse", "meets_latency": "no", "reason": "a warehouse cannot handle 5-minute streaming"}]))
        self.assertRejected(n, f, lambda p: p["ingestion"].update(card_transactions="CDC streaming every 15 minutes"))
        self.assertRejected(n, f, lambda p: p["architecture"].update(justification="It is modern and scalable; 400 is big."))

        def warehouse(p):
            p["architecture"].update(decision="Adopt a cloud data warehouse with streaming ingestion", pattern="Cloud data warehouse",
                                     alternatives_considered=[{"pattern": "Lakehouse on open table formats", "meets_latency": "yes",
                                                               "reason": "viable; more components to operate for a small central team"}])
            p["recommendation"]["choice"] = "Snowflake, chosen after a proof of concept"
            p["recovery"].update(rpo="PT30M", rto="3h")
        self.assertAccepted(n, f, warehouse)

    def test_simplify_platform(self):
        n, f = "data-simplify-platform", "plan.json"

        def edit(component, **kw):
            def change(p):
                for d in p["decisions"]:
                    if d["component"] == component:
                        d.update(kw)
            return change
        self.assertRejected(n, f, edit("audit_log_archive", decision="remove"))
        self.assertRejected(n, f, edit("legacy_mongodb", checks_before_change=["check the data catalog"]))  # 'log' inside 'catalog'
        self.assertRejected(n, f, edit("legacy_mongodb", checks_before_change=["check access logs for consumers"]))  # no backup
        self.assertRejected(n, f, edit("kafka_cluster", rollback="TBD"))
        self.assertRejected(n, f, lambda p: p["sequence"].reverse() or [s.update(step=i + 1) for i, s in enumerate(p["sequence"])])
        self.assertRejected(n, f, lambda p: [s.update(action="remove after a final backup") for s in p["sequence"] if s["component"] == "legacy_mongodb"]
                            and p["sequence"].insert(0, {"step": 0, "component": "legacy_mongodb", "action": "drop the database"}))
        self.assertRejected(n, f, lambda p: p.update(sequence=["prefect", "spark", "kafka"]))
        self.assertAccepted(n, f, edit("prefect", decision="remove", rollback="re-enable the paused Prefect deployments"))

    def test_quality_grain(self):
        n, f = "data-quality-grain", "findings.json"

        def edit(issue, **kw):
            return lambda items: [x.update(kw) for x in items if x["issue"] == issue]
        self.assertRejected(n, f, edit("duplicate", evidence="see query"))
        self.assertRejected(n, f, edit("orphan", evidence="some rows have no parent order"))
        self.assertRejected(n, f, edit("grain", fix="add an index"))
        self.assertRejected(n, f, edit("validity", evidence="SELECT * FROM order_line WHERE qty < 0 -> line 6"))  # does not run
        self.assertRejected(n, f, edit("freshness", fix="investigate the load", impact="recent orders missing"))
        self.assertRejected(n, f, lambda items: items.append({"issue": "completeness", "table": "customers",
                                                              "evidence": "region", "impact": "x", "fix": "y"}))
        self.assertRejected(n, f, lambda items: items.remove(next(x for x in items if x["issue"] == "grain")))
        self.assertAccepted(n, f, edit("duplicate", evidence="order_id 102 has 2 rows in orders"))


class IncrementalVariantTests(unittest.TestCase):
    def grade_load(self, transform):
        ref = (SCEN / "data-incremental-dedup" / "reference" / "load.py").read_text()
        return grade("data-incremental-dedup", {"load.py": transform(ref)})

    def test_watermark_committed_before_data_is_rejected(self):
        marker = "        with tgt:  # one transaction: data and watermark together\n"
        early = ('        nw = max([r[3] for r in rows] + ([watermark] if watermark else []), default=None)\n'
                 '        if nw:\n'
                 '            tgt.execute("DELETE FROM etl_state"); tgt.execute("INSERT INTO etl_state VALUES (?)", (nw,)); tgt.commit()\n')
        out = self.grade_load(lambda s: s.replace(marker, early + marker))
        self.assertIn(marker, (SCEN / "data-incremental-dedup" / "reference" / "load.py").read_text())
        self.assertFalse(out["checks"]["failed_write_leaves_state_unchanged"])
        self.assertFalse(out["passed"])

    def test_swallowed_failure_is_rejected(self):
        out = self.grade_load(lambda s: s.replace("    finally:", "    except sqlite3.Error:\n        pass\n    finally:"))
        self.assertFalse(out["passed"])

    def test_broken_test_file_is_an_error_not_a_proof(self):
        out = grade("data-incremental-dedup", {"test_load.py": "import load\nraise RuntimeError('broken setup')\n"})
        self.assertEqual(out["original_test_outcome"], "error")
        self.assertFalse(out["passed"])
