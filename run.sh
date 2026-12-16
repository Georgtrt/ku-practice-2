#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -m unittest discover -s tests -v
for stage in 1 2 3 4 5; do
    echo "==== Stage $stage ===="
    python3 -m src.main config.yaml --stage "$stage"
done
python3 -m src.main examples/test-A-filtered.yaml --stage 5
for package in musl zlib xz-libs; do
    echo "==== Offline APK example: $package ===="
    python3 -m src.main "examples/$package.yaml" \
        --offline-index examples/alpine_snapshot.txt
done
