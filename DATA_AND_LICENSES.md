# Data and licenses

## Data

- Cora npz, `data/npz/cora.npz` from shchur/gnn-benchmark at commit 1e72912a0810cdf27ae54fd589a3b43358a2b161 (MIT). Download: https://raw.githubusercontent.com/shchur/gnn-benchmark/1e72912a0810cdf27ae54fd589a3b43358a2b161/data/npz/cora.npz. sha256 068e22d90c3849b4057dfb05851741428992af058efcd4e7ebb4186f3d581de2, 0.54 MB. It is byte-identical to the copy the GLNN code uses. Not bundled here; place it at `../../cache/datasets/cpf-npz/cora.npz` relative to this folder.
- After cleaning to the largest connected component: 2,485 nodes, 5,069 edges, 1,433 features, 7 classes (matches Table 5 of the paper; checked by tests/test_glnn.py).
- Cora is a citation graph of research papers with bag-of-words features. It holds no personal data.

## Licenses

- Code and text in this package: MIT (LICENSE).
- GLNN reference code (snap-research/graphless-neural-networks at 80d0f8ea66ad49b27336f9c02691ca16a6dc1dd2): MIT, Copyright Snap Inc. 2021. Read only; src/glnn.py is a separate reimplementation and contains no copied code.
- Python dependencies, pinned in environment/uv.lock: torch 2.12.0 (BSD-3-Clause), numpy 2.2.6 (BSD-3-Clause), scipy 1.15.3 (BSD-3-Clause), pytest 8.3.5 (MIT).
- Site build tools (development only, not shipped in website/dist): Vite (MIT), TypeScript (Apache-2.0).
- The paper itself (arXiv 2110.08727v2) is cited, not redistributed.
