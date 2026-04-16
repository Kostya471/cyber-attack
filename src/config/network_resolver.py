"""Network resolution utility for scenario configs.

Handles resolution of network topology from various configuration formats:
- Embedded network dict with nodes/edges
- Network path reference
- Default network flag
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any


class ConfigurationError(Exception):
    """Raised when configuration is invalid or missing required data."""
    pass


def resolve_network(config: dict[str, Any], default_network_path: str | None = None) -> dict[str, Any]:
    """Resolve network topology from scenario config.

    Args:
        config: Scenario configuration dict that may contain network info
        default_network_path: Path to default network config (optional)

    Returns:
        Network data dict with 'nodes' and 'edges'

    Raises:
        ConfigurationError: If no network topology can be found
    """
    # Check for embedded network dict
    if "network" in config:
        network_value = config["network"]

        # Case: embedded network dict with nodes/edges
        if isinstance(network_value, dict):
            if "nodes" in network_value or "edges" in network_value:
                return network_value

        # Case: network path reference (string)
        if isinstance(network_value, str):
            network_file_path = _resolve_path(network_value, config)
            return _load_network_file(network_file_path)

    # Check for default_network: true flag
    if config.get("default_network", False):
        if default_network_path is None:
            default_network_path = os.path.join(
                os.path.dirname(__file__), "..", "..", "configs", "network", "techno_stroy_full.json"
            )
        return _load_network_file(default_network_path)

    # Check for nodes/edges at root level (like techno_stroy_full.json)
    if "nodes" in config and "edges" in config:
        return {"nodes": config["nodes"], "edges": config["edges"]}

    # No network found
    raise ConfigurationError(
        "Scenario does not contain network topology and no default network specified. "
        "Add 'network' with embedded topology, 'network' with path reference, "
        "'default_network: true', or include 'nodes' and 'edges' at root level."
    )


def _resolve_path(network_path: str, config: dict[str, Any]) -> str:
    """Resolve a network path reference.

    Args:
        network_path: Path string (absolute or relative)
        config: Config dict to resolve relative paths against

    Returns:
        Absolute path to network file
    """
    if os.path.isabs(network_path):
        return network_path

    # Resolve relative to config file location if available
    if "_source" in config:
        source_dir = os.path.dirname(config["_source"])
        return os.path.join(source_dir, network_path)

    # Resolve relative to current working directory
    return network_path


def _load_network_file(network_path: str) -> dict[str, Any]:
    """Load network data from JSON file.

    Args:
        network_path: Path to network JSON file

    Returns:
        Network data dict

    Raises:
        ConfigurationError: If file cannot be loaded
    """
    try:
        # Convert to Path for proper resolution
        path = Path(network_path).resolve()
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise ConfigurationError(f"Network config file not found: {path}")
    except json.JSONDecodeError as e:
        raise ConfigurationError(f"Invalid JSON in network config file {path}: {e}")
