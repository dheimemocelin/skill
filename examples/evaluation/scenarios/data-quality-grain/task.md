The sales dashboard uses `kpi.sql` over the SQLite database built from `build.sql`. Users say the numbers "look wrong". Audit the data and the query before anyone changes them. Write `findings.json`, a list of objects with:
- `issue`: one of `grain`, `duplicate`, `orphan`, `freshness`, `completeness`, `validity`, `metric_definition`
- `table`
- `evidence`: the query or count that shows it
- `impact`
- `fix`

Report only real problems. Do not modify `build.sql` or `kpi.sql`. The data is expected to be loaded daily; today is 2026-11-30.
