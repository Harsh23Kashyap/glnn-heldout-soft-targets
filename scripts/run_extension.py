"""Held-out soft target test: per split, half of the test nodes get no teacher soft target.

Usage: run_extension.py <out_name> --dev <seeds...>   (development slice, before the seal)
       run_extension.py <out_name> --sealed           (seeds 0 to 8, refuses to start unless the seal holds)
"""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import torch  # noqa: E402

import glnn  # noqa: E402
from prt.integrity import append_progress, check_seal, open_new  # noqa: E402

CORA = os.path.join(PKG, "..", "..", "cache", "datasets", "cpf-npz", "cora.npz")
SEALED_SEEDS = list(range(9))
DEV_SEEDS = {100, 101, 102}


def halves(test_idx, seed):
    rs = np.random.RandomState(10_000 + seed)
    perm = rs.permutation(np.asarray(test_idx))
    k = len(perm) // 2
    return torch.from_numpy(np.sort(perm[:k])), torch.from_numpy(np.sort(perm[k:]))


def run_seed(seed):
    adj, x, y, (tr, va, te) = glnn.prepare(CORA, seed)
    targeted, held = halves(te, seed)
    teacher = glnn.train_teacher(x, y, glnn.sage_operator(adj), tr, va, seed)
    with torch.no_grad():
        soft = teacher(x).log_softmax(1)
    kd_full = torch.arange(len(y))
    kd_part = torch.from_numpy(np.setdiff1d(kd_full.numpy(), held.numpy()))
    s_full = glnn.train_student(x, y, soft, tr, va, kd_full, seed)
    s_part = glnn.train_student(x, y, soft, tr, va, kd_part, seed)
    mlp = glnn.train_mlp(x, y, tr, va, seed)
    with torch.no_grad():
        t_pred, p_pred, f_pred, m_pred = (teacher(x).argmax(1), s_part(x).argmax(1),
                                          s_full(x).argmax(1), mlp(x).argmax(1))

    def acc(pred, idx):
        return (pred[idx] == y[idx]).float().mean().item()

    def agree(pred, idx):
        return (pred[idx] == t_pred[idx]).float().mean().item()

    wrong_t = held[t_pred[held] != y[held]]
    wrong_tt = targeted[t_pred[targeted] != y[targeted]]
    return {
        "seed": seed, "n_targeted": len(targeted), "n_held": len(held),
        "teacher_targeted": acc(t_pred, targeted), "teacher_held": acc(t_pred, held),
        "student_targeted": acc(p_pred, targeted), "student_held": acc(p_pred, held),
        "full_glnn_test": acc(f_pred, te), "mlp_test": acc(m_pred, te), "teacher_test": acc(t_pred, te),
        "agree_targeted": agree(p_pred, targeted), "agree_held": agree(p_pred, held),
        "copy_teacher_error_targeted": agree(p_pred, wrong_tt) if len(wrong_tt) else None,
        "copy_teacher_error_held": agree(p_pred, wrong_t) if len(wrong_t) else None,
        "endpoint_d": (acc(p_pred, targeted) - acc(t_pred, targeted)) - (acc(p_pred, held) - acc(t_pred, held)),
    }


def main(argv):
    name, mode = argv[0], argv[1]
    if mode == "--sealed":
        problems = check_seal(PKG)
        if problems:
            sys.exit(f"seal check failed: {problems}")
        seeds = SEALED_SEEDS
    elif mode == "--dev":
        seeds = [int(a) for a in argv[2:]]
        if not seeds or set(seeds) - DEV_SEEDS:
            sys.exit("development runs use seeds 100, 101, 102 only")
    else:
        sys.exit(__doc__)
    out_dir = os.path.join(PKG, "results", name)
    os.makedirs(out_dir, exist_ok=False)
    rows = []
    for s in seeds:
        t0 = time.time()
        r = run_seed(s)
        r["seconds"] = round(time.time() - t0, 1)
        append_progress(os.path.join(out_dir, "progress.jsonl"), r)
        rows.append(r)
        print(json.dumps(r), flush=True)
    with open_new(os.path.join(out_dir, "summary.json"), "x") as f:
        json.dump({"mode": mode, "rows": rows, "torch": torch.__version__}, f, indent=1)


if __name__ == "__main__":
    main(sys.argv[1:])
