"""Node model representing an infrastructure component.

The model follows the requirements from `specs/node-models/spec.md` and the
design document. It uses Pydantic for validation and strict typing.
"""

from __future__ import annotations

from typing import List

from pydantic import BaseModel, Field, field_validator, ConfigDict


class Vulnerability(BaseModel):
    """Simple representation of a vulnerability.

    Attributes
    ----------
    cve_id: str
        Identifier of the vulnerability (e.g., "CVE-2023-1234").
    cvss_score: float
        CVSS base score (0.0 – 10.0).
    patched: bool
        Whether the vulnerability has been patched.
    """

    model_config = ConfigDict(validate_assignment=True)

    cve_id: str = Field(..., description="CVE identifier")
    cvss_score: float = Field(..., ge=0.0, le=10.0, description="CVSS base score")
    patched: bool = Field(False, description="Patch status")


class Node(BaseModel):
    """Pydantic model for a network node.

    Required fields are defined in the specification. Validation errors are
    raised automatically by Pydantic when constraints are violated.
    """

    model_config = ConfigDict(validate_assignment=True)

    hostname: str = Field(..., description="Unique hostname of the node")
    ip_address: str = Field(..., description="IPv4 address in dotted notation")
    operating_system: str = Field(..., description="Operating system name")
    vulnerabilities: List[Vulnerability] = Field(default_factory=list)
    security_controls: List[str] = Field(default_factory=list)

    @field_validator("operating_system")
    @classmethod
    def validate_os(cls, v: str) -> str:
        allowed = {"Windows", "Linux", "macOS"}
        if v not in allowed:
            raise ValueError(f"Unsupported operating system: {v}")
        return v

