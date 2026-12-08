# Baseline fidelity

Written 2026-12-06 before any baseline run. Results appended under Verdict after the run.

## Reported

Table 1 of arXiv 2110.08727v2, Cora, transductive, 10 seeds: SAGE 80.52 plus or minus 1.77, MLP 59.22 plus or minus 1.31, GLNN 80.54 plus or minus 1.35 (test accuracy, percent). The authors release code (MIT, commit 80d0f8e) but no teacher outputs, logs or checkpoints, so the baseline is a fresh run, not a released-output replay.

## Ours

- Code: plain PyTorch reimplementation in `src/glnn.py`; DGL 0.6.1 and torch 1.7.0 do not install on this machine.
- Data: the same Cora npz (sha256 068e22d9...1de2), same cleaning (unweighted, undirected, no self loops, largest component) and the same 20 per class train, 30 per class validation split rule with `np.random.RandomState(seed)`.
- Teacher: SAGE with the GCN aggregator, 2 layers, hidden 128, Adam lr 0.01, weight decay 0.0005, dropout 0. Difference: full neighborhoods in training instead of 5,5 neighbor sampling (upstream also uses full neighborhoods at inference).
- Student and MLP: 2 layers, hidden 128, lr 0.01, weight decay 0.005, dropout 0.6, batch 512, lambda 0, soft targets on all nodes. Same 200 epoch cap, patience 50, model kept at best validation accuracy.
- Seeds: development slice only, seeds 100, 101, 102 (3 splits). The paper's seeds 0 to 9 are kept for the sealed run.
- Torch 2.12.0 on Apple CPU instead of torch 1.7.0; random streams differ, so per seed numbers are not comparable, only means and ordering.

## Tolerance

Stated before running. On 3 development splits:
- Ordering: GLNN mean minus MLP mean at least 10 points, and GLNN mean within 4 points of SAGE mean.
- Level: SAGE and GLNN means each within 4 points of the reported 80.52 and 80.54; MLP mean within 5 points of 59.22. With a per split SD near 1.8 points, a 3 split mean has an SE near 1.0, so 4 points is about 4 SE.
- Outside tolerance: record the gap, check the aggregator and the split code against upstream once, and if still outside, keep the result and continue with the ordering claim only.

## Verdict

Run 2026-12-06, `results/baseline-dev/` (receipt `results/receipts/baseline-dev.json.gz`), actual local execution, 3 development splits:

| Model | Seed 100 | Seed 101 | Seed 102 | Mean | Reported (10 seeds) |
|---|---|---|---|---|---|
| SAGE | 81.45 | 80.56 | 80.14 | 80.72 | 80.52 |
| MLP | 59.06 | 58.50 | 58.08 | 58.55 | 59.22 |
| GLNN | 80.94 | 79.81 | 80.47 | 80.41 | 80.54 |

Within tolerance: GLNN minus MLP is 21.86 points (needed at least 10), GLNN is 0.31 points below SAGE (allowed 4), and each mean is within 0.7 points of the reported value. Three splits are a development check, not a reproduction of the 10 seed row.
