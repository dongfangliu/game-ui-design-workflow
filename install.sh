#!/bin/sh

set -eu

SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

if command -v python3 >/dev/null 2>&1; then
  exec python3 "$SCRIPT_DIR/scripts/install_skills.py" "$@"
elif command -v python >/dev/null 2>&1; then
  exec python "$SCRIPT_DIR/scripts/install_skills.py" "$@"
else
  printf 'ERROR: python3 or python is required to run install.sh\n' >&2
  exit 2
fi
