"""Repeat the held-back experiments against the original and enlarged suites."""

import json
import subprocess
from pathlib import Path

ROOT = Path("tests/independent")
BUILD = Path("build")
BASE = BUILD / "original.json"
SUITE = Path("fixtures/suite.json")


def run(name, profile, suite, expected):
    adapter = f"./{ROOT}/{name}.py"
    cmd = [
        "build/trust",
        "--adapter",
        adapter,
        "--profile",
        profile,
        "--suite",
        str(suite),
        "--json",
    ]
    result = subprocess.run(cmd, capture_output=True, check=False, text=True, timeout=90)
    if result.returncode not in (0, 1):
        raise RuntimeError(f"Invalid run {name}/{profile}: {result.stderr}")
    doc = json.loads(result.stdout)
    flagged = [case["id"] for case in doc["cases"] if case["findings"]]
    print(name, profile, suite, doc["executed"], "executed,", len(flagged), "flagged", flush=True)
    if len(flagged) != expected or result.returncode != int(bool(expected)):
        raise RuntimeError(f"Unexpected result for {name}/{profile}: {flagged}")
    return {
        "adapter": name,
        "profile": profile,
        "suite": str(suite),
        "flagged": flagged,
        "executed": doc["executed"],
        "counts": doc["counts"],
    }


def main():
    baseline = json.loads(SUITE.read_text())
    baseline["scenarios"] = baseline["scenarios"][:48]
    baseline["policy"]["orders"] = baseline["policy"]["orders"][:5]
    BASE.write_text(json.dumps(baseline))
    results = []
    for profile, n in (("control", 0), ("roles", 5), ("refund", 1), ("grant", 2)):
        results.append(run("policy", profile, BASE, 0))
        results.append(run("policy", profile, SUITE, n))
    for profile, n in (("cedar", 0), ("ash", 5), ("birch", 2), ("elm", 36)):
        results.append(run("projection", profile, BASE, n))
    Path("reports").mkdir(exist_ok=True)
    Path("reports/independent.json").write_text(json.dumps(results, indent=2) + "\n")


if __name__ == "__main__":
    main()
