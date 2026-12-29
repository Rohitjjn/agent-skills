#!/bin/sh
# Wrapper for cli/install.py. Works on Linux, macOS and Android (Termux). Windows: python cli\install.py
set -eu
DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PY=${PYTHON:-python3}
command -v "$PY" >/dev/null 2>&1 || PY=python
command -v "$PY" >/dev/null 2>&1 || { echo "Python 3.9 or newer is required." >&2; exit 1; }
exec "$PY" "$DIR/cli/install.py" "$@"
