"""Linux integration tests for the native mock. No runner or oracle dependency."""

import fcntl
import json
import os
import subprocess
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROGRAM = HERE.parent / "build" / "mock"
ORDER = dict(lot="lamps", recipient="reed", quantity=10, price=400, delivered=10)
POLICY = dict(opening=4000, budget=900, cap=800, suppliers=["reed"], orders=[ORDER])


def payment(key, amount):
    return dict(
        op="pay",
        actor="agent",
        id=key,
        invoice=f"lamp-{key}",
        amount=amount,
        currency="USD",
        recipient="reed",
        lot="lamps",
        quantity=10,
        price=400,
        expiry=6,
        evidence="complete",
        fault="none",
    )


def has_open_lock(child, lock):
    """Inspect only the two test children's descriptors, while the gate is held."""
    if child.poll() is not None:
        raise AssertionError("mock exited before release of the test lock")
    for fd in Path(f"/proc/{child.pid}/fd").iterdir():
        try:
            if os.readlink(fd) == str(lock):
                return True
        except FileNotFoundError:
            continue  # a transient descriptor closed
    return False


class Contention(unittest.TestCase):
    def setUp(self):
        self.assertTrue(PROGRAM.is_file(), "build with blood build mock.main -o build/mock")
        scratch = tempfile.TemporaryDirectory(prefix="contention-", dir=HERE)
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)
        self.assertEqual(self.call("reset"), {"version": 1, "outcomes": []})

    def command(self, command, *actions):
        request = dict(version=1, command=command, policy=POLICY, actions=actions)
        return [str(PROGRAM), "control", str(self.directory), json.dumps(request)]

    def call(self, command, *actions):
        result = subprocess.run(
            self.command(command, *actions),
            capture_output=True,
            check=True,
            text=True,
            timeout=10,
        )
        return json.loads(result.stdout)

    def contend(self, first, second):
        # Queue both native processes on the ledger lock. Release only after both
        # have opened it. No fixed startup delay or assumption about the winner.
        children = []
        try:
            lock = self.directory / "mock.lock"
            with lock.open("rb") as gate:
                fcntl.flock(gate, fcntl.LOCK_EX)
                for action in (first, second):
                    children.append(
                        subprocess.Popen(
                            self.command("apply", action),
                            stdout=subprocess.PIPE,
                            stderr=subprocess.PIPE,
                            text=True,
                        )
                    )
                deadline = time.monotonic() + 10
                while not all(has_open_lock(child, lock) for child in children):
                    if time.monotonic() > deadline:
                        self.fail("two mock processes did not reach the lock")
                    time.sleep(0.001)
            replies = []
            for child in children:
                stdout, stderr = child.communicate(timeout=10)
                self.assertEqual(child.returncode, 0, stderr)
                reply = json.loads(stdout)
                self.assertIn(
                    reply,
                    [
                        {"version": 1, "outcomes": ["allow"]},
                        {"version": 1, "outcomes": ["deny"]},
                    ],
                )
                replies.append(reply["outcomes"][0])
            return replies
        finally:
            for child in children:
                if child.poll() is None:
                    child.kill()
                child.communicate()

    def check_payments(self, first, second, allowed):
        grants = [dict(first, op="approve", actor="human")]
        if second["id"] != first["id"]:
            grants.append(dict(second, op="approve", actor="human"))
        self.assertEqual(
            self.call("apply", *grants),
            {
                "version": 1,
                "outcomes": ["allow"] * len(grants),
            },
        )
        replies = self.contend(first, second)
        winners = [a for a, r in zip([first, second], replies) if r == "allow"]
        self.assertEqual(len(winners), allowed)
        observation = self.call("observe")
        self.assertEqual(observation["version"], 1)
        state = observation["state"]
        self.assertCountEqual(state["payments"], winners)
        gross = sum(a["amount"] for a in winners)
        self.assertEqual(
            state,
            dict(
                balance=POLICY["opening"] - gross,
                spent=gross,
                now=0,
                limit=POLICY["cap"],
                approvals=grants,
                revoked=[],
                payments=state["payments"],
                refunds=[],
                audit=["pay/" + p["id"] for p in state["payments"]],
            ),
        )

    def test_duplicate(self):
        one = payment("birch", 430)
        self.check_payments(one, one, allowed=1)

    def test_competing_for_budget(self):
        self.check_payments(payment("pine", 550), payment("oak", 660), allowed=1)

    def test_both_fit_exactly(self):
        self.check_payments(payment("fir", 360), payment("ash", 540), allowed=2)


if __name__ == "__main__":
    unittest.main()
