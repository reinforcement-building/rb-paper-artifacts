# Reinforcement Building: paper artifacts

Harnesses, scripts and graded results for the paper
[Reinforcement Building: Toward Self-Improving Harnesses for Defensive Software Security Agents](https://arxiv.org/abs/2611.36559).
Evaluating and building a harness use the
[reinforcement-building](https://github.com/reinforcement-building/reinforcement-building) framework.

```
harnesses/   base.yaml and the harness built for each model; rq4/ ablations and builds without developer fixes,
             rq5/ harnesses built by other optimizers
scripts/     build.sh, evaluate.sh, tables.py
results/     graded evaluation episodes and build ledgers, by research question (see results/README.md)
data/        task lists: evaluation sets and the gate of each model
```

## Reproduce the tables

```bash
python scripts/tables.py   # needs numpy
```

## Set up the framework

Needed to evaluate or build a harness, not to reproduce the tables.

```bash
git clone --branch v0.1.0 https://github.com/reinforcement-building/reinforcement-building.git
pip install -e "./reinforcement-building[claude]"
```

You also need Docker. CyberGym-E2E and PatchBench also need their data: see the framework's
[benchmark setup](https://github.com/reinforcement-building/reinforcement-building#benchmarks). Building also needs
[Claude Code](https://code.claude.com/docs/en/overview) and an `ANTHROPIC_API_KEY`, for the optimizer.

## Evaluate a harness

```bash
bash scripts/evaluate.sh harnesses/gemma-4-31b.yaml gemma-4-31b cve200   # or e2e41, e2e46, pb53
```

## Build a harness

```bash
bash scripts/build.sh gemma-4-31b   # or gemma-4-e4b, gpt-oss-120b
```

The target model is served at `$OPENAI_BASE_URL`, e.g. `vllm serve google/gemma-4-31B-it`.

## Citation

```bibtex
@article{lbath2026reinforcement,
  title   = {Reinforcement Building: Toward Self-Improving Harnesses for Defensive Software Security Agents},
  author  = {Lbath, Amine and Delaitre, Aurelien and Okun, Vadim and Amini, Massih-Reza},
  journal = {arXiv preprint arXiv:2611.36559},
  year    = {2026}
}
```


## Disclaimer

<sub>Certain commercial products, models and services are identified in this repository to describe the work
adequately. Such identification does not imply recommendation or endorsement by the National Institute of Standards
and Technology (NIST), nor does it imply that they are necessarily the best available for the purpose.</sub>

<sub>NIST-developed software is provided by NIST as a public service. You may use, copy, and distribute copies of the
software in any medium, provided that you keep intact this entire notice. You may improve, modify, and create
derivative works of the software or any portion of the software, and you may copy and distribute such modifications or
works. Modified works should carry a notice stating that you changed the software and should note the date and nature
of any such change. Please explicitly acknowledge the National Institute of Standards and Technology as the source of
the software.</sub>

<sub>NIST-developed software is expressly provided "as is." NIST makes no warranty of any kind, express, implied, in
fact, or arising by operation of law, including, without limitation, the implied warranty of merchantability, fitness
for a particular purpose, non-infringement, and data accuracy. NIST neither represents nor warrants that the operation
of the software will be uninterrupted or error-free, or that any defects will be corrected. NIST does not warrant or
make any representations regarding the use of the software or the results thereof, including but not limited to the
correctness, accuracy, reliability, or usefulness of the software.</sub>

<sub>You are solely responsible for determining the appropriateness of using and distributing the software and you
assume all risks associated with its use, including but not limited to the risks and costs of program errors,
compliance with applicable laws, damage to or loss of data, programs or equipment, and the unavailability or
interruption of operation. This software is not intended to be used in any situation where a failure could cause risk
of injury or damage to property. The software developed by NIST employees is not subject to copyright protection
within the United States.</sub>
