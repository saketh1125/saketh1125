from itertools import combinations
from math import comb
import unittest

from check import components, expected, grouped_split, neighbors


class OverlapChecks(unittest.TestCase):
    def test_chain_and_duplicate_edges(self):
        files = {"a": {1, 2}, "b": {1, 2, 3}, "c": {3}, "d": {4}}
        adj = neighbors(files)
        self.assertEqual(adj["a"], {"b"})
        self.assertEqual(adj["b"], {"a", "c"})
        self.assertCountEqual(components(adj), [{"a", "b", "c"}, {"d"}])
        self.assertEqual(grouped_split(components(adj), 3), {"a", "b", "c"})

    def test_identical_names_in_different_repositories(self):
        self.assertEqual(neighbors({1: {("x", "p")}, 2: {("y", "p")}}), {1: set(), 2: set()})

    def test_formula_against_every_graph_on_five_vertices(self):
        vertices = range(5)
        edges = list(combinations(vertices, 2))
        for mask in range(1 << len(edges)):
            adj = {v: set() for v in vertices}
            for bit, (a, b) in enumerate(edges):
                if mask & (1 << bit):
                    adj[a].add(b)
                    adj[b].add(a)
            for size in range(1, 5):
                hits = 0
                for group in combinations(vertices, size):
                    hits += sum(any(j not in group for j in adj[i]) for i in group)
                self.assertAlmostEqual(expected(adj, size), hits / comb(5, size))


if __name__ == "__main__":
    unittest.main()
