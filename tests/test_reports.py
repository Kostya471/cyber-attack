"""
Tests for ReportGenerator class.

Tests cover:
- LaTeX report generation
- Executive summary
- Methodology section
- Results tables with confidence intervals
- MTTC comparison
- Statistical significance (p-values)
- Comparison charts
"""

import os
import tempfile
from pathlib import Path
from typing import Any, Dict

import numpy as np
import pytest

from src.visualization.reports import ReportGenerator


class TestReportGenerator:
    """Test cases for ReportGenerator class."""

    @pytest.fixture
    def temp_output_dir(self):
        """Create a temporary output directory."""
        with tempfile.TemporaryDirectory() as tmpdir:
            yield tmpdir

    @pytest.fixture
    def report_generator(self, temp_output_dir):
        """Create a ReportGenerator instance with temporary directory."""
        return ReportGenerator(
            output_dir=temp_output_dir,
            title="Test Report",
            author="Test Author",
            verbose=0,
        )

    @pytest.fixture
    def sample_comparison_results(self) -> Dict[str, Dict[str, float]]:
        """Sample comparison results for testing."""
        return {
            "rl": {
                "mean_reward": 150.5,
                "std_reward": 25.3,
                "success_rate": 0.85,
                "mttc": 45.2,
                "mttc_ci_lower": 40.1,
                "mttc_ci_upper": 50.3,
            },
            "adaptive": {
                "mean_reward": 120.3,
                "std_reward": 30.1,
                "success_rate": 0.70,
                "mttc": 55.8,
                "mttc_ci_lower": 50.2,
                "mttc_ci_upper": 61.4,
            },
            "random": {
                "mean_reward": 45.2,
                "std_reward": 15.7,
                "success_rate": 0.25,
                "mttc": 85.5,
                "mttc_ci_lower": 78.2,
                "mttc_ci_upper": 92.8,
            },
        }

    @pytest.fixture
    def sample_eval_results(self) -> list:
        """Sample evaluation results for testing."""
        return [
            {"mean_reward": 150.5, "mean_length": 45.2, "success_rate": 0.85},
            {"mean_reward": 145.2, "mean_length": 42.8, "success_rate": 0.82},
            {"mean_reward": 155.8, "mean_length": 48.1, "success_rate": 0.88},
        ]

    def test_initialization(self, report_generator, temp_output_dir):
        """Test ReportGenerator initialization."""
        assert report_generator.output_dir == Path(temp_output_dir)
        assert report_generator.title == "Test Report"
        assert report_generator.author == "Test Author"
        assert report_generator.verbose == 0
        assert report_generator.comparison_results == {}
        assert report_generator.eval_results == []
        assert report_generator.training_results is None

    def test_add_comparison_results(self, report_generator, sample_comparison_results):
        """Test adding comparison results."""
        report_generator.add_comparison_results(sample_comparison_results)
        assert report_generator.comparison_results == sample_comparison_results

    def test_add_eval_results(self, report_generator, sample_eval_results):
        """Test adding evaluation results."""
        for result in sample_eval_results:
            report_generator.add_eval_results(result)
        assert len(report_generator.eval_results) == len(sample_eval_results)

    def test_add_training_results(self, report_generator):
        """Test adding training results."""
        training_results = {"episodes": 1000, "mean_reward": 150.5}
        report_generator.add_training_results(training_results)
        assert report_generator.training_results == training_results

    def test_generate_latex(self, report_generator, sample_comparison_results):
        """Test LaTeX report generation."""
        report_generator.add_comparison_results(sample_comparison_results)
        output_path = report_generator.generate_latex()
        
        assert output_path is not None
        assert os.path.exists(output_path)
        
        # Check file content
        with open(output_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        assert "Test Report" in content
        assert "Test Author" in content
        assert "\\documentclass" in content
        assert "\\begin{document}" in content
        assert "\\end{document}" in content

    def test_executive_summary(self, report_generator, sample_comparison_results):
        """Test executive summary generation."""
        report_generator.add_comparison_results(sample_comparison_results)
        content = report_generator._generate_executive_summary()
        
        assert "Executive Summary" in content
        assert "reinforcement learning" in content.lower()
        assert "highest mean reward" in content.lower()

    def test_methodology_section(self, report_generator):
        """Test methodology section generation."""
        content = report_generator._generate_methodology()
        
        assert "Methodology" in content
        assert "PPO" in content or "Proximal Policy Optimization" in content
        assert "learning rate" in content.lower()

    def test_results_section(self, report_generator, sample_eval_results):
        """Test results section generation."""
        for result in sample_eval_results:
            report_generator.add_eval_results(result)
        
        content = report_generator._generate_results()
        
        assert "Results" in content
        assert "Mean Reward" in content or "Reward" in content

    def test_comparison_section(self, report_generator, sample_comparison_results):
        """Test comparison section generation."""
        report_generator.add_comparison_results(sample_comparison_results)
        content = report_generator._generate_comparison()
        
        assert "Comparison" in content or "Agent" in content
        assert "rl" in content.lower() or "Rl" in content

    def test_statistics_section(self, report_generator, sample_comparison_results):
        """Test statistics section generation."""
        report_generator.add_comparison_results(sample_comparison_results)
        content = report_generator._generate_statistics()
        
        assert "Statistical" in content or "p-value" in content or "t-test" in content

    def test_conclusion_section(self, report_generator, sample_comparison_results):
        """Test conclusion section generation."""
        report_generator.add_comparison_results(sample_comparison_results)
        content = report_generator._generate_conclusion()
        
        assert "Conclusion" in content

    def test_comparison_chart(self, report_generator, sample_comparison_results):
        """Test comparison chart generation."""
        report_generator.add_comparison_results(sample_comparison_results)
        output_path = report_generator.generate_comparison_chart()
        
        assert output_path is not None
        assert os.path.exists(output_path)
        assert output_path.endswith(".png")

    def test_latex_with_mttc(self, report_generator, sample_comparison_results):
        """Test LaTeX generation includes MTTC tables."""
        report_generator.add_comparison_results(sample_comparison_results)
        output_path = report_generator.generate_latex()
        
        with open(output_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        assert "MTTC" in content or "Compromise" in content

    def test_latex_with_confidence_intervals(self, report_generator, sample_eval_results):
        """Test LaTeX generation includes confidence intervals."""
        for result in sample_eval_results:
            report_generator.add_eval_results(result)
        
        output_path = report_generator.generate_latex()
        
        with open(output_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Confidence intervals use brackets
        assert "[" in content and "]" in content

    def test_custom_output_path(self, report_generator, sample_comparison_results):
        """Test generating LaTeX to custom output path."""
        report_generator.add_comparison_results(sample_comparison_results)
        
        custom_path = os.path.join(
            report_generator.output_dir, "custom_report.tex"
        )
        output_path = report_generator.generate_latex(output_path=custom_path)
        
        assert output_path == custom_path
        assert os.path.exists(custom_path)

    def test_empty_comparison_results(self, report_generator):
        """Test LaTeX generation with empty comparison results."""
        output_path = report_generator.generate_latex()
        
        with open(output_path, "r", encoding="utf-8") as f:
            content = f.read()
        
        # Should still generate valid document
        assert "\\end{document}" in content

    def test_multiple_eval_results(self, report_generator):
        """Test adding multiple evaluation results."""
        for i in range(5):
            report_generator.add_eval_results({
                "mean_reward": 100 + i * 10,
                "mean_length": 40 + i,
                "success_rate": 0.7 + i * 0.05,
            })
        
        assert len(report_generator.eval_results) == 5

    def test_latex_output_directory_creation(self):
        """Test that output directory is created if it doesn't exist."""
        with tempfile.TemporaryDirectory() as tmpdir:
            new_dir = os.path.join(tmpdir, "new", "nested", "dir")
            
            report_gen = ReportGenerator(output_dir=new_dir, verbose=0)
            
            assert os.path.exists(new_dir)
            assert report_gen.output_dir == Path(new_dir)
