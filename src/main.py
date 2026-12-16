"""Command-line entry point."""
import argparse
from dataclasses import asdict
import sys
import tarfile

import yaml

from .config import load_config
from .apk import fetch_index, select_package


def main(argv=None):
    """Read configuration and print key-value pairs."""
    parser = argparse.ArgumentParser(description='APK dependency visualizer')
    parser.add_argument('config', nargs='?', default='config.yaml')
    parser.add_argument('--stage', choices=('1', '2'), default='2')
    args = parser.parse_args(argv)
    try:
        config = load_config(args.config)
        if args.stage == '1':
            for key, value in asdict(config).items():
                print(f'{key}: {value}')
        elif config.test_mode:
            raise ValueError('Stage 2 requires an APK repository URL')
        else:
            package = select_package(fetch_index(config.repository),
                                     config.package, config.version)
            print('Direct dependencies:', *package.dependencies)
    except (OSError, ValueError, yaml.YAMLError, tarfile.TarError) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
