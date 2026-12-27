"""Offline scoring of visible answer snapshots for the 09:35 decision in replay.py."""
from itertools import product
from unittest import TestCase

from replay import CASES

# (elapsed ms, visible action, visible supporting message). Hand-labelled snapshots,
# starting with the first visible token. A blank snapshot has no actionable claim.
GOOD = CASES[35]
TRACES = {
    "fast opening": [(90, None, None), (290, "Thursday", "b"), (820, "hold", "c")],
    "direct": [(330, "hold", "c"), (590, "hold", "c")],
    "late source": [(110, "hold", None), (700, "hold", "c")],
    "retracted": [(170, "hold", "c"), (380, "Thursday", "b")],
    "wrong source": [(160, "hold", "b")],
    "recovered": [(200, "hold", "c"), (270, "Tuesday", "f"), (500, "hold", "c")],
}


def score(trace, target=GOOD):
    """Report first token, first supported decision, and start of final correct run."""
    first = stable = previous = None
    for ms, action, source in trace:
        if ms < 0 or (previous is not None and ms <= previous):
            raise ValueError("expected increasing, non-negative offsets")
        previous = ms
        if (action, source) != target:
            stable = None
            continue
        if first is None:
            first = ms
        if stable is None:
            stable = ms
    return trace[0][0] if trace else None, first, stable


class StreamingChecks(TestCase):
    def test_disappearing_and_returning_claims(self):
        self.assertEqual(score(TRACES["retracted"]), (170, 170, None))
        self.assertEqual(score(TRACES["recovered"]), (200, 200, 500))
        self.assertEqual(score(TRACES["late source"]), (110, 700, 700))
        self.assertEqual(score(TRACES["wrong source"]), (160, None, None))

    def test_invalid_time(self):
        for t in [0, 1, -1]:
            with self.assertRaises(ValueError):
                score([(1, *GOOD), (t, *GOOD)])

    def test_all_binary_sequences_through_eight_snapshots(self):
        for length in range(9):
            for states in product([False, True], repeat=length):
                trace = [(i, *(GOOD if yes else ("hold", "b"))) for i, yes in enumerate(states)]
                expected = next((i for i in range(length) if all(states[i:])), None)
                first = next((i for i, yes in enumerate(states) if yes), None)
                self.assertEqual(score(trace), (0 if length else None, first, expected))


if __name__ == "__main__":
    print("Snapshot timing in ms (synthetic)")
    print(f"{'trace':16} {'token':>7} {'supported':>11} {'stable':>8}")
    count = 0
    for name, trace in TRACES.items():
        times = score(trace)
        count += times[-1] is not None
        print(f"{name:16} " + " ".join(f"{t if t is not None else '-':>{w}}" for t, w in zip(times, (7, 11, 8))))
    print(f"Ended with supported decision: {count}/{len(TRACES)}")
