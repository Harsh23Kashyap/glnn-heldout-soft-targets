import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
import glnn  # noqa: E402

CORA = os.path.join(PKG, "..", "..", "cache", "datasets", "cpf-npz", "cora.npz")


@pytest.fixture(scope="module")
def data():
    return glnn.load_cora(CORA)


def test_lcc_matches_paper_table5(data):
    adj, feats, labels = data
    assert adj.shape[0] == 2485 and feats.shape[1] == 1433 and labels.max() + 1 == 7
    assert adj.nnz // 2 == 5069
    assert (adj != adj.T).nnz == 0 and adj.diagonal().sum() == 0


def test_split_sizes_disjoint(data):
    _, _, labels = data
    tr, va, te = glnn.split(labels, 0)
    assert len(tr) == 140 and len(va) == 210 and len(te) == 2485 - 350
    assert not set(tr) & set(va) and not set(te) & (set(tr) | set(va))
    assert np.array_equal(glnn.split(labels, 0)[0], tr)


def test_operator_rows_sum_to_one(data):
    adj, _, _ = data
    op = glnn.sage_operator(adj).to_dense()
    assert np.allclose(op.sum(1).numpy(), 1.0, atol=1e-5)


def test_halves_partition_test(data):
    sys.path.insert(0, os.path.join(PKG, "scripts"))
    import run_extension
    _, _, labels = data
    te = glnn.split(labels, 3)[2]
    a, b = run_extension.halves(te, 3)
    assert len(a) + len(b) == len(te) and not set(a.tolist()) & set(b.tolist())
