"""Utility to validate a network configuration JSON file.

The function reads a JSON document and validates it against the ``NetworkConfig``
Pydantic model defined in ``src/validation/schemas.py``. It raises a
``pydantic.ValidationError`` if the data does not conform to the schema.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .schemas import NetworkConfig


def validate_config_file(path: str | Path) -> NetworkConfig:
    """Load and validate a network configuration file.

    Parameters
    ----------
    path: str or Path
        Path to the JSON configuration file.

    Returns
    -------
    NetworkConfig
        The validated configuration model.
    """
    with open(path, "r", encoding="utf-8") as f:
        data: Any = json.load(f)
    return NetworkConfig.parse_obj(data)

