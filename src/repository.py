"""Resolve metadata to graph vertices and load local test repositories."""
from collections import defaultdict
from pathlib import Path
import re

import yaml

from .version import matches, split_requirement, version_key


class ApkRepository:
    """Resolve package names and virtual provides from one APK index."""

    def __init__(self, packages):
        self.packages = packages
        self.providers = defaultdict(list)
        for package in packages.values():
            self.providers[package.name].append((package, package.version))
            for value in package.provides:
                name, _, version = split_requirement(value)
                self.providers[name].append((package, version))

    def resolve(self, value):
        """Choose a compatible provider; leave missing requirements visible."""
        name, op, expected = split_requirement(value)
        candidates = [p for p, version in self.providers[name]
                      if matches(version, op, expected)]
        if not candidates:
            return f'? {value}'
        return max(candidates, key=lambda p: (
            p.name == name, p.priority, version_key(p.version), p.name
        )).label

    def neighbors(self, label):
        """Resolve positive runtime dependencies, not conflict rules."""
        if label not in self.packages:
            return ()
        values = self.packages[label].dependencies
        return tuple(dict.fromkeys(self.resolve(value) for value in values
                                   if not value.startswith('!')))


def test_repository(path):
    """Load a closed YAML graph with uppercase Latin vertex names."""
    graph = yaml.safe_load(Path(path).read_text(encoding='utf-8'))
    if not isinstance(graph, dict) or not graph:
        raise ValueError('Test repository must be a nonempty YAML mapping')
    for key, values in graph.items():
        if not isinstance(key, str) or not re.fullmatch('[A-Z]+', key):
            raise ValueError(f'Invalid test package: {key}')
        if not isinstance(values, list):
            raise ValueError(f'Expected a list for {key}')
        for value in values:
            if not isinstance(value, str) or value not in graph:
                raise ValueError(f'Unknown test dependency: {value}')
    return graph
