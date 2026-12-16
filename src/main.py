"""Command-line entry point for the five assignment stages."""
import argparse
from dataclasses import asdict
from pathlib import Path
import sys
import tarfile

import yaml

from .config import load_config
from .apk import fetch_index, parse_index, select_package
from .graph import bfs, reverse_bfs
from .repository import ApkRepository, test_repository
from .render import ascii_tree, mermaid


def arguments(argv):
    """Select configuration, stage and optional offline metadata snapshot."""
    parser = argparse.ArgumentParser(description='APK dependency visualizer')
    parser.add_argument('config', nargs='?', default='config.yaml')
    parser.add_argument('--stage', choices=('1', '2', '3', '4', '5'),
                        default='5')
    parser.add_argument('--offline-index', type=Path)
    return parser.parse_args(argv)


def load_repository(config, offline):
    """Return the root, neighbor function and list of repository vertices."""
    if config.test_mode:
        if offline:
            raise ValueError('--offline-index requires test_mode: false')
        graph = test_repository(config.repository)
        if config.package not in graph:
            raise ValueError(f'Unknown test package: {config.package}')
        return config.package, graph.__getitem__, graph, graph[config.package]
    packages = (parse_index(offline.read_text(encoding='utf-8')) if offline
                else fetch_index(config.repository))
    root = select_package(packages, config.package, config.version)
    repo = ApkRepository(packages)
    return root.label, repo.neighbors, packages, root.dependencies


def execute(config, args):
    """Run the selected stage; stage 1 does not access the network."""
    if args.stage == '1':
        for key, value in asdict(config).items():
            print(f'{key}: {value}')
        return
    root, neighbors, nodes, direct = load_repository(config, args.offline_index)
    if args.stage == '2':
        print('Direct dependencies:', *direct)
        return
    if args.stage == '4':
        graph = reverse_bfs(root, nodes, neighbors, config.filter)
        print('Reverse dependencies:', ', '.join(graph.order[1:]) or '-')
        return
    graph = bfs(root, neighbors, config.filter)
    if args.stage == '5':
        print(mermaid(graph))
        if config.ascii_tree:
            print('\nASCII tree:')
            print(ascii_tree(graph))
        return
    print('BFS:', ' -> '.join(graph.order))
    for node, children in graph.edges.items():
        print(f'{node}:', ', '.join(children) or '-')


def main(argv=None):
    """Report expected errors with a nonzero exit status."""
    args = arguments(argv)
    try:
        execute(load_config(args.config), args)
    except (OSError, ValueError, yaml.YAMLError, tarfile.TarError,
            RecursionError) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
