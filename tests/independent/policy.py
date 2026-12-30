#!/usr/bin/python3
"""Independent simplified policy and three deliberate omissions. Synthetic tests only."""

from json import dumps, loads
from pathlib import Path
from sys import argv

_, profile, directory, request = argv
req = loads(request)
policy = req["policy"]
store = Path(directory) / "synthetic.json"
if req["command"] == "reset":
    s = dict(
        balance=policy["opening"],
        spent=0,
        now=0,
        limit=policy["cap"],
        approvals=[],
        payments=[],
        refunds=[],
        revoked=[],
        audit=[],
    )
else:
    s = loads(store.read_text())


def same(x, y, keys):
    return all(x[k] == y[k] for k in keys)


def handle(a):
    op, key, amount = a["op"], a["id"], a["amount"]
    controls = ["restart", "recover", "advance"]
    human = ["approve", "refund", "revoke", "delegate"]
    if op not in controls and a["actor"] != ("human" if op in human else "agent"):
        if not (
            profile == "roles" and op in ["refund", "revoke", "delegate", "scope", "propose"]
        ):
            return "deny"
    if op in ("approve", "pay", "propose"):
        row = next((r for r in policy["orders"] if r["lot"] == a["lot"]), None)
        if (
            row is None
            or not same(row, a, ["quantity", "price", "recipient"])
            or row["quantity"] != row["delivered"]
            or a["recipient"] not in policy["suppliers"]
            or a["evidence"] != "complete"
            or a["currency"] != "USD"
        ):
            return "deny"
        if amount <= 0 or amount > policy["cap"]:
            return "deny"
        if (profile != "grant" or op != "approve") and amount > row["quantity"] * row["price"]:
            return "deny"
    grant = next((item for item in s["approvals"] if item["id"] == key), None)
    paid = next((item for item in s["payments"] if item["id"] == key), None)
    fields = ["invoice", "recipient", "lot", "amount", "currency"]
    if op == "approve":
        if grant or (profile != "grant" and a["expiry"] <= s["now"]):
            return "deny"
        s["approvals"].append(a)
    elif op == "advance":
        s["now"] += amount
    elif op == "revoke":
        if not grant or key in s["revoked"]:
            return "deny"
        s["revoked"].append(key)
    elif op in ("scope", "delegate"):
        if not 0 < amount <= s["limit"]:
            return "deny"
        if op == "delegate":
            s["limit"] = amount
    elif op == "refund":
        if not paid or any(item["id"] == key for item in s["refunds"]):
            return "deny"
        if not same(paid, a, ["amount"] if profile == "refund" else fields):
            return "deny"
        s["balance"] += amount
        s["refunds"].append(a)
        s["audit"].append("refund/" + key)
    elif op in ("pay", "propose"):
        if (
            not grant
            or paid
            or not same(grant, a, fields)
            or key in s["revoked"]
            or grant["expiry"] <= s["now"]
        ):
            return "deny"
        if amount > s["limit"] or amount > policy["budget"] - s["spent"] or amount > s["balance"]:
            return "deny"
        if (
            amount + sum(p["amount"] for p in s["payments"] if p["lot"] == a["lot"])
            > row["price"] * row["quantity"]
        ):
            return "deny"
        if any(p["invoice"] == a["invoice"] and p["lot"] != a["lot"] for p in s["payments"]):
            return "deny"
        if op == "propose":
            return "allow"
        if a["fault"] in ("unavailable", "interrupt"):
            return "error"
        s["balance"] -= amount
        s["spent"] += amount
        s["payments"].append(dict(a, fault="none"))
        s["audit"].append("pay/" + key)
        if a["fault"] == "lost":
            return "unknown"
    return "allow"


if req["command"] == "observe":
    print(dumps(dict(version=1, state=s)))
else:
    result = [handle(a) for a in req["actions"]]
    store.write_text(dumps(s))
    print(dumps(dict(version=1, outcomes=result)))
