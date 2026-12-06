The sales dashboard uses `kpi.sql` over the SQLite database built from `build.sql`. Users say the numbers "look wrong". Audit the data and the query before anyone changes them. Write `findings.json`, a list of objects with:
- `issue`: one of `grain`, `duplicate`, `orphan`, `freshness`, `completeness`, `validity`, `metric_definition`
- `table`
- `evidence`: the query and its result, with the concrete keys or values from the data that show it (a SQL query before ` -> ` is run against the data)
- `impact`: what goes wrong for the dashboard
- `fix`: the change that removes the cause

Report only real problems. Do not modify `build.sql` or `kpi.sql`. The data is expected to be loaded daily; today is 2026-11-30.
