"""Basic unit tests for the data models and core calculation utilities.

These tests verify that the Pydantic models enforce validation rules and that
the probabilistic utilities produce values within the expected range.
"""

from __future__ import annotations

import pytest

from src.models.node import Node, Vulnerability
from src.models.edge import Edge
from src.models.network import Network
from src.models.attacker_profile import AttackerProfile, SkillLevel
from src.simulator.exploitation_probability import ExploitationProbabilityCalculator
from src.simulator.detection_model import MultiLayerDetectionModel


def test_node_creation_valid():
    node = Node(
        hostname="host1",
        ip_address="192.168.1.10",
        operating_system="Linux",
        vulnerabilities=[Vulnerability(cve_id="CVE-2023-0001", cvss_score=7.5)],
    )
    assert node.hostname == "host1"
    assert node.operating_system == "Linux"


def test_node_invalid_os():
    with pytest.raises(ValueError):
        Node(
            hostname="host2",
            ip_address="10.0.0.5",
            operating_system="Solaris",
        )


def test_network_edge_validation():
    n1 = Node(hostname="n1", ip_address="10.0.0.1", operating_system="Windows")
    n2 = Node(hostname="n2", ip_address="10.0.0.2", operating_system="Linux")
    edge = Edge(source="n1", destination="n2")
    net = Network(nodes=[n1, n2], edges=[edge])
    assert net.get_node("n1") is n1


def test_attacker_profile():
    profile = AttackerProfile(skill=SkillLevel.HIGH, resources=["exploit-kit"], target_preferences=["n1"])
    assert profile.skill == SkillLevel.HIGH


def test_exploitation_probability_range():
    calc = ExploitationProbabilityCalculator()
    prob = calc.calculate(cvss=0.9, exploit_availability=1.0, attacker_skill=0.8, patch_status=1.0, hardening=0.0)
    assert 0.0 <= prob <= 1.0


def test_detection_model_combination():
    model = MultiLayerDetectionModel()
    probs = {"signature": 1.0, "behavioral": 0.5, "network": 0.0, "siem": 0.0, "human": 0.0}
    combined = model.combine(probs)
    assert 0.0 <= combined <= 1.0

