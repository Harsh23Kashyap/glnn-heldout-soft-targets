# Ideas

## Candidates

1. Held-out soft targets with a fixed teacher: per split, randomly withhold soft targets from half of the test nodes, keep the teacher identical, and compare the student on the two halves. Cost: one extra student per split.
2. Lambda sweep: the paper reports lambda = 0 only (A.3); test lambda in {0, 0.5, 0.9} on Cora. Cost: 3 students per split. Less direct as a test of a mechanism.
3. Teacher-error copying: on test nodes the teacher gets wrong, measure how often GLNN gives the same wrong label as the teacher, against an MLP. Folded into candidate 1 as the mechanism check.

## Novelty check

Not searched (quick depth). The closest work met in the reading is the paper's own inductive setting (Table 3, Section 5.2), which withholds nodes from both teacher and student; candidate 1 differs by keeping the teacher fixed.

## Chosen hypothesis

Candidate 1. Mechanism: with lambda = 0 the student is trained only to match teacher outputs, so on a node that has a soft target it can fit that node's teacher output directly, while on a node without one it must generalize from features. Prediction: endpoint d = (student minus teacher accuracy on targeted test nodes) minus (the same on held-out test nodes) is positive and above 2 points. Mechanism check: the student agrees with the teacher's wrong labels more often on targeted nodes than on held-out nodes. Distinguishable outcomes: d above 2 points with higher error copying on targeted nodes supports the mechanism; d within plus or minus 2 points is a tie (gain generalizes); d below minus 2 points contradicts it.
