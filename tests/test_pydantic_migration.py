"""Tests for Pydantic v2 migration.

These tests verify that all models have been properly migrated to Pydantic v2
and that there are no deprecation warnings.
"""

import warnings
import pytest
from pydantic import ValidationError

from src.models.node import Node, Vulnerability
from src.models.network import Network
from src.models.edge import Edge


class TestPydanticV2Migration:
    """Test suite for Pydantic v2 migration verification."""

    def test_node_model_creation(self):
        """Test that Node model can be created without deprecation warnings."""
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            node = Node(
                hostname="test-server",
                ip_address="192.168.1.10",
                operating_system="Linux"
            )
            # Should have no deprecation warnings
            deprecation_warnings = [
                warning for warning in w
                if "deprecat" in str(warning.message).lower()
            ]
            assert len(deprecation_warnings) == 0, (
                f"Found deprecation warnings: {deprecation_warnings}"
            )
            assert node.hostname == "test-server"
            assert node.operating_system == "Linux"

    def test_node_model_validation(self):
        """Test that Node model validates correctly."""
        with pytest.raises(ValidationError) as exc_info:
            Node(
                hostname="test",
                ip_address="invalid-ip",
                operating_system="FreeBSD"  # Not in allowed list
            )
        errors = exc_info.value.errors()
        assert len(errors) > 0

    def test_vulnerability_model(self):
        """Test Vulnerability model with Pydantic v2."""
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            vuln = Vulnerability(
                cve_id="CVE-2023-1234",
                cvss_score=7.5,
                patched=False
            )
            deprecation_warnings = [
                warning for warning in w
                if "deprecat" in str(warning.message).lower()
            ]
            assert len(deprecation_warnings) == 0
            assert vuln.cve_id == "CVE-2023-1234"
            assert vuln.cvss_score == 7.5

    def test_vulnerability_cvss_bounds(self):
        """Test that CVSS score is bounded correctly."""
        with pytest.raises(ValidationError):
            Vulnerability(
                cve_id="CVE-2023-1234",
                cvss_score=11.0,  # Above max
                patched=False
            )

        with pytest.raises(ValidationError):
            Vulnerability(
                cve_id="CVE-2023-1234",
                cvss_score=-1.0,  # Below min
                patched=False
            )

    def test_network_model_creation(self):
        """Test Network model creation without deprecation warnings."""
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            node1 = Node(
                hostname="server1",
                ip_address="192.168.1.1",
                operating_system="Linux"
            )
            node2 = Node(
                hostname="server2",
                ip_address="192.168.1.2",
                operating_system="Windows"
            )
            edge = Edge(
                source="server1",
                destination="server2"
            )
            network = Network(nodes=[node1, node2], edges=[edge])

            deprecation_warnings = [
                warning for warning in w
                if "deprecat" in str(warning.message).lower()
            ]
            assert len(deprecation_warnings) == 0
            assert len(network.nodes) == 2
            assert len(network.edges) == 1

    def test_network_get_node(self):
        """Test Network.get_node method."""
        node = Node(
            hostname="test-node",
            ip_address="10.0.0.1",
            operating_system="macOS"
        )
        network = Network(nodes=[node], edges=[])

        found = network.get_node("test-node")
        assert found is not None
        assert found.hostname == "test-node"

        not_found = network.get_node("nonexistent")
        assert not_found is None

    def test_model_serialization(self):
        """Test model serialization to JSON."""
        node = Node(
            hostname="web-server",
            ip_address="172.16.0.10",
            operating_system="Linux",
            vulnerabilities=[
                Vulnerability(cve_id="CVE-2023-0001", cvss_score=9.8)
            ]
        )
        json_str = node.model_dump_json()
        assert "web-server" in json_str
        assert "CVE-2023-0001" in json_str

    def test_model_deserialization(self):
        """Test model deserialization from JSON."""
        json_str = '''
        {
            "hostname": "db-server",
            "ip_address": "192.168.100.5",
            "operating_system": "Windows",
            "vulnerabilities": [],
            "security_controls": ["firewall", "antivirus"]
        }
        '''
        node = Node.model_validate_json(json_str)
        assert node.hostname == "db-server"
        assert node.operating_system == "Windows"
        assert len(node.security_controls) == 2

    def test_validate_assignment(self):
        """Test that validate_assignment works correctly."""
        node = Node(
            hostname="test",
            ip_address="10.0.0.1",
            operating_system="Linux"
        )
        # This should work without raising an error
        node.hostname = "updated-test"
        assert node.hostname == "updated-test"

    def test_field_validator_on_node(self):
        """Test that field validators work correctly."""
        # Valid OS should work
        node = Node(
            hostname="test",
            ip_address="10.0.0.1",
            operating_system="Linux"
        )
        assert node.operating_system == "Linux"

        # Invalid OS should raise ValidationError
        with pytest.raises(ValidationError):
            Node(
                hostname="test",
                ip_address="10.0.0.1",
                operating_system="Ubuntu"  # Not in allowed list
            )
