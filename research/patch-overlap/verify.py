"""Check the optimized computation a second way against the pinned file."""
from pathlib import Path
from random import Random
from statistics import mean, stdev
import sys

import duckdb

from check import expected, load, neighbors


def verify(path):
    files = load(path)
    # Parse the header a different way. No patch bodies leave this process.
    slow = {}
    with duckdb.connect() as db:
        for repo, issue, patch in db.execute(
            "SELECT repo, instance_id, patch FROM read_parquet(?) ORDER BY instance_id",
            [str(path)],
        ).fetchall():
            paths = set()
            for line in patch.splitlines():
                if line.startswith("diff --git "):
                    _, _, src, dst = line.split()
                    assert src.startswith("a/") and dst.startswith("b/")
                    paths.add((repo, dst[2:]))
            slow[issue] = paths
    assert files == slow
    adj = {a: {b for b in slow if a != b and slow[a] & slow[b]} for a in slow}
    assert adj == neighbors(files)
    print("Header parser and pairwise intersections agree on all 500 issues.")
    r = Random(1125)
    counts = []
    for _ in range(5000):
        selected = set(r.sample(list(adj), 100))
        counts.append(sum(not adj[i].issubset(selected) for i in selected))
    print(f"5,000 samples: mean {mean(counts):.4f}, standard deviation {stdev(counts):.2f}")
    print("Nearest-rank 5th and 95th percentiles:", sorted(counts)[249], sorted(counts)[4749])
    assert abs(mean(counts) - expected(adj, 100)) < 0.25


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run without -O to keep checks enabled")
    verify(Path(sys.argv[1]))
