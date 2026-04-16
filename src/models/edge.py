"""Edge model representing a connection between two nodes.

The edge stores identifiers of the source and destination nodes. Additional
metadata such as bandwidth or protocol can be added later.
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class Edge(BaseModel):
    source: str = Field(..., description="Hostname of the source node")
    destination: str = Field(..., description="Hostname of the destination node")
    bandwidth_mbps: float | None = Field(None, description="Optional bandwidth in Mbps")

