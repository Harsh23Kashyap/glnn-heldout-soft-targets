# Paper selection

Express depth: at most 2 candidates, first one that passes the feasibility gate wins. Checked 2026-12-06.

## Candidate 1: Graph-less Neural Networks: Teaching Old MLPs New Tricks via Distillation (GLNN)

- Venue and year: ICLR 2022 (page 1 header of the arXiv version).
- Open access: https://arxiv.org/abs/2110.08727 (v2, 23 Mar 2022).
- Authors: Shichang Zhang (UCLA), Yozen Liu (Snap Inc.), Yizhou Sun (UCLA), Neil Shah (Snap Inc.). Yizhou Sun is third of 4 authors, with a UCLA affiliation printed on page 1. Author list matches the arXiv API record.
- Code: https://github.com/snap-research/graphless-neural-networks at commit 80d0f8ea66ad49b27336f9c02691ca16a6dc1dd2. LICENSE file read: MIT text, "Copyright Snap Inc. 2021."
- Data: Cora as a CPF `.npz` file. The CPF repository (https://github.com/BUPT-GAMMA/CPF, commit 389c01aaf238689ee7b1e5aba127842341e123b6) has no LICENSE file. The same file is byte-identical (sha256 068e22d90c3849b4057dfb05851741428992af058efcd4e7ebb4186f3d581de2) to `data/npz/cora.npz` in https://github.com/shchur/gnn-benchmark (commit 1e72912a0810cdf27ae54fd589a3b43358a2b161), which carries an MIT license, so the data is taken from that source. The arrays load with `allow_pickle=False`.

### Feasibility gate

- Authorship: pass (above).
- Access: pass, arXiv PDF downloaded.
- Artifact: pass, MIT code with run scripts `experiments/sage_cpf.sh` and `experiments/glnn_cpf.sh`.
- Data: pass, public 0.54 MB file under MIT.
- Compute fit: pass on estimate. Cora has 2,485 nodes in its largest component (paper Table 5); a 2-layer SAGE teacher (hidden 128) and an MLP student trained for at most 200 epochs are small. Estimate, not measured: under 5 minutes per seed set on a laptop CPU, so the primary run plus a clean rerun fits in 30 minutes.
- Tooling risk: the repo pins torch 1.7.0 and dgl 0.6.1, which do not install on current Python. DGL 2.1.0 has macOS arm64 wheels on PyPI for Python 3.10 to 3.12; DGL 2.2.1 has none. Fallback: reimplement the SAGE (GCN aggregator) teacher and MLP student in plain PyTorch. No compile step either way.
- Scale: the primary effect (MLP 59.22 to GLNN 80.54 on Cora, Table 1) is a single small dataset, so no downscaling is needed.
- Gate result: pass.

### Substance scores

- Scientific value 24/30: a clear claim (distilled MLPs match GNN accuracy without graph access at inference) with a 21-point gap to test.
- Centrality 20/25: graph learning is core to the professor's work; she is a co-author, not the lead author.
- Headroom 15/20: the paper reports lambda = 0 only and leaves soft-target choices open (Appendix A.3, A.5).
- Scale invariance 14/15: the Cora result needs no scaling down.
- Application and fit 8/10: pip-installable PyTorch code, CPU only, public data.
- Total: 81/100.

## Candidate 2: Heterogeneous Graph Transformer (HGT)

- Venue and year: WWW 2020 (arXiv comment "Published on WWW 2020").
- Open access: https://arxiv.org/abs/2003.01332 (v1).
- Authors: Ziniu Hu, Yuxiao Dong, Kuansan Wang, Yizhou Sun (arXiv API record).
- Not evaluated further: candidate 1 passed the gate first, so its code license, data and compute fit were not checked.

## Decision

Chosen paper: Graph-less Neural Networks (arXiv 2110.08727v2), reproducing the transductive Cora row of Table 1 (SAGE 80.52 plus or minus 1.77, MLP 59.22 plus or minus 1.31, GLNN 80.54 plus or minus 1.35, 10 seeds). It passed every gate item, runs on CPU with public MIT data, and its main effect shows at full size.
