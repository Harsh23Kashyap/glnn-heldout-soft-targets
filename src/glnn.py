"""Plain PyTorch reimplementation of the GLNN Cora transductive pipeline (arXiv 2110.08727).

Follows snap-research/graphless-neural-networks@80d0f8e (MIT) in data handling, split,
hyperparameters and training loop; the DGL SAGEConv "gcn" layer is rewritten as a dense
sparse-matrix product with full neighborhoods instead of 5,5 neighbor sampling.
"""
import copy

import numpy as np
import scipy.sparse as sp
import torch
import torch.nn as nn
import torch.nn.functional as F

SAGE_CONF = dict(lr=0.01, weight_decay=0.0005, dropout=0.0)
MLP_CONF = dict(lr=0.01, weight_decay=0.005, dropout=0.6)
HIDDEN, LAYERS, BATCH = 128, 2, 512
MAX_EPOCH, PATIENCE = 200, 50


def set_seed(seed):
    torch.manual_seed(seed)
    np.random.seed(seed)


def load_cora(path):
    z = np.load(path, allow_pickle=False)
    adj = sp.csr_matrix((z["adj_data"], z["adj_indices"], z["adj_indptr"]), shape=tuple(z["adj_shape"]))
    attr = sp.csr_matrix((z["attr_data"], z["attr_indices"], z["attr_indptr"]), shape=tuple(z["attr_shape"]))
    labels = z["labels"]
    adj = adj.tolil()
    adj[adj.nonzero()] = 1
    adj = adj.tocsr()
    adj = adj + adj.T
    adj[adj != 0] = 1
    adj = adj.tolil()
    adj.setdiag(0)
    adj = adj.tocsr()
    adj.eliminate_zeros()
    _, comp = sp.csgraph.connected_components(adj)
    keep_comp = np.argsort(np.bincount(comp))[::-1][0]
    keep = np.array([i for i, c in enumerate(comp) if c == keep_comp])
    adj = adj[keep][:, keep]
    feats = np.asarray(attr[keep].todense(), dtype=np.float32)
    return adj.tocsr(), feats, labels[keep].astype(np.int64)


def split(labels, seed, per_class_train=20, per_class_val=30):
    rs = np.random.RandomState(seed)
    n, k = len(labels), int(labels.max()) + 1
    by_class = [np.where(labels == c)[0] for c in range(k)]
    train = np.concatenate([rs.choice(by_class[c], per_class_train, replace=False) for c in range(k)])
    forbidden = set(train.tolist())
    val = np.concatenate([rs.choice([i for i in by_class[c] if i not in forbidden], per_class_val, replace=False)
                          for c in range(k)])
    test = np.setdiff1d(np.arange(n), np.concatenate([train, val]))
    return train, val, test


def sage_operator(adj):
    """Mean over N(i) plus i, with the self loop CPF adds before building the graph counted again (DGL gcn rule)."""
    a = adj + sp.eye(adj.shape[0], format="csr")
    deg = np.asarray(a.sum(1)).ravel()
    m = sp.diags(1.0 / (deg + 1.0)) @ (a + sp.eye(adj.shape[0], format="csr"))
    m = m.tocoo()
    idx = torch.tensor(np.vstack([m.row, m.col]), dtype=torch.long)
    return torch.sparse_coo_tensor(idx, torch.tensor(m.data, dtype=torch.float32), m.shape).coalesce()


class MLP(nn.Module):
    def __init__(self, d_in, d_out, dropout):
        super().__init__()
        self.l1, self.l2 = nn.Linear(d_in, HIDDEN), nn.Linear(HIDDEN, d_out)
        self.drop = nn.Dropout(dropout)

    def forward(self, x):
        return self.l2(self.drop(F.relu(self.l1(x))))


class SAGE(nn.Module):
    def __init__(self, d_in, d_out, op, dropout):
        super().__init__()
        self.op = op
        self.l1, self.l2 = nn.Linear(d_in, HIDDEN), nn.Linear(HIDDEN, d_out)
        self.drop = nn.Dropout(dropout)

    def forward(self, x):
        h = self.drop(F.relu(self.l1(torch.sparse.mm(self.op, x))))
        return self.l2(torch.sparse.mm(self.op, h))


def _acc(logits, y):
    return (logits.argmax(1) == y).float().mean().item()


def _fit(model, conf, step, val_score, seed):
    set_seed(seed)
    opt = torch.optim.Adam(model.parameters(), lr=conf["lr"], weight_decay=conf["weight_decay"])
    best, best_state, count = -1.0, None, 0
    for _ in range(MAX_EPOCH):
        model.train()
        step(opt)
        model.eval()
        with torch.no_grad():
            s = val_score()
        if s >= best:
            best, best_state, count = s, copy.deepcopy(model.state_dict()), 0
        else:
            count += 1
        if count == PATIENCE:
            break
    model.load_state_dict(best_state)
    model.eval()
    return model


def _minibatch(model, opt, x, target, loss_fn, weight):
    n = x.shape[0]
    nb = max(1, n // BATCH)
    perm = torch.randperm(n)[: nb * BATCH] if nb > 1 else torch.randperm(n)
    for b in perm.view(nb, -1) if nb > 1 else [perm]:
        loss = loss_fn(model(x[b]).log_softmax(1), target[b]) * weight
        opt.zero_grad()
        loss.backward()
        opt.step()


def train_teacher(feats, labels, op, tr, va, seed):
    set_seed(seed)
    model = SAGE(feats.shape[1], int(labels.max()) + 1, op, SAGE_CONF["dropout"])

    def step(opt):
        loss = F.nll_loss(model(feats).log_softmax(1)[tr], labels[tr])
        opt.zero_grad()
        loss.backward()
        opt.step()

    return _fit(model, SAGE_CONF, step, lambda: _acc(model(feats)[va], labels[va]), seed)


def train_mlp(feats, labels, tr, va, seed):
    set_seed(seed)
    model = MLP(feats.shape[1], int(labels.max()) + 1, MLP_CONF["dropout"])
    step = lambda opt: _minibatch(model, opt, feats[tr], labels[tr], F.nll_loss, 1.0)
    return _fit(model, MLP_CONF, step, lambda: _acc(model(feats[va]), labels[va]), seed)


def train_student(feats, labels, soft_logp, tr, va, kd_idx, seed, lamb=0.0):
    """Upstream order per epoch: a hard-label pass weighted by lamb, then a KL pass over kd_idx weighted 1 - lamb."""
    set_seed(seed)
    model = MLP(feats.shape[1], int(labels.max()) + 1, MLP_CONF["dropout"])
    kl = nn.KLDivLoss(reduction="batchmean", log_target=True)

    def step(opt):
        _minibatch(model, opt, feats[tr], labels[tr], F.nll_loss, lamb)
        _minibatch(model, opt, feats[kd_idx], soft_logp[kd_idx], kl, 1.0 - lamb)

    return _fit(model, MLP_CONF, step, lambda: _acc(model(feats[va]), labels[va]), seed)


def prepare(path, seed):
    adj, feats, labels = load_cora(path)
    tr, va, te = split(labels, seed)
    return adj, torch.from_numpy(feats), torch.from_numpy(labels), [torch.from_numpy(i) for i in (tr, va, te)]
