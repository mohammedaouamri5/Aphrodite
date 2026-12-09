#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/aphrodite-env.sh
source "$SCRIPT_DIR/lib/aphrodite-env.sh"

exec python3 "$SCRIPT_DIR/widgetctl.py" --root "$APHRODITE_ROOT" "$@"
