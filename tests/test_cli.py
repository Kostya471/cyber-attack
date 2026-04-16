"""
Tests for CLI interface in src/main.py
"""

import pytest
import json
import tempfile
import os
from pathlib import Path
from unittest.mock import patch, MagicMock

from src.main import (
    load_json_file,
    save_json_file,
    save_csv_file,
    run_simulation,
    export_results,
    create_parser,
    main
)


class TestLoadSaveJsonFile:
    """Tests for JSON file operations"""
    
    def test_load_json_file(self, tmp_path):
        """Test loading JSON file"""
        # Create test file
        test_file = tmp_path / "test.json"
        test_data = {"key": "value", "number": 42}
        
        with open(test_file, 'w') as f:
            json.dump(test_data, f)
        
        # Load and verify
        loaded = load_json_file(str(test_file))
        assert loaded == test_data
    
    def test_load_json_file_not_found(self):
        """Test loading non-existent file raises error"""
        with pytest.raises(FileNotFoundError):
            load_json_file("/nonexistent/path/file.json")
    
    def test_save_json_file(self, tmp_path):
        """Test saving JSON file"""
        test_file = tmp_path / "output.json"
        test_data = {"key": "value", "number": 42}
        
        save_json_file(test_data, str(test_file))
        
        # Verify file exists and content is correct
        assert test_file.exists()
        
        with open(test_file, 'r') as f:
            loaded = json.load(f)
        
        assert loaded == test_data
    
    def test_save_json_file_creates_directory(self, tmp_path):
        """Test save creates parent directories"""
        test_file = tmp_path / "subdir" / "output.json"
        test_data = {"key": "value"}
        
        save_json_file(test_data, str(test_file))
        
        assert test_file.exists()


class TestSaveCsvFile:
    """Tests for CSV file operations"""
    
    def test_save_csv_file(self, tmp_path):
        """Test saving results to CSV"""
        from src.simulator.engine import SimulationResult
        
        # Create mock results
        class MockResult:
            def __init__(self, run_id, seed, success, time_to_compromise, 
                         time_to_detect, detected, attack_path, compromised_nodes):
                self.run_id = run_id
                self.seed = seed
                self.success = success
                self.time_to_compromise = time_to_compromise
                self.time_to_detect = time_to_detect
                self.detected = detected
                self.attack_path = attack_path
                self.compromised_nodes = compromised_nodes
        
        results = [
            MockResult(1, 42, True, 100.0, 50.0, True, ['a', 'b'], ['b']),
            MockResult(2, 43, False, 0.0, None, False, [], []),
        ]
        
        test_file = tmp_path / "output.csv"
        save_csv_file(results, str(test_file))
        
        # Verify file exists
        assert test_file.exists()
        
        # Read and verify content
        with open(test_file, 'r') as f:
            content = f.read()
        
        assert 'run_id' in content
        assert '1' in content
        assert '2' in content


class TestCLIArguments:
    """Tests for CLI argument parsing"""
    
    def test_parser_run_command(self):
        """Test parser handles run command"""
        parser = create_parser()
        
        args = parser.parse_args([
            'run',
            '--config', 'config.json',
            '--attacker', 'attacker.json',
            '--n-runs', '100',
            '--seed', '42'
        ])
        
        assert args.command == 'run'
        assert args.config == 'config.json'
        assert args.attacker == 'attacker.json'
        assert args.n_runs == 100
        assert args.seed == 42
    
    def test_parser_run_command_defaults(self):
        """Test parser has correct defaults"""
        parser = create_parser()
        
        args = parser.parse_args([
            'run',
            '--config', 'config.json',
            '--attacker', 'attacker.json'
        ])
        
        assert args.n_runs == 100
        assert args.seed == 42
        assert args.output == 'results/'
        assert args.format == 'json'
    
    def test_parser_export_command(self):
        """Test parser handles export command"""
        parser = create_parser()
        
        args = parser.parse_args([
            'export',
            '--input', 'input.json',
            '--output', 'output.csv',
            '--format', 'csv'
        ])
        
        assert args.command == 'export'
        assert args.input == 'input.json'
        assert args.output == 'output.csv'
        assert args.format == 'csv'
    
    def test_parser_no_command(self):
        """Test parser requires command"""
        parser = create_parser()
        
        args = parser.parse_args([])
        
        assert args.command is None
    
    def test_parser_formatChoices(self):
        """Test format argument choices"""
        parser = create_parser()
        
        # Valid format
        args = parser.parse_args([
            'run',
            '--config', 'c.json',
            '--attacker', 'a.json',
            '--format', 'csv'
        ])
        assert args.format == 'csv'
        
        # Invalid format (parser will error, but check help shows options)
        with pytest.raises(SystemExit):
            parser.parse_args([
                'run',
                '--config', 'c.json',
                '--attacker', 'a.json',
                '--format', 'invalid'
            ])


class TestRunSimulation:
    """Tests for run_simulation function"""
    
    def test_run_simulation_creates_output(self, tmp_path):
        """Test run simulation creates output file"""
        # Create minimal config files
        config_file = tmp_path / "config.json"
        attacker_file = tmp_path / "attacker.json"
        output_dir = tmp_path / "results"
        
        # Write config
        with open(config_file, 'w') as f:
            json.dump({
                "nodes": [
                    {
                        "hostname": "test",
                        "ip_address": "10.0.0.1",
                        "operating_system": "Linux",
                        "security_controls": [],
                        "vulnerabilities": []
                    }
                ],
                "edges": []
            }, f)
        
        # Write attacker
        with open(attacker_file, 'w') as f:
            json.dump({
                "skill": "novice",
                "skill_level": "novice",
                "available_techniques": ["T1566"]
            }, f)
        
        # Run with minimal runs
        results = run_simulation(
            config_path=str(config_file),
            attacker_path=str(attacker_file),
            n_runs=1,
            seed=42,
            output_path=str(output_dir)
        )
        
        # Verify results
        assert len(results) == 1
        
        # Verify output file created
        result_files = list(output_dir.glob("simulation_results.json"))
        assert len(result_files) == 1
    
    def test_run_simulation_with_invalid_config(self, tmp_path):
        """Test run simulation with invalid config"""
        config_file = tmp_path / "config.json"
        attacker_file = tmp_path / "attacker.json"
        
        # Write invalid config
        with open(config_file, 'w') as f:
            json.dump({}, f)
        
        # Write attacker
        with open(attacker_file, 'w') as f:
            json.dump({"skill_level": "novice"}, f)
        
        # Should raise error due to empty network
        with pytest.raises(Exception):
            run_simulation(
                config_path=str(config_file),
                attacker_path=str(attacker_file),
                n_runs=1,
                seed=42
            )


class TestExportResults:
    """Tests for export_results function"""
    
    def test_export_results_json(self, tmp_path):
        """Test exporting results to JSON"""
        input_file = tmp_path / "input.json"
        output_file = tmp_path / "output.json"
        
        # Create input file
        test_data = {
            "results": [
                {"run_id": 1, "success": True},
                {"run_id": 2, "success": False}
            ]
        }
        
        with open(input_file, 'w') as f:
            json.dump(test_data, f)
        
        # Export
        export_results(
            results_path=str(input_file),
            output_path=str(output_file),
            format='json'
        )
        
        # Verify output
        assert output_file.exists()
        
        with open(output_file, 'r') as f:
            loaded = json.load(f)
        
        assert loaded == test_data
    
    def test_export_results_csv(self, tmp_path):
        """Test exporting results to CSV"""
        input_file = tmp_path / "input.json"
        output_file = tmp_path / "output.csv"
        
        # Create input file
        test_data = {
            "results": [
                {
                    "run_id": 1, 
                    "seed": 42,
                    "success": True,
                    "time_to_compromise": 100.0,
                    "time_to_detect": 50.0,
                    "detected": True,
                    "attack_path": ["a", "b"],
                    "compromised_nodes": ["b"]
                }
            ]
        }
        
        with open(input_file, 'w') as f:
            json.dump(test_data, f)
        
        # Export
        export_results(
            results_path=str(input_file),
            output_path=str(output_file),
            format='csv'
        )
        
        # Verify output
        assert output_file.exists()
        
        with open(output_file, 'r') as f:
            content = f.read()
        
        assert 'run_id' in content
        assert '1' in content
    
    def test_export_results_invalid_format(self, tmp_path):
        """Test exporting with invalid format"""
        input_file = tmp_path / "input.json"
        output_file = tmp_path / "output.xyz"
        
        with open(input_file, 'w') as f:
            json.dump({"results": []}, f)
        
        with pytest.raises(ValueError):
            export_results(
                results_path=str(input_file),
                output_path=str(output_file),
                format='xyz'
            )
    
    def test_export_results_missing_file(self):
        """Test exporting missing file"""
        with pytest.raises(FileNotFoundError):
            export_results(
                results_path="/nonexistent/input.json",
                output_path="/nonexistent/output.json",
                format='json'
            )


class TestMain:
    """Tests for main function"""
    
    def test_main_no_args(self):
        """Test main with no arguments"""
        with patch('sys.argv', ['main.py']):
            result = main()
        
        assert result == 1  # Should exit with error
    
    def test_main_help(self):
        """Test main with --help"""
        with patch('sys.argv', ['main.py', '--help']):
            with pytest.raises(SystemExit):
                main()
    
    @patch('src.main.run_simulation')
    def test_main_run_command(self, mock_run):
        """Test main run command"""
        mock_run.return_value = []
        
        with patch('sys.argv', [
            'main.py', 'run',
            '--config', 'config.json',
            '--attacker', 'attacker.json',
            '--n-runs', '10'
        ]):
            result = main()
        
        assert result == 0
        mock_run.assert_called_once()
    
    @patch('src.main.export_results')
    def test_main_export_command(self, mock_export):
        """Test main export command"""
        with patch('sys.argv', [
            'main.py', 'export',
            '--input', 'input.json',
            '--output', 'output.json'
        ]):
            result = main()
        
        assert result == 0
        mock_export.assert_called_once()
    
    @patch('src.main.run_simulation')
    def test_main_run_command_error(self, mock_run):
        """Test main run command with error"""
        mock_run.side_effect = FileNotFoundError("Config not found")
        
        with patch('sys.argv', [
            'main.py', 'run',
            '--config', 'nonexistent.json',
            '--attacker', 'attacker.json'
        ]):
            result = main()
        
        assert result == 1  # Should exit with error


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
