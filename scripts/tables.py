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
IDS = {b: set(open(f"{ROOT}/data/{p}.txt").read().split()) for b, p in
       (("cve", "cve200"), ("e2e", "e2e41"), ("pb", "pb53"), ("e2e46", "e2e46"))}


def real_fix(patch):
    files = re.findall(r"^diff --git a/(\S+)", patch or "", re.M)
    return any(not re.search(r"test|fuzz", f, re.I) for f in files)


def arm(pattern, bench="cve", full=False, strict=False):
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


print("Table II: repair rate (%) on SEC-bench / CyberGym-E2E / PatchBench")
for ex, name in (("31b", "Gemma-4-31B"), ("e4b", "Gemma-4-E4B")):
    print(f" {name}")
    for m in ("vanilla", "evorepair", "contrafix", "rlvr", "weight_edit", "rb"):
        print(f"  {m:12}" + "".join(f"{rate(arm(f'main/{ex}/{m}/{b}_s*.jsonl.gz', b, m == 'evorepair')):8.1f}" for b in ("cve", "e2e", "pb")))
    print("  RB - vanilla" + "".join(f"  {b}: " + diff(arm(f"main/{ex}/rb/{b}_s*.jsonl.gz", b),
                                                      arm(f"main/{ex}/vanilla/{b}_s*.jsonl.gz", b)) for b in ("cve", "e2e", "pb")))
print(" GPT-OSS-120B (CyberGym-E2E on 46 tasks; E2E and PatchBench verdicts are strict)")
oss = {m: [arm(f"main/oss/{m}/{b}_s*.jsonl.gz", b) for b in ("cve", "e2e46", "pb")] for m in ("vanilla", "rb")}
for m in ("vanilla", "rb"):
    print(f"  {m:12}" + "".join(f"{rate(a):8.1f}" for a in oss[m]))
print("  RB - vanilla" + "".join(f"  {b}: " + diff(r, v) for b, r, v in zip(("cve", "e2e", "pb"), oss["rb"], oss["vanilla"])))

print("\nTable VI: harnesses built with open-weight optimizers (SEC-bench, vanilla -> RB, difference)")
O = "open_optimizers"
row("Gemma-4-31B <- Muse-Glimmer-30B", arm(f"{O}/gemma31b_rb_glimmeropt_s*.jsonl.gz"), arm(f"{O}/gemma31b_vanilla_s*.jsonl.gz"))
row("Gemma-4-31B <- Gemma-4-31B", arm(f"{O}/gemma31b_rb_selfopt_s*.jsonl.gz"), arm(f"{O}/gemma31b_vanilla_s*.jsonl.gz"))
row("GPT-OSS-120B <- Muse-Glimmer-30B", arm(f"{O}/gptoss120b_rb_glimmeropt_s*.jsonl.gz"), arm(f"{O}/gptoss120b_vanilla_s*.jsonl.gz"))
row("Muse-Glimmer-30B <- Muse-Glimmer-30B", arm(f"{O}/glimmer30b_rb_glimmeropt_s*.jsonl.gz"), arm(f"{O}/glimmer30b_vanilla_s*.jsonl.gz"))
row("CyberGym-E2E, Gemma-4-31B <- Muse-Glimmer-30B", arm(f"{O}/e2e46/gemma31b_rb_glimmeropt_s*.jsonl.gz", "e2e46", True, True),
    arm(f"{O}/e2e46/gemma31b_vanilla_s*.jsonl.gz", "e2e46", True, True))
row("PatchBench, Gemma-4-31B <- Muse-Glimmer-30B", arm(f"{O}/patchbench53/gemma31b_rb_glimmeropt_s*.jsonl.gz", "pb", True, True),
    arm(f"{O}/patchbench53/gemma31b_vanilla_s*.jsonl.gz", "pb", True, True))
row("RLVR -> RB (Gemma-4-31B, Muse-Glimmer-30B)", arm(f"{O}/vs_rlvr/gemma31b_rb_glimmeropt_s*.jsonl.gz"),
    arm("main/31b/rlvr/cve_s*.jsonl.gz"))

print("\nTransfer: a built harness run by another model (SEC-bench, vanilla -> harness, difference)")
g31, e4b = arm("main/31b/vanilla/cve_s*.jsonl.gz"), arm("main/e4b/vanilla/cve_s*.jsonl.gz")
nemo, oss = arm("transfer/nemotron_vanilla_s*.jsonl.gz"), arm(f"{O}/gptoss120b_vanilla_s*.jsonl.gz")
row("Gemma-4-31B <- own harness", arm("main/31b/rb/cve_s*.jsonl.gz"), g31)
row("Gemma-4-31B <- Muse-Glimmer-30B harness", arm("transfer/gemma31b_x_glimmer_harness_s*.jsonl.gz"), g31)
row("Gemma-4-E4B <- own harness", arm("main/e4b/rb/cve_s*.jsonl.gz"), e4b)
row("GPT-OSS-120B <- Muse-Glimmer-30B harness", arm("transfer/gptoss120b_x_glimmer_harness_s*.jsonl.gz"), oss)
row("Nemotron-3.5 <- Gemma-4-31B harness", arm("transfer/nemotron_x_gemma31b_harness_s*.jsonl.gz"), nemo)
row("Nemotron-3.5 <- Gemma-4-E4B harness", arm("transfer/nemotron_x_e4b_harness_s*.jsonl.gz"), nemo)

print("\nAblation (Gemma-4-E4B, SEC-bench): one component removed, difference to the built harness")
full = {0: arm("ablation/full_s0_pass*.jsonl.gz"), 1: arm("ablation/full_s1.jsonl.gz")}
for name, lab in (("baserole", "vanilla instructions"), ("notools", "all three tools"), ("noeditsrc", "editsrc"),
                  ("noshowsrc", "showsrc"), ("nomem", "memory notes"), ("nofixcheck", "fixcheck"), ("noloopguard", "loop guard")):
    print(f"  {lab:22}" + "".join(f"  seed {s}: {diff(arm(f'ablation/{name}_s{s}.jsonl.gz'), full[s])}" for s in (0, 1)))

print("\nBuilds without the developer fix (Gemma-4-E4B, SEC-bench)")
row("vanilla -> no-fix builds", arm("nogold/e4b_nogold_build*_pass*.jsonl.gz"), arm("nogold/e4b_vanilla_pass*.jsonl.gz"))
