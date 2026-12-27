"""Offline experiment. Python 3.10+, SQLite via the standard library."""
from itertools import product, permutations
import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory

FAULTS = ("ack", "miss", "visible", "delayed")
TEXT = "Your replacement is on its way."
POLICIES = ("retry", "text", "order", "keyed")
# Each worker reads once, then executes or skips the write. The first occurrence
# of a letter is its read. The second occurrence is its decision.
ORDERS = sorted({"".join(p) for p in permutations("AABB")})


def replay(path, initial, policy, schedule, team):
    # Separate SQLite connections model workers. Scheduling is explicit so every
    # interleaving can be repeated. A successful write commits before the next event.
    dbs = {w: sqlite3.connect(path, isolation_level=None) for w in "AB"}
    db = dbs["A"]
    try:
        db.execute("DROP TABLE IF EXISTS delivery")
        db.execute("CREATE TABLE delivery (intent TEXT, body TEXT, readable INTEGER)")
        if policy == "keyed":
            db.execute("CREATE UNIQUE INDEX once_per_intent ON delivery(intent)")

        def post(conn, key, visible=True):
            sql = "INSERT INTO delivery VALUES (?, ?, ?)"
            if policy == "keyed":
                sql += " ON CONFLICT(intent) DO NOTHING"
            return conn.execute(sql, (key, TEXT, int(visible))).rowcount

        log = []
        for key, fault in initial.items():
            if fault != "miss":
                post(db, key, fault != "delayed")
            # The worker only gets the timeout. Fault labels stay in the harness.
            if fault == "ack":
                continue
            decisions = {}
            for worker in schedule:
                conn = dbs[worker]
                if worker not in decisions:
                    seen = list(conn.execute("SELECT intent,body FROM delivery WHERE readable=1"))
                    skip = ((policy=="text" and any(body==TEXT for _,body in seen)) or
                            (policy=="order" and any(k==key for k,_ in seen)))
                    decisions[worker] = skip
                    log.append([key,worker,"skip" if skip else "will retry"])
                elif not decisions[worker]:
                    log.append([key,worker,"wrote" if post(conn,key) else "already committed"])
        db.execute("UPDATE delivery SET readable=1")
        counts = dict(db.execute("SELECT intent,count(*) FROM delivery GROUP BY intent"))
        final = [counts.get(k,0) for k in initial]
        return dict(group=team, initial=list(initial.values()), schedule=schedule,
                    policy=policy, deliveries=final, correct=all(v==1 for v in final), trace=log)
    finally:
        for db in dbs.values():
            db.close()


def suite():
    with TemporaryDirectory() as temp:
        path = str(Path(temp)/"model.db")
        for policy in POLICIES:
            for pair in product(FAULTS,repeat=2):
                yield replay(path,dict(zip(("101:ship","102:ship"),pair)),policy,"AA","two orders")
            for fault,schedule in product(FAULTS[1:],ORDERS):
                yield replay(path,{"101:ship":fault},policy,schedule,"two workers")


if __name__ == "__main__":
    for row in suite():
        print(json.dumps(row,separators=(",",":")))
