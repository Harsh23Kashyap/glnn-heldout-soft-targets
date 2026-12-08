# Findings: held-out soft targets in GLNN on Cora

Paper: Zhang, Liu, Sun and Shah, "Graph-less Neural Networks: Teaching Old MLPs New Tricks via Distillation" (arXiv 2110.08727v2, ICLR 2022). Setting: Cora, transductive, plain PyTorch reimplementation, CPU.

## Primary result

With the SAGE teacher held fixed, a GLNN student trained without soft targets for half of the test nodes tracks the teacher less closely on that half. Over 9 splits (seeds 0 to 8), each with 2,135 test nodes divided into a targeted half (1,067 nodes) and a held-out half (1,068 nodes):

- Targeted half: student 80.33% vs teacher 80.83%, a gap of 0.50 points.
- Held-out half: student 73.86% vs teacher 81.19%, a gap of 7.33 points.
- Endpoint d (difference of the two gaps): mean 6.83 points, SD 2.02, 95% t interval 5.29 to 8.38 (8 degrees of freedom). d was positive on 9 of 9 splits, ranging from 4.68 to 10.67.

The preregistered rule (mean d above 2 with the lower bound above 0) gives the outcome "supported". The interval half width is 1.55 points, inside the 2.5 point precision floor. Label: actual local execution, locally frozen protocol.

## Control

The teacher's own accuracy on each half differs by 0.36 points (80.83% vs 81.19%), so the halves are of similar difficulty and the 6.83 point d is not a half to half difficulty effect. The full GLNN, trained with soft targets on every node, scored 80.78% over the same 9 splits, against 81.01% for the SAGE teacher and 58.68% for an MLP trained on labels only. The paper reports 80.54%, 80.52% and 59.22% for the same three models over 10 seeds, so the full GLNN sits within the stated 4 point baseline tolerance and the primary endpoint is not flagged.

Mechanism check: among test nodes the teacher gets wrong, the partial student gives the same wrong label on 75.13% of targeted nodes vs 45.65% of held-out nodes. Student and teacher agree on 91.68% of targeted nodes vs 76.19% of held-out nodes.

## What failed

Nothing in the sealed run. It ran once, exited 0 and took 58.8 seconds; no amendment was needed.

## Checks on the result

- Separately implemented local validation: a validator that imports nothing from the package code rebuilt the cleaning and both splits with numpy and scipy, passed 14 of 14 checks and rejected 8 of 8 planted corruptions. It recomputed mean d 6.8347 and the same interval.
- Clean rerun: a second run in a stripped environment matched 147 of 147 compared fields bit for bit (timings excluded), with mean d 6.8347 in both.

## How this relates to the paper

This does not contradict Table 1. The full GLNN number agrees with the paper. The result adds a qualification: on Cora, the student's close match to the teacher on a test node (a 0.50 point gap) depends on that node having its own teacher soft target during distillation. Without one, the gap grows to 7.33 points. The student still scores 73.86% on those nodes, 15.18 points above the 58.68% MLP, so graph information still reaches nodes without a soft target, only less of it. The paper's production setting (Table 3, Cora) reports an inductive GLNN at 73.82% vs SAGE at 81.33%, with 20% of test nodes in the inductive set. That is a related question with a different split design; this study does not reproduce it, and the closeness of 73.82% to our 73.86% is not evidence that the two setups match.

## Limits

- One dataset (Cora), one teacher (SAGE), lambda = 0. Other datasets, teachers and lambda values are untested.
- The teacher is trained with full neighborhoods, not the 5,5 neighbor sampling upstream uses in training. Torch 2.12.0 on Apple CPU replaces torch 1.7.0 and DGL, so per seed numbers are not comparable with the paper, only means and ordering.
- The held-out half is a random half of the test set. It is not the paper's inductive split, which uses 20% of test nodes and a different design.
- 9 splits. The interval is narrow relative to the effect, but node level variation within a split is not modelled beyond using the split as the unit.
- No upstream outputs exist, so equality with the authors' DGL code is not checked.

## Unrun

- The 10 seed baseline row of Table 1 (seeds 0 to 9) for SAGE, MLP and GLNN. Only 3 development splits (seeds 100 to 102) and the 9 cohort splits have been run.
- A literature search for prior work on this ablation (skipped at quick depth).
- Other datasets in Table 1 and the inductive setting.
