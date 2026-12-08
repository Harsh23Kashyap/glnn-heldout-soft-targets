# Protocol: held-out soft targets in GLNN on Cora

## Status at registration

UNRUN; locally frozen on 2026-12-06 by `python3 -m prt seal`. Only the development splits (seeds 100, 101, 102) have been run (results/exposure-ledger.md).

## Question

With the teacher held fixed, how much of GLNN's transductive accuracy on Cora test nodes depends on those nodes having their own teacher soft target during distillation?

## Hypothesis

With lambda = 0 the student fits teacher outputs node by node, so it tracks the teacher more closely on test nodes that had a soft target than on test nodes that did not. Prediction: endpoint d (below) is above 2 points.

## Data

Cora npz from shchur/gnn-benchmark@1e72912 (MIT), sha256 068e22d9...1de2; cleaned to the largest connected component (2,485 nodes, 5,069 edges, 1,433 features, 7 classes). Split rule from upstream: 20 train and 30 validation nodes per class drawn with `np.random.RandomState(seed)`, the remaining 2,135 nodes are test.

## Evaluation cohort

Splits with seeds 0 to 8 (9 splits), fixed now. Per split the 2,135 test nodes are divided by `np.random.RandomState(10000 + seed)` into a targeted half (1,067 nodes) and a held-out half (1,068 nodes). Development slice used before the seal: seeds 100 to 102 only. 9 is the smallest cohort that clears the precision floor (Analysis plan).

## Methods

`scripts/run_extension.py --sealed` per split: train the SAGE teacher once (full neighborhoods, settings in BASELINE_FIDELITY.md); train GLNN with soft targets on all nodes (full GLNN); train a second GLNN with soft targets on all nodes except the held-out half (partial GLNN); train an MLP on labels only. Same seed and hyperparameters for both students; lambda = 0.

## Control

The teacher's own accuracy on each half, which removes half to half difficulty differences; the full GLNN on the same split as the reference for the transductive number; the MLP as the no-graph floor.

## Primary endpoint

d = (partial GLNN accuracy minus teacher accuracy on the targeted half) minus (partial GLNN accuracy minus teacher accuracy on the held-out half), in percentage points, mean over the 9 splits. Numerical target: d above 2 points with the 95% interval lower bound above 0.

## Analysis plan

- Independent unit: the split (seed). Nodes are clustered within a split, so node level tests are not used for the primary endpoint.
- Method: mean of d over 9 splits with a two-sided 95% t interval (8 degrees of freedom).
- Precision floor: interval half width at most 2.5 points. Development SD of d was 3.0 points over 3 splits (results/extension-dev, d = 9.64, 4.03, 4.96). Half width = t(n-1) x 3.0 / sqrt(n): n = 8 gives 2.51, n = 9 gives 2.31, so n = 9.
- Minimum detectable effect at alpha 0.05, power 0.8, n = 9: about (2.31 + 0.89) x 3.0 / 3 = 3.2 points using the t quantiles. The development mean was 6.2 points.
- Discriminating power for the paper's ordering: development GLNN minus MLP was 21.86 points with per split SD under 1 point, so 9 splits resolve the ordering.
- Discordant-pair floor: not applicable to the primary endpoint (the two halves are different nodes). For the mechanism check each half must hold at least 20 teacher-wrong nodes per split; development splits held about 200.
- Equivalence margin for a tie: d within plus or minus 2 points and the 95% interval inside plus or minus 3 points.
- Seeds: 0 to 8, one run each.
- Outcome rules: supported if mean d > 2 and the lower bound > 0; tie if the equivalence rule holds; contradicted if mean d < minus 2 and the upper bound < 0; anything else is inconclusive.

## Secondary measures

- Mechanism check: share of teacher-wrong test nodes where the partial GLNN gives the same wrong label, targeted half vs held-out half (development: 74.2% vs 45.8%).
- Student teacher agreement on each half.
- Full GLNN, SAGE and MLP test accuracy over the 9 splits against the Table 1 row.

## Costs

CPU only; measured 1.7 to 4.0 seconds per split for three models in development; the sealed run trains four models per split, estimated under 2 minutes total.

## Rerun tolerance

A clean rerun of the sealed runner on the same machine and lockfile must reproduce mean d within 0.5 points and the outcome category unchanged.

## Failure handling

A crash or a broken seal check stops the run; the failed directory and its log are kept, and any fix goes in AMENDMENT-1.md with a new run directory. If the full GLNN mean falls outside the BASELINE_FIDELITY.md tolerance on the sealed splits, the primary endpoint is still reported but flagged.

## Validation scope

Validated: the data cleaning against Table 5 counts and the split sizes and disjointness (tests/test_glnn.py); the baseline ordering on 3 development splits. Not validated: equality with upstream DGL outputs (no released outputs exist), neighbor sampling during teacher training, other datasets, the inductive setting.

## Unrun

- The sealed run: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py extension-sealed --sealed`
- The full 10 seed baseline row (seeds 0 to 9) was not run.
- Literature novelty search (quick depth).
