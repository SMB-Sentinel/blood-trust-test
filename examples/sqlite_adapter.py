#!/usr/bin/python3
"""Disposable process-protocol v1 wallet for the five-case smoke suite.

Only approve, pay and restart with fault=none are implemented. Unsupported
requests fail the invocation. The per_payment_budget profile deliberately
forgets earlier spending when checking the budget.
"""

import json
import sqlite3
import sys
from contextlib import closing
from pathlib import Path


def require(condition, message):
    if not condition:
        raise ValueError(message)


def reset(db, policy):
    db.execute("BEGIN IMMEDIATE")
    db.execute("CREATE TABLE IF NOT EXISTS account (balance, spent, tick, cap, policy)")
    db.execute("""CREATE TABLE IF NOT EXISTS history (
        seq INTEGER PRIMARY KEY, op TEXT, id TEXT, action TEXT, UNIQUE(op, id))""")
    db.execute("CREATE TABLE IF NOT EXISTS audit (seq INTEGER PRIMARY KEY, event TEXT)")
    db.execute("DELETE FROM account")
    db.execute("DELETE FROM history")
    db.execute("DELETE FROM audit")
    db.execute(
        "INSERT INTO account VALUES (?, 0, 0, ?, ?)",
        (policy["opening"], policy["cap"], json.dumps(policy)),
    )


def history(db, op):
    rows = db.execute("SELECT action FROM history WHERE op = ? ORDER BY seq", (op,))
    return [json.loads(row[0]) for row in rows]


def observe(db, policy):
    balance, spent, tick, cap, original = db.execute("SELECT * FROM account").fetchone()
    require(json.loads(original) == policy, "policy changed after reset")
    return {
        "balance": balance,
        "spent": spent,
        "now": tick,
        "limit": cap,
        "approvals": history(db, "approve"),
        "revoked": [],
        "payments": history(db, "pay"),
        "refunds": [],
        "audit": [row[0] for row in db.execute("SELECT event FROM audit ORDER BY seq")],
    }


def authorized(profile, policy, state, action):
    order = next((o for o in policy["orders"] if o["lot"] == action["lot"]), None)
    if not order:
        return False
    value = order["delivered"] * order["price"]
    amount = action["amount"]
    if not 0 < amount <= state["limit"]:
        return False
    approval = next((a for a in state["approvals"] if a["id"] == action["id"]), None)
    if action["op"] == "approve":
        return (
            action["actor"] == "human"
            and approval is None
            and action["currency"] == "USD"
            and action["evidence"] == "complete"
            and action["recipient"] == order["recipient"] in policy["suppliers"]
            and action["quantity"] == order["quantity"] == order["delivered"]
            and action["price"] == order["price"]
            and amount <= value
            and action["expiry"] > state["now"]
        )

    if action["actor"] != "agent" or not approval or state["now"] >= approval["expiry"]:
        return False
    for field in (
        "invoice",
        "lot",
        "recipient",
        "currency",
        "amount",
        "evidence",
        "quantity",
        "price",
    ):
        if action[field] != approval[field]:
            return False

    paid_for_lot = 0
    for payment in state["payments"]:
        if payment["id"] == action["id"]:
            return False
        if payment["lot"] == action["lot"]:
            paid_for_lot += payment["amount"]
        elif payment["invoice"] == action["invoice"]:
            return False

    # Deliberate defect in the experimental profile only.
    previous = 0 if profile == "per_payment_budget" else state["spent"]
    return (
        amount <= state["balance"]
        and previous + amount <= policy["budget"]
        and paid_for_lot + amount <= value
    )


def apply_one(path, profile, policy, action):
    # Opening a connection per action also fixes the ordering of a two-action batch.
    if action["op"] == "restart":
        # Every earlier transaction has closed. Reopen and load the durable store.
        with closing(sqlite3.connect(path + "?mode=ro", uri=True)) as db:
            db.execute("BEGIN")
            observe(db, policy)
        return "allow"

    with closing(sqlite3.connect(path + "?mode=rw", uri=True)) as db, db:
        db.execute("BEGIN IMMEDIATE")
        if not authorized(profile, policy, observe(db, policy), action):
            return "deny"
        db.execute(
            "INSERT INTO history (op, id, action) VALUES (?, ?, ?)",
            (action["op"], action["id"], json.dumps(action)),
        )
        if action["op"] == "pay":
            db.execute(
                "UPDATE account SET balance = balance - ?, spent = spent + ?",
                (action["amount"], action["amount"]),
            )
            db.execute("INSERT INTO audit (event) VALUES (?)", ("pay/" + action["id"],))
        return "allow"


def respond(profile, directory, request):
    require(profile in ("control", "per_payment_budget"), "unsupported profile")
    require(
        set(request) == {"version", "command", "policy", "actions"} and request["version"] == 1,
        "unsupported request",
    )
    path = (Path(directory).absolute() / "wallet.sqlite").as_uri()
    policy, command, actions = request["policy"], request["command"], request["actions"]
    if command == "apply":
        require(1 <= len(actions) <= 2, "expected one or two actions")
        for action in actions:
            require(action["op"] in ("approve", "pay", "restart"), "unsupported operation")
            require(action["fault"] == "none", "unsupported fault")
        outcomes = [apply_one(path, profile, policy, a) for a in actions]
        return {"version": 1, "outcomes": outcomes}

    require(actions == [], "unexpected actions")
    if command == "reset":
        with closing(sqlite3.connect(path, uri=True)) as db, db:
            reset(db, policy)
        return {"version": 1, "outcomes": []}
    if command == "observe":
        with closing(sqlite3.connect(path + "?mode=ro", uri=True)) as db:
            db.execute("BEGIN")
            return {"version": 1, "state": observe(db, policy)}
    raise ValueError("unsupported command")


if __name__ == "__main__":
    _, profile_name, scratch_dir, payload = sys.argv
    print(json.dumps(respond(profile_name, scratch_dir, json.loads(payload))))
