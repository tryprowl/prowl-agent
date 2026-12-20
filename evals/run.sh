#!/bin/sh
set -eu
script="$(dirname "$0")/run.py"

if python3 -c 'import sys, yaml; assert sys.version_info >= (3, 9)' 2>/dev/null; then
    exec python3 "$script" "$@"
elif command -v uv >/dev/null 2>&1; then
    exec uv run --script "$script" "$@"
fi
echo "Install PyYAML for Python 3.9+ or install uv to run the evals." >&2
exit 2
