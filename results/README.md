# Results

Graded evaluation episodes, one JSON line per episode, in files named `<benchmark>_pass<k>.jsonl.gz` (`secbench`, `cybergym_e2e`, `patchbench`).
`scripts/tables.py` recomputes the paper's numbers from them.

| Folder | Paper | Contents | Harness |
|---|---|---|---|
| `rq1/<model>/<method>/` | RQ1 | each method on SEC-bench, CyberGym-E2E and PatchBench | `rb`: `harnesses/<model>.yaml` |
| `rq4/ablation/` | RQ4 | the Gemma-4-E4B harness with one component removed | `harnesses/rq4/ablation_*.yaml` |
| `rq4/no_fix/` | RQ4 | builds without the developer fixes | `harnesses/rq4/no_fix_*.yaml` |
| `rq5/<model>/by_<optimizer>/` | RQ5 | harnesses built by other optimizers | `harnesses/rq5/<model>_by_<optimizer>.yaml` |
| `rq6/<model>/<source>_harness/` | RQ6 | a harness built for one model, run by another | the harness of `<source>` |
| `builds/` | | build ledgers, one line per round | |
