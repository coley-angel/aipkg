"""Integration tests for aipkg CLI"""

import pytest
import tempfile
import yaml
from pathlib import Path
from click.testing import CliRunner
from aipkg.cli import cli
from aipkg.config import ConfigManager


class TestIntegration:
    @pytest.fixture
    def temp_home(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)
    
    @pytest.fixture
    def temp_repo(self, temp_home):
        """Create a temporary test repository"""
        import subprocess
        
        repo_dir = temp_home / "test-repo"
        repo_dir.mkdir()
        
        # Initialize as git repository
        subprocess.run(['git', 'init'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'config', 'user.email', 'test@example.com'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'config', 'user.name', 'Test User'], cwd=repo_dir, check=True, capture_output=True)
        
        # Create aipkg.yaml
        config = {
            "version": "1.0",
            "ides": {
                "vscode": {
                    "name": "VSCode",
                    "base_path": "~/.vscode",
                    "file_mappings": {}
                }
            },
            "agents": {
                "test_agent": {
                    "name": "test_agent",
                    "description": "Test agent for integration testing",
                    "version": "1.0.0",
                    "files": [
                        {
                            "source_path": "agents/test/rules.md",
                            "dest_path": str(temp_home / ".cascade" / "rules" / "test.md"),
                            "ide": "vscode",
                            "description": "Test rules"
                        }
                    ]
                }
            }
        }
        
        config_file = repo_dir / "aipkg.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config, f)
        
        # Create agent files
        agent_dir = repo_dir / "agents" / "test"
        agent_dir.mkdir(parents=True)
        
        rules_file = agent_dir / "rules.md"
        rules_file.write_text("# Test Rules\n\nThis is a test.")
        
        # Commit files
        subprocess.run(['git', 'add', '.'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'commit', '-m', 'Initial commit'], cwd=repo_dir, check=True, capture_output=True)
        
        # Rename branch to main (git init creates master by default)
        subprocess.run(['git', 'branch', '-M', 'main'], cwd=repo_dir, check=True, capture_output=True)
        
        return repo_dir
    
    @pytest.fixture
    def runner(self, temp_home, monkeypatch):
        """Create CLI runner with temporary config directory"""
        config_dir = temp_home / ".aipkg"
        monkeypatch.setenv("HOME", str(temp_home))
        return CliRunner()
    
    def test_full_workflow(self, runner, temp_repo, temp_home):
        """Test complete workflow: add repo, list agents, activate, deactivate"""
        
        # Add repository
        result = runner.invoke(cli, ['add-repo', 'test', f'file://{temp_repo}'])
        assert result.exit_code == 0
        assert "added successfully" in result.output
        
        # List repositories
        result = runner.invoke(cli, ['list-repos'])
        assert result.exit_code == 0
        assert "test" in result.output
        
        # List agents
        result = runner.invoke(cli, ['list-agents'])
        assert result.exit_code == 0
        assert "test_agent" in result.output
        
        # Check status (should be empty)
        result = runner.invoke(cli, ['status'])
        assert result.exit_code == 0
        assert "No agents installed" in result.output
        
        # Activate agent with dry-run
        result = runner.invoke(cli, ['activate', 'test_agent', '--dry-run'])
        assert result.exit_code == 0
        assert "would be installed" in result.output
        
        # Activate agent
        result = runner.invoke(cli, ['activate', 'test_agent'])
        assert result.exit_code == 0
        assert "activated successfully" in result.output
        
        # Check file was created
        test_file = temp_home / ".cascade" / "rules" / "test.md"
        assert test_file.exists()
        assert "Test Rules" in test_file.read_text()
        
        # Check status (should show installed agent)
        result = runner.invoke(cli, ['status'])
        assert result.exit_code == 0
        assert "test_agent" in result.output
        
        # Get agent info
        result = runner.invoke(cli, ['info', 'test_agent'])
        assert result.exit_code == 0
        assert "test_agent" in result.output
        # Check that the file path appears (may have line breaks in rich output)
        assert ".cascade/rules" in result.output or "cascade/rules" in result.output
        
        # Deactivate agent
        result = runner.invoke(cli, ['deactivate', 'test_agent'], input='y\n')
        assert result.exit_code == 0
        
        # Check file was removed
        assert not test_file.exists()
        
        # Check status (should be empty again)
        result = runner.invoke(cli, ['status'])
        assert result.exit_code == 0
        assert "No agents installed" in result.output
    
    def test_conflict_detection(self, runner, temp_repo, temp_home):
        """Test that conflicts are detected"""
        
        # Add repository
        runner.invoke(cli, ['add-repo', 'test', f'file://{temp_repo}'])
        
        # Create a conflicting file
        test_file = temp_home / ".cascade" / "rules" / "test.md"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("Existing content")
        
        # Try to activate (should warn about conflict)
        result = runner.invoke(cli, ['activate', 'test_agent'])
        assert result.exit_code == 0
        assert "conflict" in result.output.lower() or "unmanaged" in result.output.lower()
        
        # Activate with force
        result = runner.invoke(cli, ['activate', 'test_agent', '--force'])
        assert result.exit_code == 0
        assert "activated successfully" in result.output
        
        # Check file was overwritten
        assert test_file.exists()
        assert "Test Rules" in test_file.read_text()
    
    def test_keep_files_on_deactivate(self, runner, temp_repo, temp_home):
        """Test deactivating while keeping files"""
        
        # Add repository and activate agent
        runner.invoke(cli, ['add-repo', 'test', f'file://{temp_repo}'])
        runner.invoke(cli, ['activate', 'test_agent'])
        
        test_file = temp_home / ".cascade" / "rules" / "test.md"
        assert test_file.exists()
        
        # Deactivate with keep-files
        result = runner.invoke(cli, ['deactivate', 'test_agent', '--keep-files'], input='y\n')
        assert result.exit_code == 0
        
        # File should still exist
        assert test_file.exists()
        
        # But agent should not be tracked
        result = runner.invoke(cli, ['status'])
        assert "No agents installed" in result.output
