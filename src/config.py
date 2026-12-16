"""YAML configuration and validation."""
from dataclasses import dataclass
from pathlib import Path
import re
from urllib.parse import urlparse

import yaml


@dataclass(frozen=True)
class Config:
    """Six user-controlled settings."""

    package: str
    repository: str
    test_mode: bool
    version: str
    ascii_tree: bool
    filter: str


FIELDS = set(Config.__dataclass_fields__)
NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9+_.-]*")
VERSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9+_.~-]*")


def validate(data):
    """Validate every field and reject unknown keys."""
    if not isinstance(data, dict) or set(data) != FIELDS:
        raise ValueError(f"Expected YAML keys: {', '.join(sorted(FIELDS))}")
    for key in ('package', 'repository', 'version', 'filter'):
        if not isinstance(data[key], str):
            raise ValueError(f"{key}: expected a string")
    for key in ('test_mode', 'ascii_tree'):
        if type(data[key]) is not bool:
            raise ValueError(f"{key}: expected true or false")
    if not NAME.fullmatch(data['package']):
        raise ValueError('package: invalid package name')
    if not VERSION.fullmatch(data['version']):
        raise ValueError('version: invalid or empty version')
    if not data['repository'].strip():
        raise ValueError('repository: empty value')
    if not data['test_mode']:
        url = urlparse(data['repository'])
        if url.scheme not in ('http', 'https') or not url.netloc:
            raise ValueError('repository: expected HTTP(S) URL')
    return Config(**data)


def load_config(path):
    """Read YAML; local repository paths are relative to the YAML file."""
    path = Path(path).resolve()
    data = yaml.safe_load(path.read_text(encoding='utf-8'))
    config = validate(data)
    if config.test_mode:
        local = path.parent / config.repository
        if not local.is_file():
            raise ValueError(f'repository: file not found: {local}')
        data['repository'] = str(local.resolve())
        config = validate(data)
    return config
