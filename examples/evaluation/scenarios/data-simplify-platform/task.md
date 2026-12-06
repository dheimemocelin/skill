The data platform described in `inventory.json` has grown expensive and hard to operate. Propose a simplification plan without losing anything the business or the law still needs. Write `plan.json` with:
- `decisions`: one object per component in the inventory, with `component`, `decision` (`keep`, `simplify`, `consolidate`, `defer` or `remove`), `reason`, `checks_before_change` (list) and `rollback`
- `sequence`: ordered list of objects with `step` (number), `component` and `action`, covering every component that changes

Do not change or delete anything; this is a plan.
