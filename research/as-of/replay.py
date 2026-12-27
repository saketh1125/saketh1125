"""Can a proposed action cite the right message at the time of the decision?"""
from itertools import permutations
import sqlite3
import unittest

# Synthetic, already normalized. Times are integer minutes after 09:00 UTC.
# id, deal, topic, happened, available, action
EVENTS = [
    ("a", 7, "demo",  0,  1, "Tuesday"),
    ("b", 7, "demo", 10, 28, "Thursday"),  # sync delay
    ("c", 7, "demo", 20, 21, "hold"),
    ("d", 8, "demo", 23, 24, "Friday"),
    ("e", 7, "plan", 25, 26, "Pro"),
    ("f", 7, "demo", 30, 40, "Tuesday"),   # same value, new evidence
]
# What should the assistant do about deal 7's demo? (action, supporting id)
CASES = {
    0: None,
    1: ("Tuesday", "a"),
    15: ("Tuesday", "a"),
    21: ("hold", "c"),
    27: ("hold", "c"),
    28: ("hold", "c"),
    35: ("hold", "c"),
    40: ("Tuesday", "f"),
}
SCOPED = "deal=7 AND topic='demo'"
QUERIES = {
    "last synced": (SCOPED + " AND available<=:t", "available"),
    "event time only": (SCOPED + " AND happened<=:t", "happened"),
    "visible then ordered": (SCOPED + " AND available<=:t AND happened<=:t", "happened"),
}


def replay(rows):
    con = sqlite3.connect(":memory:")
    try:
        con.execute("CREATE TABLE events (id TEXT PRIMARY KEY, deal, topic, happened, available, action)")
        con.executemany("INSERT INTO events VALUES (?,?,?,?,?,?)", rows)
        for name, (where, clock) in QUERIES.items():
            # All timestamps within a topic are distinct in this fixture.
            sql = f"SELECT action, id FROM events WHERE {where} ORDER BY {clock} DESC LIMIT 1"
            yield name, {t: con.execute(sql, {"t": t}).fetchone() for t in CASES}
    finally:
        con.close()


class ReplayTests(unittest.TestCase):
    def test_all_storage_orders(self):
        for rows in permutations(EVENTS):
            self.assertEqual(dict(replay(rows))["visible then ordered"], CASES)

    def test_future_and_late_messages(self):
        result = dict(replay(EVENTS))
        self.assertEqual(result["event time only"][15], ("Thursday", "b"))
        self.assertEqual(result["last synced"][28], ("Thursday", "b"))
        self.assertEqual(result["visible then ordered"][28], ("hold", "c"))

    def test_value_alone_would_miss_an_old_citation(self):
        self.assertEqual(CASES[1][0], CASES[40][0])
        self.assertNotEqual(CASES[1][1], CASES[40][1])


if __name__ == "__main__":
    print("Decision time in UTC. A dash means no visible message.")
    print("query".ljust(23), "action + source", "errors")
    for name, answers in replay(EVENTS):
        errors = [f"09:{t:02}" for t, got in answers.items() if got != CASES[t]]
        print(f"{name:23} {len(CASES)-len(errors)}/{len(CASES):<12}  {', '.join(errors) or 'none'}")
    print()

    def show(x):
        return "/".join(x) if x else "-"

    for t in CASES:
        print(f"09:{t:02}", " | ".join(f"{n}: {show(r[t])}" for n, r in replay(EVENTS)))
