#!/bin/sh
# Run only on Alpine Linux, for independent comparison, not graph generation.
set -eu
if ! command -v apk >/dev/null 2>&1; then
    echo 'Run this script in Alpine Linux (e.g. Docker alpine:3.22).' >&2
    exit 1
fi
repo=https://dl-cdn.alpinelinux.org/alpine/v3.22/main
apk --repositories-file /dev/null --repository "$repo" update
for package in musl zlib xz-libs; do
    echo "==== Native apk: $package ===="
    apk --repositories-file /dev/null --repository "$repo" policy "$package"
    apk --repositories-file /dev/null --repository "$repo" info -R "$package"
    apk --repositories-file /dev/null --repository "$repo" dot "$package"
done
