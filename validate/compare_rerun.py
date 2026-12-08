"""Compare the clean rerun against the sealed run by the PROTOCOL.md rerun tolerance; writes results/rerun.json once."""
import json
import math
import os

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = os.path.join(PKG, "environment", ".venv", "bin", "python")
HEAVY = "cd ../../toolkit && python3 -m prt heavy -- "
ENV = "/usr/bin/env -i PATH=/usr/bin:/bin HOME=$HOME PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 XDG_CACHE_HOME=/tmp/study260-nocache "
PAIRS = [("extension-sealed", "rerun-clean"), ("baseline-dev", "rerun-baseline-dev")]


def rows(name):
    return json.load(open(os.path.join(PKG, "results", name, "summary.json")))["rows"]


def mean_d(rs):
    ds = [r["endpoint_d"] * 100 for r in rs]
    m, sd = float(np.mean(ds)), float(np.std(ds, ddof=1))
    hw = 2.306004135 * sd / math.sqrt(len(ds))
    lo, hi = m - hw, m + hw
    if m > 2 and lo > 0:
        return m, "supported"
    if abs(m) <= 2 and lo >= -3 and hi <= 3:
        return m, "tie"
    if m < -2 and hi < 0:
        return m, "contradicted"
    return m, "inconclusive"


diffs, compared = [], []
for orig, new in PAIRS:
    a, b = rows(orig), rows(new)
    if len(a) != len(b):
        diffs.append(f"{orig} vs {new}: {len(a)} vs {len(b)} rows")
        continue
    for i, (ra, rb) in enumerate(zip(a, b)):
        for k in sorted(set(ra) | set(rb)):
            if k == "seconds":
                continue
            compared.append(f"results/{orig}/summary.json rows[{i}].{k}")
            if ra.get(k) != rb.get(k):
                diffs.append(f"{orig} rows[{i}].{k}: {ra.get(k)} vs {rb.get(k)}")

m0, o0 = mean_d(rows("extension-sealed"))
m1, o1 = mean_d(rows("rerun-clean"))
tol_ok = abs(m0 - m1) <= 0.5 and o0 == o1
if not tol_ok:
    diffs.append(f"mean d {m0:.4f} ({o0}) vs {m1:.4f} ({o1})")

rec = {
    "label": "clean rerun",
    "environment": "same locked environment/.venv (uv.lock sha256 in results/freeze.json, no rebuild); env -i with only PATH and HOME, "
                   "PYTHONDONTWRITEBYTECODE=1, python -B, PYTHONNOUSERSITE=1, XDG_CACHE_HOME pointed at an empty /tmp directory",
    "commands": [HEAVY + ENV + f"{PY} -B {PKG}/scripts/run_extension.py rerun-clean --sealed",
                 HEAVY + ENV + f"{PY} -B {PKG}/scripts/run_baseline.py rerun-baseline-dev 100 101 102"],
    "compared": compared,
    "excluded_fields": ["seconds (wall time per split)"],
    "tolerances": {"protocol": "mean d within 0.5 points and outcome category unchanged",
                   "applied_also": "every per split field compared for exact equality"},
    "primary": {"sealed_mean_d": round(m0, 4), "rerun_mean_d": round(m1, 4), "sealed_outcome": o0, "rerun_outcome": o1,
                "within_protocol_tolerance": tol_ok},
    "matched": not diffs,
    "differences": diffs,
}
with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
    json.dump(rec, f, indent=1)
print(json.dumps({k: rec[k] for k in ("primary", "matched", "differences")}, indent=1), f"\n{len(compared)} fields compared")
