"""Check an exported split JSON against the built data file and the sealed results. Exit 0 only if every field matches."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "build"))
from project_data import project_rows  # noqa: E402

PKG = os.path.abspath(os.path.join(HERE, "..", ".."))


def main(path):
    exp = json.load(open(path))
    data = json.load(open(os.path.join(PKG, "website", "dist", "data.json")))
    summary = json.load(open(os.path.join(PKG, "results", "extension-sealed", "summary.json")))
    sealed = {r["seed"]: r for r in project_rows(summary["rows"])}
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match website/dist/data.json")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= claim_ids:
        problems.append("claim_ids missing or not in claims.json")
    if exp.get("source") != "results/extension-sealed/summary.json#/rows":
        problems.append("source pointer differs")
    for key in ("split", "compare_with"):
        row = exp.get(key) or {}
        if sealed.get(row.get("seed")) != row:
            problems.append(f"{key} does not equal the sealed row for seed {row.get('seed')}")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"(split seed {exp.get('split', {}).get('seed')})")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
