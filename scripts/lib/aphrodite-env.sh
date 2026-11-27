#!/usr/bin/env bash
# Aphrodite path resolution for shell scripts.
#
# Source this file from any script under Aphrodite/scripts/ instead of
# hardcoding absolute config paths or a fixed shell config name.
# The root is derived from this file's location, so the whole config stays
# movable. Set APHRODITE_ROOT in the environment to override it.

APHRODITE_ROOT="${APHRODITE_ROOT:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"
APHRODITE_CONFIG_FILE="$APHRODITE_ROOT/config.json"
APHRODITE_USER_DIR="$APHRODITE_ROOT/config-impulse"
APHRODITE_SCRIPTS_DIR="$APHRODITE_ROOT/scripts"

export APHRODITE_ROOT APHRODITE_CONFIG_FILE APHRODITE_USER_DIR APHRODITE_SCRIPTS_DIR
