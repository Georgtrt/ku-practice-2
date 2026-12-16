"""Reverse dependency analysis tests."""
import unittest
from src.graph import reverse_bfs
from src.repository import test_repository


class ReverseTests(unittest.TestCase):
    """Verify inversion, reuse of BFS and cycle handling."""

    def setUp(self):
        self.repo = test_repository('examples/graph.yaml')

    def test_reverse_a(self):
        graph = reverse_bfs('A', self.repo, self.repo.__getitem__)
        self.assertEqual(graph.order, ['A', 'D', 'F', 'B', 'C', 'G'])
        self.assertIn('A', graph.edges['B'])

    def test_reverse_leaf(self):
        graph = reverse_bfs('G', self.repo, self.repo.__getitem__)
        self.assertEqual(graph.order, ['G'])

    def test_reverse_filter(self):
        graph = reverse_bfs('A', self.repo, self.repo.__getitem__, 'F')
        self.assertEqual(graph.order, ['A', 'D', 'B', 'C'])
