# Environment

Fresh machine setup, CPU only:

1. Install uv (0.11.31 used here).
2. `cd environment && uv sync` (creates `.venv` from `uv.lock`, downloads CPython 3.12 if missing).
3. Put the Cora npz from https://github.com/shchur/gnn-benchmark (commit 1e72912a0810cdf27ae54fd589a3b43358a2b161, `data/npz/cora.npz`, sha256 068e22d90c3849b4057dfb05851741428992af058efcd4e7ebb4186f3d581de2) at `../../cache/datasets/cpf-npz/cora.npz` relative to the package.
4. Check: `environment/.venv/bin/python -m pytest -q tests` from the package root.
5. Baseline: `environment/.venv/bin/python scripts/run_baseline.py <new_name> 100 101 102`. Extension: `environment/.venv/bin/python scripts/run_extension.py <new_name> --sealed`.
