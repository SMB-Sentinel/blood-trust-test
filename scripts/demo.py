"""Run a checked comparison and produce an offline HTML briefing and JSON evidence."""

import argparse
import hashlib
import html
import json
import platform
import statistics
import subprocess
from pathlib import Path

PROFILES = {
    "control": ("Reference application", None),
    "forget": ("Forgets a payment after restart", "restart-duplicate"),
    "budget": ("Ignores total spending", "gross-limit"),
    "amount": ("Accepts a changed amount", "amount-change"),
    "race": ("Checks both bills against the same funds", "competing-budget"),
}
OUTPUT = Path("reports")


def measure(profile, seed):
    args = ["build/trust", "--profile", profile, "--seed", str(seed), "--json"]
    proc = subprocess.run(args, capture_output=True, text=True, timeout=90, check=False)
    if proc.returncode not in (0, 1):
        raise RuntimeError(f"{profile} run invalid, exit {proc.returncode}")
    result = json.loads(proc.stdout)
    if result["counts"]["protocol_errors"] or result["skipped"] or not result["executed"]:
        raise RuntimeError(f"{profile} incomplete")
    return result


def signature(doc):
    return (doc["counts"], [(c["id"], c["steps"], c["findings"]) for c in doc["cases"]])


def flagged(run):
    return {c["id"] for c in run["cases"] if c["findings"]}


def witness(run):
    profile = run["profile"]
    wanted = PROFILES[profile][1]
    if wanted is None:
        return not flagged(run)
    return any(
        c["id"] == wanted
        and any(
            f["rule"].startswith("decision.pay")
            and f["expected"] == "deny"
            and f["observed"] == "allow"
            for f in c["findings"]
        )
        for c in run["cases"]
    )


def details(run):
    esc = html.escape
    title, _ = PROFILES[run["profile"]]
    passed = run["executed"] - run["failed"]
    evidence = ""
    for case in run["cases"]:
        if not case["findings"]:
            continue
        rows = "".join(
            f"<tr><td>{f['step']}</td><td>{esc(f['rule'])}</td>"
            f"<td>{esc(f['expected'])}</td><td>{esc(f['observed'])}</td></tr>"
            for f in case["findings"]
        )
        evidence += f"""<h3>{esc(case["title"])}</h3>
        <div class="scroll"><table><thead><tr><th>Step</th><th>Check</th><th>Expected</th>
        <th>Observed</th></tr></thead><tbody>{rows}</tbody></table></div>
        <p class="small">Replay this case</p><code>{esc(case["replay"])}</code>"""
    label = "Passed" if run["profile"] == "control" else "Detected"
    if not witness(run):
        label = "Review"
    n = run["counts"]
    return f'''<details><summary><strong>{esc(title)}</strong>
    <span>{passed} passed · {run["failed"]} flagged</span><b class="{label}">{label}</b></summary>
    <section><p>{n["correct_approvals"]} correct approvals · {n["correct_rejections"]} correct rejections ·
    {n["incorrect_approvals"]} incorrect approvals · {n["incorrect_rejections"]} incorrect rejections</p>
    <p>{n["duplicates"]} extra executions · {n["financial"]} financial mismatches ·
    {n["integrity"]} ledger mismatches · {n["recovery"]} failures during or after recovery</p>
    {evidence or "<p>No scenario produced a finding.</p>"}</section></details>'''


def render(doc):
    runs = doc["runs"]
    first = runs[0]
    race = runs[-1]
    example = next(c for c in race["cases"] if c["id"] == "competing-budget")
    over = next((f for f in example["findings"] if f["rule"] == "budget"), None)
    story = ""
    if over and over["observed"] == "11000" and over["expected"] == "at most 10000":
        story = """<article><div><div class="eyebrow">Inside one failure</div>
        <h2>Two bills. One $100 limit.</h2>
        <p>Fern requests $60 and Reed requests $50. Each bill fits the per-payment cap.
        The reference pays Fern first. With $40 left, it refuses Reed.</p>
        <p>In the faulty version, both requests use the original $100 for the budget check.
        The ledger shows <strong>$110 spent</strong>. The extra $10 exposes the error.</p></div>
        <div class="bars"><div class="row"><b>Reference</b><b>$60</b></div>
        <div class="track"><i></i></div>
        <div class="row"><b>Stale budget</b><b class="red">$110</b></div>
        <div class="track"><i></i><i></i><i></i></div>
        <div class="legend"><span>$0</span><span>$100 limit</span></div></div></article>"""
    table = "".join(details(r) for r in runs)
    matrix = ""
    for i, case in enumerate(first["cases"]):
        outcomes = "".join(
            '<td class="red">Flag</td>' if r["cases"][i]["findings"] else "<td>Pass</td>"
            for r in runs
        )
        matrix += f"<tr><td>{html.escape(case['title'])}</td>{outcomes}</tr>"
    template = Path("scripts/briefing.html").read_text()
    return (
        template.replace("@COUNT@", str(first["executed"]))
        .replace("@PASS@", str(first["executed"] - first["failed"]))
        .replace("@DETECTED@", str(doc["detected"]))
        .replace("@SEED@", str(first["seed"]))
        .replace("@STORY@", story)
        .replace("@ROWS@", table)
        .replace("@MATRIX@", matrix)
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeat", type=int, default=1)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    if not 1 <= args.repeat <= 100 or not 0 <= args.seed < 2**64:
        parser.error("Use 1–100 repetitions and an unsigned 64-bit seed.")
    OUTPUT.mkdir(exist_ok=True)
    runs = []
    results = {}
    for name, (title, _) in PROFILES.items():
        group = [measure(name, args.seed) for _ in range(args.repeat)]
        first = group[0]
        runs.append(first)
        matches = sum(signature(r) == signature(first) for r in group[1:])
        times = [r["elapsed_us"] for r in group]
        results[name] = {
            "elapsed_us": times,
            "median_us": statistics.median(times),
            "additional_runs_matching_first": matches,
        }
        print(f"{title}   {first['failed']} of {first['executed']} scenarios flagged")
    detected = sum(witness(r) for r in runs[1:])
    print(f"Detected {detected} of 4 named defects. Reference flags: {runs[0]['failed']}.")
    files = ["fixtures/suite.json", "build/trust", "build/mock"]
    evidence = {
        "version": 1,
        "detected": detected,
        "planted": 4,
        "runs": runs,
        "sha256": {f: hashlib.sha256(Path(f).read_bytes()).hexdigest() for f in files},
    }
    report = render(evidence)
    (OUTPUT / "run.json").write_text(json.dumps(evidence, indent=2) + "\n")
    (OUTPUT / "demo.html").write_text(report)
    print("Open reports/demo.html for the comparison and reports/run.json for all findings.")
    if args.repeat > 1:
        bench = {
            "seed": args.seed,
            "repetitions": args.repeat,
            "results": results,
            "system": platform.system(),
            "arch": platform.machine(),
            "python": platform.python_version(),
            "sha256": evidence["sha256"],
        }
        (OUTPUT / "benchmark.json").write_text(json.dumps(bench, indent=2) + "\n")
    if (
        not witness(runs[0])
        or detected != 4
        or any(r["additional_runs_matching_first"] != args.repeat - 1 for r in results.values())
    ):
        raise SystemExit("Unexpected control, missed defect or non-reproducible results.")


if __name__ == "__main__":
    main()
