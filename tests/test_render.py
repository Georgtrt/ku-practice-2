"""Mermaid and ASCII tree output tests."""
import unittest
from src.graph import bfs
from src.render import ascii_tree, mermaid
from src.repository import test_repository


class RenderTests(unittest.TestCase):
    """Check every edge, isolated vertices and repeated branches."""

    def setUp(self):
        repo = test_repository('examples/graph.yaml')
        self.graph = bfs('A', repo.__getitem__)

    def test_mermaid(self):
        text = mermaid(self.graph)
        self.assertTrue(text.startswith('flowchart TD'))
        self.assertIn('n3 --> n0', text)
        self.assertEqual(text.count(' --> '), 6)

    def test_ascii(self):
        text = ascii_tree(self.graph)
        self.assertIn('A [cycle]', text)
        self.assertIn('D [shared]', text)

    def test_single(self):
        graph = bfs('A', lambda _: [])
        self.assertEqual(mermaid(graph), 'flowchart TD\n    n0["A"]')
        self.assertEqual(ascii_tree(graph), 'A')
