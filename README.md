# Held-out soft targets in GLNN on Cora

A small reproduction and extension of Zhang, Liu, Sun and Shah, "Graph-less Neural Networks: Teaching Old MLPs New Tricks via Distillation" (arXiv 2110.08727v2, ICLR 2022), with a static site that lets a reader step through every split.

## Question

In the transductive setting, GLNN's MLP student learns from the teacher's soft targets on every node, test nodes included. How much of the student's match to the teacher on a test node depends on that node having its own soft target?

## Finding

Over 9 splits of Cora (seeds 0 to 8), with 2,135 test nodes per split divided into a targeted half (1,067 nodes) and a held-out half (1,068 nodes) and the SAGE teacher held fixed:

- The student trails the teacher by 0.50 points on the targeted half and by 7.33 points on the held-out half.
- The difference of the two gaps, d, averages 6.83 points (SD 2.02, 95% t interval 5.29 to 8.38) and is positive on 9 of 9 splits. The preregistered rule (mean d above 2, lower bound above 0) gives "supported".
- Control: the teacher scores 80.83% on the targeted half and 81.19% on the held-out half, so the halves are of similar difficulty.
- Without its own soft target a test node still reaches 73.86%, 15.18 points above the label-only MLP (58.68%).

Main limit: one dataset, one teacher, lambda = 0, and the held-out half is a random half, not the paper's inductive split. Details are in FINDINGS.md and CLAIMS.md.

## What is here

- Reproduced: the Table 1 Cora transductive row. Over the same 9 splits, GLNN 80.78%, SAGE 81.01%, MLP 58.68%; the paper reports 80.54%, 80.52% and 59.22% over 10 seeds. Three development splits (seeds 100 to 102) gave 80.41%, 80.72% and 58.55%.
- Extended and measured: the held-out soft target ablation above, frozen in PROTOCOL.md before it ran (results/freeze.json).
- Application: `website/` is a static page with a split bench: pick any of the 9 splits, compare two, step through them, and export a split as JSON with the data sha256 and claim ids.

## Install and run

Requirements: uv (0.11.31 used), Node.js with npm, and the Cora npz described in environment/README.md placed at `../../cache/datasets/cpf-npz/cora.npz` relative to this folder (sha256 068e22d90c3849b4057dfb05851741428992af058efcd4e7ebb4186f3d581de2).

```
cd environment && uv sync && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python validate/validate_extension.py extension-sealed --dry
environment/.venv/bin/python scripts/run_extension.py <new_run_name> --sealed
environment/.venv/bin/python scripts/run_baseline.py <new_run_name> 100 101 102
cd website && npm ci && npm run build && npm run check && npm run preview
```

The extension run took 58.8 seconds on a laptop CPU. Each run script stops if the run folder already exists, so give every rerun a new name; `--sealed` also stops unless the seal in results/freeze.json still holds. `npm run preview` serves on 127.0.0.1 only.

## Evidence labels

- actual local execution: the baseline and the extension run (results/extension-sealed, results/baseline-dev).
- locally frozen: PROTOCOL.md, src, scripts, tests and the lock file, sealed in results/freeze.json.
- separately implemented local validation: validate/validate_extension.py passed 14 of 14 checks and rejected 8 of 8 planted corruptions.
- clean rerun: 147 of 147 compared fields matched bit for bit (results/rerun.json).
- locally QA checked: the site passed 39 of 39 QA checks (qa/qa-report.json).
- unrun: the 10 seed baseline row (seeds 0 to 9), other datasets, the inductive setting and a literature search for prior work on this ablation.

## Limits

- One dataset (Cora), one teacher (SAGE), lambda = 0.
- The teacher trains with full neighborhoods, not the 5,5 neighbor sampling used upstream, and torch 2.12.0 on CPU replaces torch 1.7.0 with DGL. Means and ordering are comparable with the paper; per seed numbers are not.
- No upstream outputs exist, so equality with the authors' code is not checked.

## Licenses and credits

Our code is MIT (LICENSE). The GLNN reference code (MIT, Snap Inc.) was read for the method and not copied. The Cora npz comes from shchur/gnn-benchmark (MIT). See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

This project was written with help from an AI coding assistant, and every number was checked against the saved run outputs. It is not affiliated with or endorsed by the paper's authors, Snap Inc. or UCLA.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
