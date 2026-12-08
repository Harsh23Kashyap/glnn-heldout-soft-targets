# Feasibility

Checked 2026-12-06.

- Machine: Apple silicon, macOS (Darwin 25.6.0), CPU only.
- Tools: uv 0.11.31, CPython 3.12.13 (uv managed), torch 2.12.0, numpy 2.2.6, scipy 1.15.3, pytest 8.3.5. Lockfile: `environment/uv.lock` (sha256 dd13f59f611a5e3dca2627851696a9b1323b0d67f11e47777fb7c9771b6ad937).
- Install commands used: `cd environment && uv lock && uv sync`.
- Upstream route rejected: the repository pins torch 1.7.0 and dgl 0.6.1, which have no wheels for this Python. DGL 2.1.0 was not tried; the model is two linear layers and a mean aggregation, so `src/glnn.py` reimplements it in plain PyTorch.
- Input: Cora npz, sha256 068e22d90c3849b4057dfb05851741428992af058efcd4e7ebb4186f3d581de2, from shchur/gnn-benchmark@1e72912 (MIT), stored at `cache/datasets/cpf-npz/cora.npz`, loaded with `allow_pickle=False`.
- Preflight: `environment/.venv/bin/python -m pytest -q tests` gives 4 passed. The cleaned graph has 2,485 nodes and 5,069 undirected edges, matching paper Table 5.
- Run time measured: 1.7 to 4.0 seconds per split for SAGE plus MLP plus GLNN (results/baseline-dev/progress.jsonl). The sealed extension run of 9 splits is expected to take under 2 minutes (estimate from the 3 development splits).
