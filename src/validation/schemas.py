"""Configuration schema for network definition.

Provides a Pydantic model that validates the JSON configuration used by the
simulation engine. The schema mirrors the example described in the proposal.
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, field_validator

from ..models.node import Node
from ..models.edge import Edge


class NetworkConfig(BaseModel):
    nodes: List[Node]
    edges: List[Edge]

    @field_validator("edges", mode="before")
    @classmethod
    def validate_edges(cls, edges, info):
        node_names = {n.hostname for n in info.data.get("nodes", [])}
        for e in edges:
            if e.source not in node_names or e.destination not in node_names:
                raise ValueError(f"Edge references unknown node: {e.source}->{e.destination}")
        return edges

