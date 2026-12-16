"""Command-line entry point."""
import argparse
from dataclasses import asdict
import sys

import yaml

from .config import load_config


def main(argv=None):
    """Read configuration and print key-value pairs."""
    parser = argparse.ArgumentParser(description='APK dependency visualizer')
    parser.add_argument('config', nargs='?', default='config.yaml')
    args = parser.parse_args(argv)
    try:
        config = load_config(args.config)
        for key, value in asdict(config).items():
            print(f'{key}: {value}')
    except (OSError, ValueError, yaml.YAMLError) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
