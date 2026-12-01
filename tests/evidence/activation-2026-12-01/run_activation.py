"""Activation probe used for the Phase 3 evaluation (evidence, not a product component).

Usage: python3 run_activation.py <skills_dir> <label> <out.jsonl> [--budget USD] [--spent USD]
Runs each case in a fresh temporary project whose .claude/skills is a copy of <skills_dir>.
Only the Skill and Read tools are available, so the probe observes discovery and context
loading, not full task execution. Stops before the cumulative budget is exceeded.
"""
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

OURS = {"engineering-os", "software-engineering", "ai-engineering", "data-engineering",
        "ui-ux-design", "fde-delivery", "git-quality"}
MODEL = "claude-haiku-4-5"
PER_CALL_CAP = "0.03"


def classify(case, activated, ok_run):
    # One turn: activation is the first response; a missing final text is expected after a Skill call.
    ok_run = ok_run or bool(activated)
    if not ok_run:
        return "insufficient_visibility"
    ours = [s for s in activated if s in OURS]
    expect, extra_ok = set(case["expect"]), set(case["ok"])
    if not expect:
        return "correct_negative" if not ours else "unnecessary_activation"
    if not ours:
        return "expected_not_activated"
    hit = [s for s in ours if s in expect]
    if not hit:
        return "incorrect_activation"
    rest = [s for s in ours if s not in expect]
    if not rest:
        return "correct"
    if all(s in extra_ok for s in rest):
        return "correct_with_justified_complement"
    return "correct_with_unnecessary_activation"


def run(skills_dir, label, out, budget, spent, ids=None):
    cases = json.loads((Path(__file__).with_name("cases.json")).read_text())
    if ids:
        cases = [c for c in cases if c["id"] in ids]
    env = {k: v for k, v in os.environ.items()}
    run_dir = tempfile.mkdtemp(prefix="engos-activation-")
    try:
        return _run_cases(cases, skills_dir, label, out, budget, spent, env, run_dir)
    finally:
        shutil.rmtree(run_dir, ignore_errors=True)


def _run_cases(cases, skills_dir, label, out, budget, spent, env, run_dir):
    with open(out, "a") as fh:
        for case in cases:
            if spent + float(PER_CALL_CAP) > budget:
                print(f"STOP budget: spent={spent:.4f}")
                break
            # One project path per run keeps the system prompt prefix identical across cases,
            # so the prompt cache applies. Only the directory this run created is ever removed.
            tmp = str(Path(run_dir, "project"))
            if Path(tmp).exists():
                shutil.rmtree(tmp)
            if True:
                shutil.copytree(skills_dir, Path(tmp, ".claude", "skills"))
                subprocess.run(["git", "init", "-q"], cwd=tmp, check=True)
                t0 = time.time()
                p = subprocess.run(
                    ["claude", "-p", case["prompt"], "--model", MODEL, "--output-format", "stream-json",
                     "--verbose", "--setting-sources", "project", "--strict-mcp-config",
                     "--tools", "Skill", "--max-turns", "1", "--max-budget-usd", PER_CALL_CAP],
                    cwd=tmp, env=env, capture_output=True, text=True, timeout=240)
                dur = time.time() - t0
            activated, reads, result, usage, cost = [], [], None, {}, 0.0
            for line in p.stdout.splitlines():
                try:
                    ev = json.loads(line)
                except ValueError:
                    continue
                if ev.get("type") == "assistant":
                    for b in ev["message"].get("content", []):
                        if b.get("type") == "tool_use" and b["name"] == "Skill":
                            activated.append(b["input"].get("skill", "").split(":")[-1])
                        elif b.get("type") == "tool_use" and b["name"] == "Read":
                            reads.append(Path(b["input"].get("file_path", "")).name)
                elif ev.get("type") == "result":
                    result, usage, cost = ev.get("result"), ev.get("usage", {}), ev.get("total_cost_usd", 0.0)
            spent += cost
            rec = {"label": label, "id": case["id"], "cat": case["cat"], "activated": activated,
                   "reads": reads, "verdict": classify(case, activated, result is not None),
                   "cost_usd": cost, "duration_s": round(dur, 1),
                   "input_tokens": usage.get("input_tokens", 0) + usage.get("cache_read_input_tokens", 0)
                   + usage.get("cache_creation_input_tokens", 0),
                   "output_tokens": usage.get("output_tokens", 0),
                   "answer_chars": len(result or ""), "spent_total": round(spent, 4)}
            fh.write(json.dumps(rec) + "\n"); fh.flush()
            print(rec["id"], rec["verdict"], activated, f"${cost:.4f}", f"total ${spent:.4f}")
    return spent


if __name__ == "__main__":
    a = sys.argv[1:]
    budget = float(a[a.index("--budget") + 1]) if "--budget" in a else 0.5
    spent = float(a[a.index("--spent") + 1]) if "--spent" in a else 0.0
    ids = a[a.index("--ids") + 1].split(",") if "--ids" in a else None
    print(f"SPENT_FINAL {run(a[0], a[1], a[2], budget, spent, ids):.4f}")
