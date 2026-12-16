"""Recursive BFS, cycles and filtering."""
import unittest
from src.graph import bfs
from src.repository import ApkRepository, test_repository
from src.apk import parse_index
from src.version import matches


class GraphTests(unittest.TestCase):
    """Exercise graphs with shared and cyclic dependencies."""

    def setUp(self):
        self.repo = test_repository('examples/graph.yaml')

    def test_bfs_order(self):
        graph = bfs('A', self.repo.__getitem__)
        self.assertEqual(graph.order, ['A', 'B', 'C', 'D', 'E'])

    def test_cycle(self):
        graph = bfs('A', self.repo.__getitem__)
        self.assertEqual(graph.edges['D'], ['A'])
        self.assertEqual(graph.edges['C'], ['D', 'E'])

    def test_filter(self):
        graph = bfs('A', self.repo.__getitem__, 'D')
        self.assertEqual(graph.order, ['A', 'B', 'C', 'E'])
        self.assertEqual(graph.edges['B'], [])

    def test_filter_root(self):
        with self.assertRaises(ValueError):
            bfs('A', self.repo.__getitem__, 'A')

    def test_isolated(self):
        self.assertEqual(bfs('H', self.repo.__getitem__).edges, {'H': []})

    def test_provider(self):
        index = 'P:a\nV:1\nD:so:x b>=2 !c\n\nP:b\nV:2\np:so:x\n'
        repo = ApkRepository(parse_index(index))
        self.assertEqual(repo.neighbors('a=1'), ('b=2',))
        self.assertEqual(repo.resolve('b>2'), '? b>2')

    def test_version_conditions(self):
        self.assertTrue(matches('1.10-r1', '>', '1.2-r0'))
        self.assertTrue(matches('1.2.3-r0', '~', '1.2'))
        self.assertFalse(matches('1.20-r0', '~', '1.2'))
        self.assertFalse(matches('1.2_rc1-r0', '>=', '1.2-r0'))
