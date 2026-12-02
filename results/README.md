# Results

Graded evaluation episodes, one JSON line per episode: `task_id`, `resolved` (the oracle's verdict), and for most runs
`project`, `stage`, `steps`, `error` and `patch`. Files are named `<tasks>_pass<k>.jsonl.gz`, where `<tasks>` is a
task list in `data/` and `<k>` the evaluation pass. `base` is the base harness, `harnesses/base.yaml`.
`scripts/tables.py` recomputes every number below.

| Folder | Paper | Contents |
|---|---|---|
| `rq1/<model>/<method>/` | RQ1, main table | `base`, `evorepair`, `contrafix`, `rlvr`, `wsp` and `rb` on cve200, e2e41 (e2e46 for gpt-oss-120b) and pb53 |
| `rq4/ablation/` | RQ4, ablation figure | the gemma-4-e4b harness with one component removed (`harnesses/rq4/ablation_*.yaml`); `full_*` is the complete harness, run three times in pass 0 |
| `rq4/no_fix/` | RQ4, developer fix | the two builds without developer fixes (`harnesses/rq4/no_fix_build*.yaml`) and the base harness, gemma-4-e4b on cve200 |
| `rq5/<model>/by_<optimizer>/` | RQ5, optimizer table | the harness built for `<model>` by `<optimizer>` (`harnesses/rq5/`), with the base harness in the same runs in `rq5/<model>/base/` |
| `rq6/<model>/<source>_harness/` | RQ6, transfer figure | `<model>` running the harness built for `<source>`, on cve200; base runs are in `rq1/` and `rq5/`, and in `rq6/nemotron-3.5/base/` |
| `builds/` | build ledgers | one line per round: the plan's edits, the gate statistics and the decision |
