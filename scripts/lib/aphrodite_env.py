"""Aphrodite path resolution for Python scripts.

Import from any script under Aphrodite/scripts/ instead of hardcoding
hardcoded absolute config paths. The root is derived from this file's location,
so the whole config stays movable. Set APHRODITE_ROOT to override it.
"""

import os
from pathlib import Path


def root() -> Path:
    return Path(os.environ.get("APHRODITE_ROOT", Path(__file__).resolve().parent.parent.parent))


def config_file() -> Path:
    return root() / "config.json"


def user_dir() -> Path:
    return root() / "config-impulse"


def schemes_dir() -> Path:
    return user_dir() / "schemes"
