# Claims

Every sentence and number intended for the site or the email. Evidence paths are relative to the package root; per-half means are computed from rows[] in results/extension-sealed/summary.json (x 100, mean over 9 rows).

## C1

Over 9 splits of Cora, withholding soft targets from half of the test nodes widened the student's gap to the teacher on that half to 7.33 points, against 0.50 points on the half that kept them.

- Label: actual local execution
- Evidence: results/extension-sealed/summary.json#/rows
- Display values: 9, 7.33, 0.50

## C2

The difference of the two gaps, d, averaged 6.83 points (SD 2.02, 95% interval 5.29 to 8.38), and d was positive on 9 of 9 splits.

- Label: actual local execution
- Evidence: results/extension-run.json#/primary/mean_d, results/extension-run.json#/primary/sd_d, results/extension-run.json#/primary/ci95, results/extension-sealed/summary.json#/rows
- Display values: 6.83, 2.02, 95, 5.29, 8.38, 9

## C3

The preregistered outcome rule (mean d above 2 with the lower bound above 0) gives the result supported, with an interval half width of 1.55 points inside the 2.5 point floor.

- Label: locally frozen
- Evidence: results/extension-run.json#/primary/outcome, results/extension-run.json#/primary/half_width, PROTOCOL.md
- Display values: 2, 0, 1.55, 2.5

## C4

The teacher scored 80.83% on the targeted half and 81.19% on the held-out half, so the halves are of similar difficulty.

- Label: actual local execution
- Evidence: results/extension-sealed/summary.json#/rows
- Display values: 80.83, 81.19

## C5

Full GLNN scored 80.78%, the SAGE teacher 81.01% and the MLP 58.68% over the same 9 splits, against 80.54%, 80.52% and 59.22% reported over 10 seeds.

- Label: actual local execution
- Evidence: results/extension-run.json#/secondary, SOURCES.md
- Display values: 80.78, 81.01, 58.68, 9, 80.54, 80.52, 59.22, 10

## C6

Without its own soft target a test node still reaches 73.86%, 15.18 points above the MLP.

- Label: actual local execution
- Evidence: results/extension-sealed/summary.json#/rows
- Display values: 73.86, 15.18

## C7

On teacher-wrong test nodes the student copied the teacher's wrong label on 75.13% of targeted nodes and 45.65% of held-out nodes.

- Label: actual local execution
- Evidence: results/extension-run.json#/secondary/copy_teacher_error_targeted_mean, results/extension-run.json#/secondary/copy_teacher_error_held_mean
- Display values: 75.13, 45.65

## C8

A separately written validator passed 14 of 14 checks, rejected 8 of 8 planted corruptions and recomputed the same mean d.

- Label: separately implemented local validation
- Evidence: results/extension-sealed-validation.json#/checks, results/extension-sealed-validation.json#/corruption_tests
- Display values: 14, 8

## C9

A clean rerun matched 147 of 147 compared fields bit for bit.

- Label: clean rerun
- Evidence: results/rerun.json
- Display values: 147

## C10

The 10 seed baseline row of Table 1, other datasets and the inductive setting are unrun.

- Label: unrun
- Evidence: PROTOCOL.md
- Display values: 10, 1
