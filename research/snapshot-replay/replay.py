"""Reproduce a two-read inconsistency in an agent's use of a versioned table.

No network, model or real repository. The vectors deliberately make each lookup
unambiguous. Only the version chosen for the second lookup should vary.
"""
from collections import Counter
from dataclasses import dataclass
from itertools import combinations_with_replacement
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import re

import lancedb

# Four atomic commits. The second changes a third, unrelated file.
COMMITS = [(3, 2000, "a"), (3, 2000, "b"), (2, 3000, "b"), (4, 1500, "b")]
QUERIES = {"attempts.ts": [1., 0., 0.], "timeout.ts": [0., 1., 0.]}


def documents(commit):
    attempts, timeout, doc = commit
    return [
        {"path": "attempts.ts", "text": f"export const MAX_ATTEMPTS = {attempts};",
         "vector": QUERIES["attempts.ts"]},
        {"path": "timeout.ts", "text": f"export const TIMEOUT_MS = {timeout};",
         "vector": QUERIES["timeout.ts"]},
        {"path": "notes.md", "text": doc, "vector": [0., 0., 1.]},
    ]


@dataclass(frozen=True)
class Hit:
    path: str
    version: int
    value: int


def read(table, path):
    # One writer, with writes scheduled between reads only.
    result = table.search(QUERIES[path]).limit(1).to_list()
    assert len(result) == 1 and result[0]["path"] == path
    assert result[0]["_distance"] == 0
    literal = re.search(r" = (\d+);$", result[0]["text"])
    assert literal
    return Hit(path, table.version, int(literal.group(1)))


def run(db, i, j):
    name = f"code_{i}_{j}"
    writer = db.create_table(name, data=documents(COMMITS[0]))
    for change in COMMITS[1:i+1]:
        writer.add(documents(change), mode="overwrite")
    reader = db.open_table(name)
    first = read(reader, "attempts.ts")
    for change in COMMITS[i+1:j+1]:
        writer.add(documents(change), mode="overwrite")
    reader.checkout_latest()
    second = read(reader, "timeout.ts")
    assert (first.version, second.version) == (i+1, j+1)

    # Option 1: preserve the question's original view.
    reader.checkout(first.version)
    pinned = read(reader, "timeout.ts")
    # Option 2: when freshness matters, redo the earlier lookup at the new version.
    reader.checkout(second.version)
    retry = read(reader, "attempts.ts")
    assert pinned.version == first.version and retry.version == second.version
    # Validate the literals too. The total alone cannot identify a stale pair.
    assert (first.value, pinned.value) == COMMITS[i][:2]
    assert (retry.value, second.value) == COMMITS[j][:2]
    return dict(start=i+1, finish=j+1, first=first.value, second=second.value,
                refresh=first.value*second.value, pin=first.value*pinned.value,
                reread=retry.value*second.value)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as root:
        db = lancedb.connect(root)
        rows = [run(db, i, j) for i, j in combinations_with_replacement(range(len(COMMITS)), 2)]
        db.close()
    possible = {a*b for a, b, _ in COMMITS}
    assert possible == {6000}
    print("lancedb", lancedb.__version__)
    print("start end   first second   refresh    pin reread   (times in ms)")
    for row in rows:
        print("{start:5} {finish:3} {first:7} {second:6} {refresh:9} {pin:6} {reread:6}".format(**row))
    wrong = Counter(mode for row in rows for mode in ("refresh", "pin", "reread")
                    if row[mode] not in possible)
    assert wrong == {"refresh": 5}
    if args.json:
        args.json.write_text(json.dumps(rows, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
