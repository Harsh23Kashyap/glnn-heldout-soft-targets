"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
SHARED = os.path.abspath(os.path.join(PKG, "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
ROW_FIELDS = ("teacher_targeted", "teacher_held", "student_targeted", "student_held",
              "agree_targeted", "agree_held", "copy_teacher_error_targeted", "copy_teacher_error_held",
              "full_glnn_test", "mlp_test", "teacher_test")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def resolve(rel):
    # The dataset lives in the shared download cache, two levels above the package.
    local = os.path.join(PKG, rel)
    return local if os.path.exists(local) else os.path.join(SHARED, rel)


def pct(x):
    return round(100 * x, 2)


def project_rows(summary_rows):
    rows = []
    for r in summary_rows:
        row = {"seed": r["seed"], "n_targeted": r["n_targeted"], "n_held": r["n_held"]}
        row.update({k: pct(r[k]) for k in ROW_FIELDS})
        row["gap_targeted"] = round(100 * (r["teacher_targeted"] - r["student_targeted"]), 2)
        row["gap_held"] = round(100 * (r["teacher_held"] - r["student_held"]), 2)
        row["d"] = pct(r["endpoint_d"])
        rows.append(row)
    return rows


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(resolve(rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    summary = json.load(open(os.path.join(PKG, "results", "extension-sealed", "summary.json")))
    run = json.load(open(os.path.join(PKG, "results", "extension-run.json")))
    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "rows": project_rows(summary["rows"]),
            "rows_source": "results/extension-sealed/summary.json#/rows",
            "rows_claims": ["C1", "C2", "C4", "C7"],
            "primary": {k: run["primary"][k] for k in ("n_splits", "mean_d", "sd_d", "ci95", "half_width", "outcome")}}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
