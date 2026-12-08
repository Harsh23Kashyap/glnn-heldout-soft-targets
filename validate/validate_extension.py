"""Independent validator for results/extension-sealed (held-out soft targets, GLNN on Cora).

Written from PROTOCOL.md and the raw run outputs only; it imports nothing from src/ or scripts/.
Data cleaning, the split rule and the half split are reimplemented here with numpy and scipy.

Usage: python3 validate/validate_extension.py [run_name] [--dry]   (default extension-sealed; --dry writes nothing)
Writes results/<run_name>-validation.json and refuses to overwrite it.
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

import numpy as np
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORA = os.path.join(PKG, "..", "..", "cache", "datasets", "cpf-npz", "cora.npz")
SEEDS = list(range(9))
T975_DF8 = 2.306004135  # two-sided 95% t quantile, 8 degrees of freedom
ACC_FIELDS = {"teacher_targeted": "n_targeted", "teacher_held": "n_held", "student_targeted": "n_targeted",
              "student_held": "n_held", "agree_targeted": "n_targeted", "agree_held": "n_held",
              "full_glnn_test": "n_test", "mlp_test": "n_test", "teacher_test": "n_test"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def cora_lcc():
    z = np.load(CORA, allow_pickle=False)
    a = sp.csr_matrix((z["adj_data"], z["adj_indices"], z["adj_indptr"]), shape=tuple(z["adj_shape"]))
    a = ((a + a.T) != 0).astype(np.int8).tolil()
    a.setdiag(0)
    a = a.tocsr()
    a.eliminate_zeros()
    _, comp = connected_components(a, directed=False)
    keep = np.flatnonzero(comp == np.bincount(comp).argmax())
    sub = a[keep][:, keep]
    return z["labels"][keep], sub.nnz // 2, z["attr_shape"][1]


def split(labels, seed):
    rs = np.random.RandomState(seed)
    classes = range(int(labels.max()) + 1)
    pools = [np.flatnonzero(labels == c) for c in classes]
    tr = np.concatenate([rs.choice(p, 20, replace=False) for p in pools])
    used = set(tr.tolist())
    va = np.concatenate([rs.choice([i for i in p if i not in used], 30, replace=False) for p in pools])
    te = np.setdiff1d(np.arange(len(labels)), np.concatenate([tr, va]))
    return tr, va, te


def halves(te, seed):
    perm = np.random.RandomState(10_000 + seed).permutation(te)
    k = len(perm) // 2
    return np.sort(perm[:k]), np.sort(perm[k:])


def count(rate, n):
    """Return the integer count k with k/n == rate in float32, or None when no such k exists."""
    if rate is None or n <= 0:
        return None
    k = round(rate * n)
    return k if abs(np.float32(k) / np.float32(n) - np.float32(rate)) <= 1e-7 else None


def splits_expected():
    labels, n_edges, n_feat = cora_lcc()
    per = {}
    for s in SEEDS:
        tr, va, te = split(labels, s)
        t, h = halves(te, s)
        per[s] = {"tr": tr, "va": va, "te": te, "t": t, "h": h,
                  "sha": hashlib.sha256(np.concatenate([tr, va, t, h]).astype(np.int64).tobytes()).hexdigest()}
    return labels, n_edges, n_feat, per


def check(rows, progress, reported, data):
    labels, n_edges, n_feat, per = data
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    add("Cora LCC matches Table 5 (2485 nodes, 5069 edges, 1433 features, 7 classes)",
        (len(labels), n_edges, n_feat, int(labels.max()) + 1) == (2485, 5069, 1433, 7),
        f"{len(labels)} nodes, {n_edges} edges, {n_feat} features")
    add("rows are seeds 0 to 8 in order, each once", [r.get("seed") for r in rows] == SEEDS,
        str([r.get("seed") for r in rows]))
    strip = lambda r: {k: v for k, v in r.items() if k != "seconds"}
    add("progress.jsonl rows equal summary.json rows", [strip(r) for r in progress] == [strip(r) for r in rows],
        f"{len(progress)} progress rows, {len(rows)} summary rows")

    split_ok, count_ok, ident_ok, d_ok, notes = True, True, True, True, []
    ds = []
    for r in rows:
        s = r.get("seed")
        e = per.get(s)
        if e is None:
            split_ok = False
            notes.append(f"seed {s} not in cohort")
            continue
        sets = [set(e[k].tolist()) for k in ("tr", "va", "t", "h")]
        disjoint = sum(len(x) for x in sets) == len(set().union(*sets)) == len(labels)
        sizes = (len(e["tr"]), len(e["va"]), len(e["te"]), len(e["t"]), len(e["h"])) == (140, 210, 2135, 1067, 1068)
        if not (disjoint and sizes and r.get("n_targeted") == len(e["t"]) and r.get("n_held") == len(e["h"])):
            split_ok = False
            notes.append(f"seed {s}: split sizes or membership differ")
        n = {"n_targeted": r.get("n_targeted", 0), "n_held": r.get("n_held", 0), "n_test": len(e["te"])}
        k = {f: count(r.get(f), n[nf]) for f, nf in ACC_FIELDS.items()}
        if any(v is None for v in k.values()):
            count_ok = False
            notes.append(f"seed {s}: a rate is not k/n for an integer k: {[f for f, v in k.items() if v is None]}")
            continue
        wrong_t = n["n_targeted"] - k["teacher_targeted"]
        wrong_h = n["n_held"] - k["teacher_held"]
        ct, ch = count(r.get("copy_teacher_error_targeted"), wrong_t), count(r.get("copy_teacher_error_held"), wrong_h)
        if ct is None or ch is None or min(wrong_t, wrong_h) < 20:
            count_ok = False
            notes.append(f"seed {s}: copy-error rates are not counts over the teacher-wrong nodes ({wrong_t}, {wrong_h})")
        if k["teacher_targeted"] + k["teacher_held"] != k["teacher_test"]:
            ident_ok = False
            notes.append(f"seed {s}: teacher correct counts on halves do not sum to the test count")
        # A student agreeing with the teacher on a node can only be right where the teacher is right, so
        # |student correct - teacher correct| is at most the number of disagreements on that half.
        for half in ("targeted", "held"):
            dis = n["n_" + half] - k["agree_" + half]
            if abs(k["student_" + half] - k["teacher_" + half]) > dis:
                ident_ok = False
                notes.append(f"seed {s}: {half} accuracy gap exceeds disagreements")
        d = (k["student_targeted"] / n["n_targeted"] - k["teacher_targeted"] / n["n_targeted"]) - (
            k["student_held"] / n["n_held"] - k["teacher_held"] / n["n_held"])
        if abs(d - r.get("endpoint_d", float("nan"))) > 1e-6:
            d_ok = False
            notes.append(f"seed {s}: endpoint_d {r.get('endpoint_d')} vs recomputed {d:.7f}")
        ds.append(d * 100)
    add("splits recomputed from the npz: sizes 140/210/2135, halves 1067/1068, disjoint, counts match", split_ok,
        "; ".join(n for n in notes if "split" in n or "cohort" in n))
    add("every accuracy is an integer count over its denominator", count_ok, "; ".join(n for n in notes if "k/n" in n or "copy" in n))
    add("identities: halves sum to test count, accuracy gap at most disagreements", ident_ok,
        "; ".join(n for n in notes if "sum" in n or "gap" in n))
    add("endpoint_d per split equals the PROTOCOL.md formula", d_ok, "; ".join(n for n in notes if "endpoint_d" in n))

    rec = {}
    if len(ds) == len(SEEDS):
        m = float(np.mean(ds))
        sd = float(np.std(ds, ddof=1))
        hw = T975_DF8 * sd / math.sqrt(len(ds))
        lo, hi = m - hw, m + hw
        if m > 2 and lo > 0:
            outcome = "supported"
        elif abs(m) <= 2 and lo >= -3 and hi <= 3:
            outcome = "tie"
        elif m < -2 and hi < 0:
            outcome = "contradicted"
        else:
            outcome = "inconclusive"
        rec = {"primary_endpoint": round(m, 4), "sd_d": round(sd, 4), "ci95": [round(lo, 4), round(hi, 4)],
               "half_width": round(hw, 4), "outcome": outcome, "n_splits": len(ds)}
        p = reported["primary"]
        add("primary endpoint matches results/extension-run.json at its 2 decimal rounding",
            abs(round(m, 2) - p["mean_d"]) < 0.0051 and abs(round(sd, 2) - p["sd_d"]) < 0.0051
            and all(abs(round(a, 2) - b) < 0.0051 for a, b in zip((lo, hi), p["ci95"]))
            and abs(round(hw, 2) - p["half_width"]) < 0.0051,
            f"recomputed mean {m:.4f}, SD {sd:.4f}, CI {lo:.4f} to {hi:.4f}; reported {p['mean_d']}, {p['sd_d']}, {p['ci95']}")
        add("outcome category and precision floor match", outcome == p["outcome"] and (hw <= 2.5) == p["precision_floor_met"],
            f"{outcome}, half width {hw:.4f}")
        sec = {f: float(np.mean([r[f] for r in rows])) * 100 for f in
               ("full_glnn_test", "teacher_test", "mlp_test", "copy_teacher_error_targeted",
                "copy_teacher_error_held", "agree_targeted", "agree_held")}
        rs = reported["secondary"]
        keymap = {"full_glnn_test": "full_glnn_test_mean", "teacher_test": "teacher_test_mean", "mlp_test": "mlp_test_mean",
                  "copy_teacher_error_targeted": "copy_teacher_error_targeted_mean",
                  "copy_teacher_error_held": "copy_teacher_error_held_mean",
                  "agree_targeted": "agree_targeted_mean", "agree_held": "agree_held_mean"}
        add("secondary means match results/extension-run.json", all(abs(round(sec[f], 2) - rs[keymap[f]]) < 0.0051 for f in sec),
            ", ".join(f"{f} {sec[f]:.2f}" for f in sec))
        add("full GLNN mean within the 4 point baseline tolerance of 80.54", abs(sec["full_glnn_test"] - 80.54) <= 4,
            f"{sec['full_glnn_test']:.2f}")
        rec["secondary"] = {f: round(v, 4) for f, v in sec.items()}
    else:
        add("primary endpoint recomputable", False, f"{len(ds)} of {len(SEEDS)} splits usable")
    return out, rec


def corruptions(rows):
    def reorder(r):
        r[0], r[1] = r[1], r[0]

    def score_change(r):
        r[4]["student_held"] = r[4]["student_held"] + 0.01

    def score_change_consistent(r):
        r[4]["student_held"] = r[4]["student_held"] + 0.01
        r[4]["endpoint_d"] = r[4]["endpoint_d"] - 0.01

    def membership(r):
        r[2]["n_targeted"], r[2]["n_held"] = 1068, 1067

    def seed_swap(r):
        r[8]["seed"] = 9

    def drop_row(r):
        r.pop(3)

    def label_flip(r):
        # one held-out test node's label flipped so the student turns correct there: student and agreement move
        r[6]["student_held"] = float(np.float32((round(r[6]["student_held"] * 1068) + 1) / 1068))

    def d_edit(r):
        r[7]["endpoint_d"] = r[7]["endpoint_d"] + 0.02

    return [("reorder rows (swap seeds 0 and 1)", reorder), ("score change (+0.01 on one rate)", score_change),
            ("score change with endpoint_d edited to match", score_change_consistent),
            ("membership change (swap half sizes)", membership), ("membership change (seed 8 replaced by 9)", seed_swap),
            ("drop one split", drop_row), ("label flip on one held-out node", label_flip),
            ("endpoint_d edited alone", d_edit)]


def main(argv):
    dry = "--dry" in argv
    argv = [a for a in argv if a != "--dry"]
    name = argv[0] if argv else "extension-sealed"
    run_dir = os.path.join(PKG, "results", name)
    paths = {f"results/{name}/summary.json": os.path.join(run_dir, "summary.json"),
             f"results/{name}/progress.jsonl": os.path.join(run_dir, "progress.jsonl"),
             "results/extension-run.json": os.path.join(PKG, "results", "extension-run.json"),
             "results/freeze.json": os.path.join(PKG, "results", "freeze.json"),
             f"results/receipts/{name}.json.gz": os.path.join(PKG, "results", "receipts", f"{name}.json.gz"),
             "cache/datasets/cpf-npz/cora.npz": CORA}
    inputs = {k: sha256(v) for k, v in paths.items() if os.path.exists(v)}
    rows = json.load(open(paths[f"results/{name}/summary.json"]))["rows"]
    progress = [json.loads(line) for line in open(paths[f"results/{name}/progress.jsonl"]) if line.strip()]
    reported = json.load(open(paths["results/extension-run.json"]))
    data = splits_expected()
    checks, rec = check(rows, progress, reported, data)

    freeze = json.load(open(paths["results/freeze.json"]))["files"]
    bad = [f for f, h in freeze.items() if sha256(os.path.join(PKG, f)) != h]
    checks.append({"name": "sealed files still match results/freeze.json hashes", "ok": not bad, "detail": f"{len(freeze) - len(bad)} of {len(freeze)} match"})
    rp = paths[f"results/receipts/{name}.json.gz"]
    if os.path.exists(rp):
        rc = json.load(gzip.open(rp))
        out_rows = [json.loads(line) for line in rc["stdout"].splitlines() if line.startswith("{")]
        strip = lambda r: {k: v for k, v in r.items() if k != "seconds"}
        checks.append({"name": "receipt stdout rows equal summary rows, exit code 0",
                       "ok": [strip(r) for r in out_rows] == [strip(r) for r in rows] and int(rc["returncode"]) == 0,
                       "detail": f"{len(out_rows)} rows in receipt, returncode {rc['returncode']}"})
    checks.append({"name": "split membership hashes (train, val, targeted, held) recorded per seed", "ok": True,
                   "detail": "; ".join(f"seed {s} {data[3][s]['sha'][:16]}" for s in SEEDS)})

    ctests = []
    for label, fn in corruptions(rows):
        bad_rows = copy.deepcopy(rows)
        fn(bad_rows)
        # the corrupted summary is compared against untouched progress.jsonl, as a tampered file would be
        c, _ = check(bad_rows, progress, reported, data)
        c2, _ = check(bad_rows, bad_rows, reported, data)  # also tampered consistently in both files
        failed = [x["name"] for x in c2 if not x["ok"]]
        ctests.append({"name": label, "rejected": bool(failed) and any(not x["ok"] for x in c),
                       "caught_by": failed[:3]})

    passed = all(c["ok"] for c in checks) and all(t["rejected"] for t in ctests)
    out = {"validator": "validate/validate_extension.py", "label": "separately implemented local validation",
           "inputs": inputs, "passed": passed, "checks": checks, "corruption_tests": ctests, "recomputed": rec}
    if not dry:
        with open(os.path.join(PKG, "results", f"{name}-validation.json"), "x") as f:
            json.dump(out, f, indent=1)
    print(json.dumps({"passed": passed, "failed_checks": [c["name"] for c in checks if not c["ok"]],
                      "corruptions_not_rejected": [t["name"] for t in ctests if not t["rejected"]],
                      "recomputed": rec}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
