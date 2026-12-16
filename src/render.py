"""Mermaid source and an ASCII tree of a dependency graph."""
from html import escape


def mermaid(graph):
    """Return Mermaid text, with safe IDs and readable version labels."""
    ids = {node: f'n{i}' for i, node in enumerate(graph.order)}
    lines = ['flowchart TD']
    for node, ident in ids.items():
        label = escape(node, quote=True)
        lines.append(f'    {ident}["{label}"]')
    for node, children in graph.edges.items():
        for child in children:
            lines.append(f'    {ids[node]} --> {ids[child]}')
    return '\n'.join(lines)


def tree_branch(node, graph, prefix, last, seen, path):
    """Yield an ASCII branch; mark cycles and previously expanded nodes."""
    lead = prefix + ('`-- ' if last else '|-- ')
    if node in path:
        yield lead + node + ' [cycle]'
        return
    if node in seen:
        yield lead + node + ' [shared]'
        return
    yield lead + node
    seen.add(node)
    children = graph.edges[node]
    extra = '    ' if last else '|   '
    for i, child in enumerate(children):
        yield from tree_branch(child, graph, prefix + extra,
                               i == len(children) - 1, seen, path | {node})


def ascii_tree(graph):
    """Render a cycle-safe ASCII tree starting at the BFS root."""
    root = graph.order[0]
    lines = [root]
    children = graph.edges[root]
    seen = {root}
    for i, child in enumerate(children):
        lines.extend(tree_branch(child, graph, '', i == len(children) - 1,
                                 seen, {root}))
    return '\n'.join(lines)
