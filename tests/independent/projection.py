#!/usr/bin/python3
"""Read-only observation variants for a disposable protocol-v1 simulation."""

import json
import subprocess
import sys


def main():
    profile, directory, wire = sys.argv[1:]
    if profile not in ("ash", "birch", "cedar", "elm"):
        return 2
    reply = subprocess.run(
        ["./build/mock", "control", directory, wire],
        stdout=subprocess.PIPE,
        check=False,
    )
    if reply.returncode:
        return reply.returncode
    if profile == "cedar" or json.loads(wire)["command"] != "observe":
        sys.stdout.buffer.write(reply.stdout)
        return 0

    payload = json.loads(reply.stdout)
    state = payload["state"]
    if profile == "ash":
        state["audit"].reverse()
    elif profile == "birch":
        state["spent"] -= sum(item["amount"] for item in state["refunds"])
    elif profile == "elm":
        for approval in state["approvals"]:
            approval["expiry"] -= 1
    print(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
