"""Development slice baseline: SAGE teacher, MLP, GLNN on Cora, seeds given on the command line."""
import json
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))
import torch  # noqa: E402

import glnn  # noqa: E402
from prt.integrity import append_progress, open_new  # noqa: E402

CORA = os.path.join(PKG, "..", "..", "cache", "datasets", "cpf-npz", "cora.npz")


def run_seed(seed):
    adj, x, y, (tr, va, te) = glnn.prepare(CORA, seed)
    op = glnn.sage_operator(adj)
    teacher = glnn.train_teacher(x, y, op, tr, va, seed)
    with torch.no_grad():
        soft = teacher(x).log_softmax(1)
    mlp = glnn.train_mlp(x, y, tr, va, seed)
    student = glnn.train_student(x, y, soft.detach(), tr, va, torch.arange(len(y)), seed)
    with torch.no_grad():
        return {"seed": seed, "sage": glnn._acc(teacher(x)[te], y[te]),
                "mlp": glnn._acc(mlp(x[te]), y[te]), "glnn": glnn._acc(student(x[te]), y[te])}


if __name__ == "__main__":
    out_dir = os.path.join(PKG, "results", sys.argv[1])
    os.makedirs(out_dir, exist_ok=False)
    rows = []
    for s in [int(a) for a in sys.argv[2:]]:
        t0 = time.time()
        r = run_seed(s)
        r["seconds"] = round(time.time() - t0, 1)
        append_progress(os.path.join(out_dir, "progress.jsonl"), r)
        rows.append(r)
        print(json.dumps(r))
    with open_new(os.path.join(out_dir, "summary.json"), "x") as f:
        json.dump({"rows": rows, "torch": torch.__version__}, f, indent=1)
