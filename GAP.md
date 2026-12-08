# Gap

## Demonstrated

GLNN (arXiv 2110.08727v2) trains a GraphSAGE teacher, then trains a graph-free MLP on the teacher's soft predictions. On Cora, transductive, 10 seeds, Table 1 reports SAGE 80.52, MLP 59.22 and GLNN 80.54 (test accuracy, percent). Assumptions: 20 labeled nodes per class, lambda = 0 (soft targets only, A.3), and soft targets computed for every node, test nodes included (5.2, A.5).

## Reproducible here

Yes, on CPU in seconds per split. A PyTorch reimplementation on 3 development splits (seeds 100 to 102) gives SAGE 80.72, MLP 58.55 and GLNN 80.41 (BASELINE_FIDELITY.md).

## Weakness

In the transductive setting every test node receives its own teacher soft target, so the student can fit the answer for the node it is later scored on. The paper's inductive setting (Table 3: Cora GLNN 73.82 vs 79.39 transductive) removes inductive nodes from the teacher's graph as well, so it changes two things at once: the teacher's view and the student's targets. How much of the 21 point gain over the MLP comes from fitting targets on the evaluated nodes, with the teacher held fixed, is not isolated.

## Prior work

- The paper itself: the inductive and production settings (Section 5.2, Table 3) and the note that transductive soft targets are "less practical" (A.5). It does not hold the teacher fixed while withholding targets.
- No literature search was run at quick depth.

## Outcomes

- Useful: the student is more accurate, relative to the teacher, on test nodes that had a soft target than on those that did not (endpoint d above the equivalence margin), with the mechanism check pointing the same way.
- Tie: d inside plus or minus 2 points, which would mean the transductive gain generalizes from features rather than from per node targets.
- Failure: the pipeline no longer reproduces the paper's ordering on the sealed splits, or the interval is too wide to separate a tie from an effect.
