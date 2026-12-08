# Substance

## What an expert learns

On Cora with a fixed SAGE teacher, a GLNN student loses 7.33 points against the teacher on test nodes whose soft targets were withheld and 0.50 points on nodes that kept them, so GLNN's close transductive match to the teacher relies on test nodes having their own soft target (mean d 6.83 points, 95% interval 5.29 to 8.38, 9 splits).

## Strongest objection

The withheld nodes stay in the graph the teacher was trained on, and only one dataset, one teacher and lambda = 0 were tested, with full neighborhood teacher training instead of upstream's sampling. The effect could shrink with a nonzero label loss weight or on denser graphs, and the paper's own inductive split already shows a related drop, so the new information is the size of the gap under a controlled half split, not its existence.

## Auditor verdict

Accept. All 10 claims in claims.json trace to the sealed rows, results/extension-run.json, the validation record (14 of 14 checks, 8 of 8 planted corruptions rejected) or the clean rerun (147 of 147 fields identical); the headline numbers recompute from the 9 rows (mean d 6.83, SD 2.02, gaps 0.50 and 7.33). The result is narrow (one dataset, one teacher, lambda 0) and the objection above stands, but it is a controlled, preregistered measurement, not a thin one.
