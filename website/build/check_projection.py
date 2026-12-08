"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import project_rows  # noqa: E402

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    if len(data["claims"]) != len(claims):
        problems.append("claim count differs")
    summary = json.load(open(os.path.join(PKG, "results", "extension-sealed", "summary.json")))
    if data["rows"] != project_rows(summary["rows"]):
        problems.append("rows differ from results/extension-sealed/summary.json")
    run = json.load(open(os.path.join(PKG, "results", "extension-run.json")))["primary"]
    for k, v in data["primary"].items():
        if run[k] != v:
            problems.append(f"primary.{k} differs from results/extension-run.json")
    mean_d = round(sum(r["d"] for r in data["rows"]) / len(data["rows"]), 2)
    if abs(mean_d - run["mean_d"]) > 0.01:
        problems.append(f"row mean d {mean_d} does not match {run['mean_d']}")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
