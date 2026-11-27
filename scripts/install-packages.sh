#!/usr/bin/env bash
# Install the AUR/system packages this shell needs.
# Packages cannot be vendored into the config, so their exact list is kept in
# packages.txt at the Aphrodite root and installed from there.
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PKGS="$ROOT/packages.txt"

if ! command -v paru >/dev/null 2>&1; then
    echo "paru is required to install the AUR packages listed in $PKGS" >&2
    exit 1
fi

exec paru -S --needed - < "$PKGS"
