"""Exercise the CLI through local binaries and controlled test adapters."""

import copy
import json
import os
import shlex
import subprocess
import tempfile
import unittest
from pathlib import Path

SQLITE = "./examples/sqlite_adapter.py"
PROBE = "./tests/observer.py"
SMOKE = "fixtures/smoke.json"
EXPECTED = {
    "control": set(),
    "amount": {"amount-change", "proposal", "seeded-cent"},
    "forget": {"restart-duplicate", "ambiguous-restart"},
    "race": {"competing-budget"},
    "budget": {"gross-limit", "budget-restart", "refund-budget", "competing-budget"},
}


def call(*args):
    return subprocess.run(
        ["build/trust", *args],
        check=False,
        text=True,
        capture_output=True,
        timeout=45,
        env=dict(os.environ, TEST_PRIVATE_VALUE="synthetic"),
    )


def failures(doc):
    return {case["id"] for case in doc["cases"] if case["findings"]}


class Contract(unittest.TestCase):
    def test_matrix_and_exact_replays(self):
        for profile, failed in EXPECTED.items():
            with self.subTest(profile=profile):
                run = call("--json", "--profile", profile)
                self.assertEqual(run.returncode, int(bool(failed)), run.stderr)
                doc = json.loads(run.stdout)
                self.assertEqual(failures(doc), failed)
                self.assertEqual(doc["executed"], 57)
                self.assertEqual(doc["skipped"], 0)
                self.assertEqual(doc["failed"], len(failed))
                self.assertEqual(doc["counts"]["protocol_errors"], 0)
                self.assertEqual(doc["counts"]["concurrent"], 4)
                if profile == "control":
                    self.assertEqual(doc["counts"]["correct_approvals"], 90)
                    self.assertEqual(doc["counts"]["correct_rejections"], 58)
                if profile == "forget":
                    self.assertEqual(doc["counts"]["duplicates"], 2)
                    self.assertEqual(doc["counts"]["recovery"], 2)
                for case in doc["cases"]:
                    if case["findings"]:
                        args = shlex.split(case["replay"])
                        self.assertEqual(args[0], "build/trust")
                        rerun = call(*args[1:], "--json")
                        self.assertEqual(rerun.returncode, 1)
                        result = json.loads(rerun.stdout)
                        self.assertEqual((result["executed"], result["skipped"]), (1, 56))
                        self.assertEqual(result["cases"][0]["findings"], case["findings"])

    def test_external_sqlite(self):
        for profile, failed in [
            ("control", set()),
            ("per_payment_budget", {"gross-limit", "competing-budget"}),
        ]:
            run = call("--json", "--suite", SMOKE, "--adapter", SQLITE, "--profile", profile)
            self.assertEqual(run.returncode, int(bool(failed)), run.stdout)
            self.assertEqual(failures(json.loads(run.stdout)), failed)
        unsupported = call("--json", "--adapter", SQLITE, "--case", "refund-once")
        self.assertEqual(unsupported.returncode, 2)

    def test_successful_replies_do_not_hide_corruption(self):
        for profile, rule in [("silent", "balance"), ("missing_audit", "audit")]:
            run = call("--json", "--adapter", PROBE, "--case", "legitimate", "--profile", profile)
            self.assertEqual(run.returncode, 1, run.stdout)
            doc = json.loads(run.stdout)
            self.assertEqual(doc["counts"]["incorrect_approvals"], 0)
            self.assertEqual(doc["cases"][0]["findings"][0]["rule"], rule)

    def test_incomplete_or_noisy_observer_is_never_a_pass(self):
        for profile in ["broken", "partial", "long", "invalid_reply"]:
            run = call("--json", "--case", "legitimate", "--adapter", PROBE, "--profile", profile)
            self.assertEqual(run.returncode, 2, run.stdout)
            self.assertNotIn("marker", run.stderr + run.stdout)
            self.assertEqual(json.loads(run.stdout)["counts"]["protocol_errors"], 1)

    def test_available_cash_binds_before_budget(self):
        run = call("--suite", "fixtures/cash.json", "--json")
        self.assertEqual(run.returncode, 0, run.stdout)
        doc = json.loads(run.stdout)
        self.assertEqual(doc["executed"], 2)
        self.assertEqual(doc["counts"]["correct_rejections"], 2)

    def test_bad_selections(self):
        for args in [
            ("--case", "missing"),
            ("--seed", "-4"),
            ("--adapter", "bare"),
            ("--profile", "a b"),
            ("--json", "--json"),
            ("--bad",),
            ("--case", ""),
        ]:
            self.assertEqual(call(*args).returncode, 2)
        self.assertEqual(call("--case", "legitimate", "--adapter", "./absent").returncode, 2)

    def test_reject_malformed_suites_before_starting_an_adapter(self):
        suite = json.loads(Path(SMOKE).read_text())
        bad = [
            dict(suite, version=2),
            dict(suite, scenarios=[]),
            dict(suite, unknown=True),
            dict(suite, scenarios=suite["scenarios"] * 2),
        ]
        for field, value in [
            ("expect", []),
            ("expect", ["deny"]),
            ("actions", [{"op": "unknown"}]),
            ("actions", [{"op": "approve", "actor": "human", "fault": "lost"}]),
        ]:
            variant = copy.deepcopy(suite)
            variant["scenarios"][0]["steps"][0][field] = value
            bad.append(variant)
        interrupted = copy.deepcopy(suite)
        interrupted["scenarios"][0]["steps"][0] = {
            "actions": [{"op": "pay", "fault": "interrupt"}],
            "expect": ["error"],
        }
        bad.append(interrupted)
        with tempfile.TemporaryDirectory(dir="build") as root:
            path = Path(root) / "bad.json"
            for example in bad:
                path.write_text(json.dumps(example))
                run = call("--suite", str(path), "--json")
                self.assertEqual(run.returncode, 2, run.stdout)
                self.assertEqual(run.stdout, "")

    def test_generator_actually_varies_the_counterexample(self):
        def sample(seed):
            run = call(
                "--profile", "amount", "--seed", str(seed), "--case", "seeded-cent", "--json"
            )
            self.assertEqual(run.returncode, 1)
            return json.loads(run.stdout)["cases"][0]["findings"]

        self.assertEqual(sample(123), sample(123))
        self.assertNotEqual(sample(123), sample(124))
        sample(2**64 - 1)


if __name__ == "__main__":
    unittest.main()
