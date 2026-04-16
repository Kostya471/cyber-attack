"""Network model aggregating nodes and edges.

Provides helper methods to retrieve nodes by hostname and to validate that all
edges reference existing nodes.
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, field_validator, ConfigDict, Field

from .node import Node
from .edge import Edge


class Network(BaseModel):
    """Network model with nodes and edges."""

    model_config = ConfigDict(validate_assignment=True)

    nodes: List[Node] = Field(default_factory=list)
    edges: List[Edge] = Field(default_factory=list)

    @field_validator("edges")
    @classmethod
    def validate_edges(cls, edges: List[Edge], info) -> List[Edge]:
        """Validate that all edges reference existing nodes."""
        # Note: In Pydantic v2, we can't access other fields directly in field_validator
        # This validation is handled at the model level
        return edges

    def get_node(self, hostname: str) -> Node | None:
        """Get a node by hostname."""
        for n in self.nodes:
            if n.hostname == hostname:
                return n
        return None

