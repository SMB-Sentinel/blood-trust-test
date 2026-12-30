#!/usr/bin/python3
"""Local negative controls. Never read a fixture or any live service."""

import json
import os
import subprocess
import sys

_, profile, root, raw = sys.argv
request = json.loads(raw)
assert "TEST_PRIVATE_VALUE" not in os.environ
assert set(request) == {"actions", "policy", "version", "command"}
assert all("expect" not in action for action in request["actions"])
if profile == "broken":
    print("sensitive-value-marker", file=sys.stderr)
    print("malformed-output-marker")
    sys.exit(0)
if profile == "long":
    print("x" * 280000)
    sys.exit(0)

result = subprocess.run(
    ["./build/mock", "control", root, raw], check=True, stdout=subprocess.PIPE, timeout=2
)
reply = json.loads(result.stdout)
if request["command"] == "observe" and reply["state"]["payments"]:
    state = reply["state"]
    if profile == "silent":
        state["balance"] -= 1
    elif profile == "partial":
        state["payments"] = [{"op": "pay"}]
    elif profile == "missing_audit":
        state["audit"].clear()
if profile == "invalid_reply" and request["command"] == "apply":
    reply["outcomes"] = []
print(json.dumps(reply))
