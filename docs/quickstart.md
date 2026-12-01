# Examples

Install software-engineering in a temporary project with `npx skills add dheimemocelin/skill --skill software-engineering`. Add the indicated specialty for each further task. Use only synthetic files.

## Bug and regression

Copy [examples/try-it/calculator.py](../examples/try-it/calculator.py) into the project. Its `add(a, b)` returns `a - b`.

Ask your agent: “Investigate why add(3, 2) returns 1. Fix it, add a regression test and run it. Preserve the public interface.”

Check the actual implementation, test result and reported command. Expected result is 5.

## Data reconciliation

Install data-engineering. Ask: “Investigate why invoice totals double after a one-to-many payment join. Establish the grain, preserve unpaid invoices and reconcile a synthetic example.” Use examples/behavioral/field-data-cases.json for the existing fixture and independent checks.

## Field discovery

Install fde-delivery. Ask: “We copy confirmations manually between two systems. We have no timing baseline or integration owner. Propose a small synthetic pilot and identify the decisions we need before live access.”

Expect explicit unknowns, a measurement plan and a bounded next action.

## AI behavior and review

Install ai-engineering for: “Build a sentiment agent with an injected fake classify client. Reject blank input and unexpected labels. Evaluate the contract without calling a live model.”

Install git-quality for: “Review only my staged diff against its contract. Find supported defects and preserve unstaged edits.”

Record your installed release, host/provider version, observed outcome and limitations. Share a synthetic reproduction through the repository's GitHub issue form. Instructions require normal host permissions and do not establish live integration or model accuracy by themselves.

To compare agents with and without the skills on graded tasks, see [A/B/C evaluation scenarios](../examples/evaluation/README.md).
