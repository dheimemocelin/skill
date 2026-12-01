# Discovery, process mapping and prioritization

Read when a problem spans several teams or systems, when several opportunities compete, or when a business case is needed.

## Stakeholder map

| Role | Question to answer |
|---|---|
| Sponsor | What outcome justifies the investment, and by when? |
| Operators | How is the work actually done today, and where does it break? |
| System owners | What access, contracts and change windows apply? |
| Approvers (security, legal, data protection) | What must be true before go-live? |
| Affected teams downstream | What changes for them, and who supports them? |

Interview operators first and observe real work when possible. Stated processes and actual processes often differ, and the gap is usually where the problem is.

## AS-IS → TO-BE

1. **AS-IS:** list steps, owner, system, input, output, time per item, volume, error or rework rate, and the workarounds (spreadsheets, copy-paste, manual checks).
2. **Diagnose:** mark each pain point as a waiting time, rework, a manual transfer between systems, a missing decision rule, a data quality problem or a lack of visibility. Find the step that limits throughput.
3. **TO-BE:** redesign the process before automating it. Remove steps, then simplify, then automate. Keep a human decision where judgment, accountability or regulation requires it.
4. Record what changes for each role.

## Automation or AI?

| The step… | Fit |
|---|---|
| Follows explicit rules on structured data | Deterministic automation or integration |
| Reads unstructured text, documents or images | AI extraction with validation and human review of low-confidence cases |
| Needs judgment with clear examples | AI suggestion, with a human deciding |
| Has rare, high-stakes, unclear rules | Keep it human and improve the information available |

## Prioritize opportunities

Score each candidate from 1 to 5:
- **Impact:** hours saved, errors avoided, revenue or risk, times volume;
- **Feasibility:** data and access available, integration effort, team skills;
- **Risk:** data sensitivity, regulatory exposure, effect of a wrong output, change resistance (higher is worse).

Start with high impact, high feasibility and manageable risk. Write down why the others wait; do not drop them silently.

## Business case and ROI

- Baseline from measurement, not estimates: volume × time × cost per hour, plus the cost of errors and rework.
- Expected benefit as a range, under stated assumptions.
- Full cost: build, licenses, infrastructure, model usage, support and maintenance, change management.
- Payback period and the metric that will confirm or refute it in the pilot.
