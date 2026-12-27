"""A tiny exact-search oracle. Smaller distances are better. No external packages."""
from itertools import combinations
from collections import Counter
import unittest


def score(distances, page, k):
    """Compare fixed-ID overlap and best overlap with any valid distance top k."""
    if not 0 < k <= len(distances) or len(set(page)) != k or len(page) != k:
        raise ValueError("expected k distinct IDs and at least k eligible documents")
    if not set(page) <= distances.keys():
        raise ValueError("ineligible ID")
    ranking = sorted(distances, key=lambda item: (distances[item], item))
    cutoff = distances[ranking[k-1]]
    # Only the unfilled slots may go to items at the boundary.
    required = {item for item, d in distances.items() if d < cutoff}
    boundary = {item for item, d in distances.items() if d == cutoff}
    fixed = len(set(page).intersection(ranking[:k]))
    best = len(required.intersection(page)) + min(k-len(required), len(boundary.intersection(page)))
    return fixed/k, best/k


# One-dimensional points at integer distances from zero. IDs 9-12 coincide.
D = {i: min(i, 9) for i in range(1, 13)}
FRONT = tuple(range(1, 9))
ALL = [FRONT+pair for pair in combinations(range(9,13), 2)]


class TestScore(unittest.TestCase):
    def test_all_optimal_sets(self):
        self.assertEqual(Counter(score(D, p, 10) for p in ALL),
                         {(1.0,1.0):1, (0.9,1.0):4, (0.8,1.0):1})

    def test_brute_force_every_possible_page(self):
        for page in combinations(D, 10):
            oracle = max(len(set(page).intersection(target)) for target in ALL)/10
            self.assertEqual(score(D, page, 10)[1], oracle)

    def test_extra_ties_cannot_hide_a_missing_closer_point(self):
        self.assertEqual(score(D, FRONT[1:]+(9,10,11), 10), (0.9,0.9))

    def test_filter_before_ranking(self):
        eligible = {i:d for i,d in D.items() if i not in (9,10)}
        self.assertEqual(score(eligible, FRONT+(11,12), 10), (1.0,1.0))
        with self.assertRaises(ValueError):
            score(eligible, FRONT+(9,10), 10)

    def test_no_ties_and_duplicate_ids(self):
        unique = {i:i for i in D}
        self.assertEqual(score(unique, FRONT+(11,12), 10), (0.8,0.8))
        with self.assertRaises(ValueError):
            score(unique, FRONT+(9,9), 10)


if __name__ == "__main__":
    for page in ALL:
        print(page, "fixed / tie-aware", score(D, page, 10))
    unittest.main()
