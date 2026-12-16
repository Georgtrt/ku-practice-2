"""Recursive breadth-first traversal, with cycle-safe graph construction."""
from dataclasses import dataclass, field


@dataclass
class Graph:
    """Insertion-ordered adjacency map and BFS discovery order."""

    edges: dict = field(default_factory=dict)
    order: list = field(default_factory=list)


def name_of(node):
    """Ignore the displayed version when filtering a package name."""
    return node.removeprefix('? ').split('=', 1)[0]


def visit_level(frontier, neighbors, blocked, seen, graph):
    """Process a whole BFS layer, then recursively visit the next layer."""
    if not frontier:
        return
    following = []
    for node in frontier:
        graph.order.append(node)
        children = []
        for child in neighbors(node):
            if blocked and blocked in name_of(child):
                continue
            if child not in children:
                children.append(child)
            if child not in seen:
                seen.add(child)
                following.append(child)
        graph.edges[node] = children
    visit_level(following, neighbors, blocked, seen, graph)


def bfs(root, neighbors, blocked=''):
    """Traverse from root, retaining cyclic and shared edges."""
    if blocked and blocked in name_of(root):
        raise ValueError('filter excludes the root package')
    graph = Graph()
    visit_level([root], neighbors, blocked, {root}, graph)
    return graph


def reverse_graph(nodes, neighbors, blocked=''):
    """Invert all repository edges, omitting filtered package names."""
    result = {}
    for node in nodes:
        if blocked and blocked in name_of(node):
            continue
        result.setdefault(node, [])
        for child in neighbors(node):
            if blocked and blocked in name_of(child):
                continue
            parents = result.setdefault(child, [])
            if node not in parents:
                parents.append(node)
    return result


def reverse_bfs(root, nodes, neighbors, blocked=''):
    """Reuse recursive BFS on the inverted graph."""
    reverse = reverse_graph(nodes, neighbors, blocked)
    return bfs(root, lambda node: reverse.get(node, ()), blocked)
