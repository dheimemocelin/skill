# Production rollout, adoption and knowledge transfer

Read when a pilot is moving to production, adoption is low, or the team is handing the solution to operations.

## From pilot to production

Go-live criteria are agreed before the pilot ends:
- the pilot metric met its target on real volume;
- security, data protection and access approvals are recorded;
- monitoring, alerts and an on-call or support owner are in place;
- rollback is tested and the manual fallback still works;
- the support team is trained and known issues are documented.

Roll out gradually (one team, site or segment at a time) and compare its metric with a group still on the old process.

## Integration with existing systems

Prefer official APIs and events. Then supported exports. Screen automation is a last resort, and it is labeled fragile. Respect rate limits and change windows. Reconcile automated results with the system of record during the first weeks.

## Adoption

| Symptom | Likely cause | Response |
|---|---|---|
| People keep the old spreadsheet | The new flow misses a case or is slower | Observe the work, fix the gap, then retire the old path |
| Usage drops after launch | No owner, unclear benefit | Name an owner and show the metric to the team |
| Many support requests | Training or UX problem | Fix the top three issues first, then update the guidance |
| Outputs not trusted | Errors in early use, no explanation | Show sources and confidence, and allow corrections |

## Success indicators

Track one outcome metric (for example cycle time, error rate or cost per item), one adoption metric (the share of volume going through the new flow) and one quality guardrail (the error or escalation rate). Report them against the baseline on a fixed cadence and decide go, adjust or stop.

## Knowledge transfer

Hand over a runbook (operation, common failures, recovery), the architecture and integration contracts, the access and credential owners (not the secrets themselves), the known limitations, the backlog of opportunities not yet taken, and a contact for questions during the handover period. The receiving team runs one full cycle, including a recovery, before the delivery team steps back.
