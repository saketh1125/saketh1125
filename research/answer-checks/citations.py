"""A source list can survive a conversion while its citations move.

The first paragraph and first three visible list items in the drop-shipping
example at https://serpapi.com/ai-overview (checked 27 December 2026).
Only the shape and reference indices are needed. Omitted entries in the docs
are excluded. This exercises my own conversion, not a provider's renderer.

Run with python citations.py (Python 3.10+).
"""
from collections import Counter
from copy import deepcopy

BLOCKS = [
    {"type": "paragraph", "reference_indexes": [0, 1, 3]},
    {"type": "heading"},
    {"type": "list", "list": [
        {"reference_indexes": [1, 3]},
        {"reference_indexes": [2, 3]},
        {"reference_indexes": [2, 3]},
    ]},
]


def rows(blocks):
    """Give each claim its source position before any conversion."""
    for i, block in enumerate(blocks):
        if "reference_indexes" in block:
            yield f"block-{i}", block["reference_indexes"]
        for j, item in enumerate(block.get("list", [])):
            if "reference_indexes" in item:
                yield f"block-{i}/item-{j}", item["reference_indexes"]


def edges(claims):
    return Counter((key, index) for key, refs in claims for index in refs)


def inventory(claims):
    return Counter(index for _, refs in claims for index in refs)


def check():
    complete = list(rows(BLOCKS))
    flat = list(rows([{k: v for k, v in b.items() if k != "list"} for b in BLOCKS]))
    assert len(complete) == 4 and sum(edges(complete).values()) == 9
    assert len(flat) == 1 and sum(edges(flat).values()) == 3
    print("Walking just the top level kept 3 of 9 claim-to-source links.")

    # Swap a pair of sources between items. Every reference still occurs the
    # same number of times, and every claim still has the same number of links.
    changed = deepcopy(complete)
    left, right = changed[1][1], changed[2][1]
    left[0], right[0] = right[0], left[0]
    assert inventory(complete) == inventory(changed)
    assert [len(r) for _, r in complete] == [len(r) for _, r in changed]
    lost = edges(complete) - edges(changed)
    assert lost == Counter({("block-2/item-0", 1): 1, ("block-2/item-1", 2): 1})
    print("Swapping two sources preserved all four reference counts.")
    print("Lost links:", list(lost))


if __name__ == "__main__":
    check()
