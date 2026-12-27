"""Offline word-window replay. Python 3.10+, standard library only."""
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent


def windows(d, size):
    """Pick a single contiguous slice without seeing the annotated evidence."""
    n = d["words"]
    india, remote = d["india"], d["remote"]
    _, a, b = min((abs(i - r), i, r) for i in india for r in remote)
    centers = {"Opening": 0, "Ending": n, "First India": india[0],
               "First remote": remote[0], "Closest pair": (a + b) // 2}
    for name, center in centers.items():
        left = max(0, min(center - size // 2, n - size))
        yield name, (left, min(n, left + size))


def retained(window, spans):
    left, right = window
    return any(left <= start and end <= right for start, end in spans)


def evaluate(rows):
    positives = [r for r in rows if r["evidence"]]
    print(f'{len(rows)} candidate listings, {len(positives)} with an annotated clause')
    print("Each score counts full clauses retained, at most once per listing.")
    for size in (32, 64, 128, 256, 512):
        tally = {}
        for d in positives:
            for name, span in windows(d, size):
                tally[name] = tally.get(name, 0) + retained(span, d["evidence"])
        if size == 32:
            print("Words  " + "  ".join(f"{k:>13}" for k in tally))
        print(f"{size:5}  " + "  ".join(f"{v:>11}/{len(positives)}" for v in tally.values()))
    print("\n64-word audit | + retains a clause, - misses it, . has no label")
    for r in rows:
        marks = "".join(("+" if retained(w, r["evidence"]) else "-")
                        if r["evidence"] else "." for _, w in windows(r, 64))
        print(marks, r["board"], r["role"], "•", r["location"])


if __name__ == "__main__":
    evaluate(json.loads((BASE / "positions.json").read_text(encoding="utf-8")))
