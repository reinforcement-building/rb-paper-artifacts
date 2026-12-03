"""Recompute the paper's result tables from results/.

Repair rate = mean over passes of the per-task outcome; a task absent from a pass is not scored in that pass, except
for EvoRepair and the open-weight-optimizer runs on CyberGym-E2E and PatchBench, where every task of the benchmark
counts and a patch that only changes test or fuzzing files is not a fix.
Differences are paired by task, with 95% confidence intervals from 10,000 bootstrap resamples of the tasks.
Usage: python3 scripts/tables.py
"""
import glob, gzip, json, os, re
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IDS = {b: set(open(f"{ROOT}/data/{b}.txt").read().split()) for b in ("cve200", "e2e41", "e2e46", "pb53")}


def real_fix(patch):
    files = re.findall(r"^diff --git a/(\S+)", patch or "", re.M)
    return any(not re.search(r"test|fuzz", f, re.I) for f in files)


def arm(pattern, bench="cve200", full=False, strict=False):
    """{task: mean outcome over the passes that graded it}"""
    files = sorted(glob.glob(f"{ROOT}/results/{pattern}"))
    assert files, pattern
    per = {}
    for f in files:
        for l in gzip.open(f, "rt"):
            r = json.loads(l)
            if r["task_id"] in IDS[bench]:
                ok = bool(r["resolved"]) and (not strict or real_fix(r.get("patch")))
                per.setdefault(r["task_id"], []).append(float(ok))
    if full:
        for t in IDS[bench] - set(per):
            per[t] = [0.0]
    return {t: float(np.mean(v)) for t, v in per.items()}


def rate(a):
    return 100 * float(np.mean(list(a.values())))


def diff(a, b, n=10000):
    common = sorted(set(a) & set(b))
    d = np.array([a[t] - b[t] for t in common])
    bs = d[np.random.default_rng(0).integers(0, len(d), size=(n, len(d)))].mean(axis=1)
    return f"{100 * d.mean():+5.1f} [{100 * np.percentile(bs, 2.5):+.1f}, {100 * np.percentile(bs, 97.5):+.1f}]"


def row(label, built, base):
    print(f"  {label:42} {rate(base):5.1f} -> {rate(built):5.1f}   {diff(built, base)}")


print("RQ1: success rate (%) on SEC-bench / CyberGym-E2E / PatchBench")
for model in ("gemma-4-31b", "gemma-4-e4b", "gpt-oss-120b"):
    e2e = "e2e46" if model == "gpt-oss-120b" else "e2e41"
    benches = (("secbench", "cve200"), ("cybergym_e2e", e2e), ("patchbench", "pb53"))
    methods = ("base", "rb") if model == "gpt-oss-120b" else ("base", "evorepair", "contrafix", "rlvr", "wsp", "rb")
    res = {m: [arm(f"rq1/{model}/{m}/{f}_pass*.jsonl.gz", b, m == "evorepair") for f, b in benches] for m in methods}
    print(f" {model}")
    for m in methods:
        print(f"  {m:12}" + "".join(f"{rate(a):8.1f}" for a in res[m]))
    print("  RB - base   " + "".join(f"  {f}: {diff(r, b)}" for (f, _), r, b in zip(benches, res["rb"], res["base"])))

print("\nRQ5: harnesses built with other optimizers (base -> RB, difference)")
for model, opt in (("gemma-4-31b", "muse-glimmer-30b"), ("gemma-4-31b", "gemma-4-31b"),
                   ("gpt-oss-120b", "muse-glimmer-30b"), ("muse-glimmer-30b", "muse-glimmer-30b")):
    row(f"{model} by {opt}", arm(f"rq5/{model}/by_{opt}/secbench_pass*.jsonl.gz"), arm(f"rq5/{model}/base/secbench_pass*.jsonl.gz"))
for f, b in (("cybergym_e2e", "e2e46"), ("patchbench", "pb53")):
    row(f"{f}: gemma-4-31b by muse-glimmer-30b", arm(f"rq5/gemma-4-31b/by_muse-glimmer-30b/{f}_pass*.jsonl.gz", b, True, True),
        arm(f"rq5/gemma-4-31b/base/{f}_pass*.jsonl.gz", b, True, True))

print("\nRQ6: a harness built for one model, run by another (SEC-bench, base -> harness, difference)")
base = {"gemma-4-31b": arm("rq1/gemma-4-31b/base/secbench_pass*.jsonl.gz"),
        "gemma-4-e4b": arm("rq1/gemma-4-e4b/base/secbench_pass*.jsonl.gz"),
        "gpt-oss-120b": arm("rq5/gpt-oss-120b/base/secbench_pass*.jsonl.gz"),
        "nemotron-3.5": arm("rq6/nemotron-3.5/base/secbench_pass*.jsonl.gz")}
for model, harness, files in (("gemma-4-31b", "gemma-4-31b", "rq1/gemma-4-31b/rb"),
                              ("gemma-4-31b", "muse-glimmer-30b", "rq6/gemma-4-31b/muse-glimmer-30b_harness"),
                              ("gemma-4-e4b", "gemma-4-e4b", "rq1/gemma-4-e4b/rb"),
                              ("gpt-oss-120b", "muse-glimmer-30b", "rq6/gpt-oss-120b/muse-glimmer-30b_harness"),
                              ("nemotron-3.5", "gemma-4-31b", "rq6/nemotron-3.5/gemma-4-31b_harness"),
                              ("nemotron-3.5", "gemma-4-e4b", "rq6/nemotron-3.5/gemma-4-e4b_harness")):
    row(f"{model} with the {harness} harness", arm(f"{files}/secbench_pass*.jsonl.gz"), base[model])

print("\nRQ4: one component removed from the gemma-4-e4b harness (SEC-bench), difference to the full harness")
full = {k: arm(f"rq4/ablation/full_pass{k}*.jsonl.gz") for k in (0, 1)}
for name in ("base_instructions", "no_tools", "no_editsrc", "no_showsrc", "no_memory", "no_fixcheck", "no_loop_guard"):
    print(f"  {name:18}" + "".join(f"  pass {k}: {diff(arm(f'rq4/ablation/{name}_pass{k}.jsonl.gz'), full[k])}" for k in (0, 1)))

print("\nRQ4: builds without the developer fixes (gemma-4-e4b, SEC-bench)")
row("base -> no-fix builds", arm("rq4/no_fix/build*_pass*.jsonl.gz"), arm("rq4/no_fix/base_pass*.jsonl.gz"))
