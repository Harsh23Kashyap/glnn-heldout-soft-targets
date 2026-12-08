# tests

`test_glnn.py` has 4 checks: the cleaned graph matches Table 5 of the paper (2,485 nodes, 5,069 edges), the split sizes are disjoint, the propagation operator rows sum to one, and the two halves partition the test set. Run with `environment/.venv/bin/python -m pytest -q tests` from the package root; it needs the Cora npz in the shared cache.
