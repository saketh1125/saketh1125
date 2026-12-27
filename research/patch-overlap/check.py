"""Explore overlap between two hypothetical slices of one public test set.

This reads only identifiers and file headers from the reference patch field.
Never send reference paths or answers to the agent being evaluated.
"""
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import chain
from math import comb
from pathlib import Path
import sys

REV = "c104f840cc67f8b6eec6f759ebc8b2693d585d4a"
URL = (f"https://huggingface.co/datasets/princeton-nlp/SWE-bench_Verified/resolve/{REV}"
       "/data/test-00000-of-00001.parquet")
DIGEST = "a45b1fe4e2f0c8390b2b2938ac83e92ed5979000856808f3679c07812e9e6dcd"


def load(path):
    import duckdb

    if sha256(path.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Use the exact Verified snapshot in the README")
    with duckdb.connect() as db:
        rows = db.execute(r"""
            SELECT repo, instance_id,
                   regexp_extract_all(patch, '(?m)^diff --git a/[^\n]+ b/([^\n]+)$', 1),
                   len(regexp_extract_all(patch, '(?m)^diff --git '))
            FROM read_parquet(?) ORDER BY instance_id
        """, [str(path)]).fetchall()
    assert len(rows) == len({i for _, i, _, _ in rows}) == 500
    assert all(n == len(set(paths)) > 0 for _, _, paths, n in rows)
    return {i: frozenset((repo, p) for p in paths) for repo, i, paths, _ in rows}


def neighbors(files):
    by_path = defaultdict(set)
    for case, paths in files.items():
        for path in paths:
            by_path[path].add(case)
    # A pair can share several paths. Count the other issue just once.
    return {i: set().union(*(by_path[p] for p in paths)) - {i} for i, paths in files.items()}


def components(adj):
    unseen = set(adj)
    while unseen:
        todo = [min(unseen)]
        group = set()
        while todo:
            current = todo.pop()
            if current in unseen:
                group.add(current)
                unseen.remove(current)
                todo.extend(adj[current] & unseen)
        yield frozenset(group)


def expected(adj, size):
    """Expected number of rows in the small side with a neighbor outside."""
    n = len(adj)
    if not 0 < size < n:
        raise ValueError("both sides must be nonempty")
    return size / n * sum(1 - comb(size - 1, len(js)) / comb(n - 1, len(js))
                          for js in adj.values())


def key(value):
    return sha256(value.encode()).digest()


def grouped_split(groups, size):
    """Find one feasible selection, ordered by a fixed hash. No model scores."""
    options = {0: frozenset()}
    for group in sorted(groups, key=lambda g: key(min(g))):
        for n in sorted(options, reverse=True):
            if n + len(group) <= size:
                options.setdefault(n + len(group), options[n] | group)
    return options[size]


def summarize(files):
    adj = neighbors(files)
    n = len(files)
    groups = list(components(adj))
    sizes = sorted(Counter(map(len, groups)).items())
    print("Issues:", n)
    print("Repositories:", len({r for r, _ in chain.from_iterable(files.values())}))
    print("File headers:", sum(map(len, files.values())))
    print("Distinct (repository, path) pairs:", len(set().union(*files.values())))
    print("Issues sharing a path with another issue:", sum(map(bool, adj.values())))
    print("Connected components:", len(groups))
    print("Component size -> count:", dict(sizes))
    print(f"Expected overlap in a uniform 100 of 500: {expected(adj, 100):.4f}")
    print()
    for label, selected in [
        ("SHA-256 of issue ID", set(sorted(files, key=key)[:100])),
        ("Whole components", grouped_split(groups, 100)),
    ]:
        other = files.keys() - selected
        assert len(selected) == 100 and len(other) == 400
        cross = sum(bool(adj[i] & other) for i in selected)
        if label == "Whole components":
            assert not set().union(*(files[i] for i in selected)).intersection(
                set().union(*(files[i] for i in other)))
        print(label)
        print("  Selected issues sharing a path with the other 400:", cross)
        print("  Singletons among selected:", sum(not adj[i] for i in selected))
        print("  Repositories represented:", len({r for i in selected for r, _ in files[i]}))
        print("  Selection digest:", sha256("\n".join(sorted(selected)).encode()).hexdigest())


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Please run without -O to keep checks enabled")
    summarize(load(Path(sys.argv[1])))
