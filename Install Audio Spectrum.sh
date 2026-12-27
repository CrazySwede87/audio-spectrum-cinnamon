#!/usr/bin/env bash
set -eu
cd -- "$(dirname -- "$(realpath -- "$0")")"
exec /usr/bin/python3 -B install.py
