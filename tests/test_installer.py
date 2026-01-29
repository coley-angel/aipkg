"""Tests for agent installer"""

import pytest
import tempfile
from pathlib import Path
from unittest.mock import Mock, MagicMock, patch
from aipkg.installer import AgentInstaller
from aipkg.config import ConfigManager
from aipkg.repository import RepositoryManager
from aipkg.models import AgentDefinition, AgentFile, IDEConfig, RepositoryConfig


class TestAgentInstaller:
    @pytest.fixture
    def temp_dirs(self):
        with tempfile.TemporaryDirectory() as config_dir, \
             tempfile.TemporaryDirectory() as home_dir:
            yield Path(config_dir), Path(home_dir)
    
    @pytest.fixture
    def config_manager(self, temp_dirs):
        config_dir, _ = temp_dirs
        return ConfigManager(config_dir)
    
    @pytest.fixture
    def repo_manager(self, temp_dirs):
        config_dir, _ = temp_dirs
        cache_dir = Path(config_dir) / "cache"
        return RepositoryManager(cache_dir)
    
    @pytest.fixture
    def installer(self, config_manager, repo_manager, temp_dirs):
        _, home_dir = temp_dirs
        installer = AgentInstaller(config_manager, repo_manager)
        installer.home_dir = home_dir
        return installer
    
    @pytest.fixture
    def sample_agent(self):
        return AgentDefinition(
            name="test_agent",
            description="Test agent",
            version="1.0.0",
            files=[
                AgentFile(
                    source_path="agents/test/rules.md",
                    dest_path="~/.cascade/rules/test.md",
                    ide="vscode"
                ),
                AgentFile(
                    source_path="agents/test/context.md",
                    dest_path="~/.cascade/context/test.md",
                    ide="vscode"
                )
            ]
        )
    
    @pytest.fixture
    def sample_ide_configs(self):
        return {
            "vscode": IDEConfig(
                name="VSCode",
                base_path="~/.vscode",
                file_mappings={}
            )
        }
    
    def test_check_conflicts_no_conflicts(self, installer, sample_agent, sample_ide_configs):
        conflicts = installer.check_conflicts(sample_agent, sample_ide_configs)
        assert conflicts == []
    
    def test_check_conflicts_with_existing_file(self, installer, sample_agent, sample_ide_configs, temp_dirs):
        _, home_dir = temp_dirs
        
        # Create an existing file
        test_file = home_dir / ".cascade" / "rules" / "test.md"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("existing content")
        
        conflicts = installer.check_conflicts(sample_agent, sample_ide_configs)
        assert len(conflicts) == 1
        assert "unmanaged file" in conflicts[0]
    
    def test_check_conflicts_with_owned_file(self, installer, config_manager, sample_agent, sample_ide_configs, temp_dirs):
        _, home_dir = temp_dirs
        
        # Create and track an existing file
        test_file = home_dir / ".cascade" / "rules" / "test.md"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("existing content")
        
        config_manager.track_installed_agent(
            agent_name="other_agent",
            version="1.0.0",
            repository="test-repo",
            installed_files={"vscode": [str(test_file)]}
        )
        
        conflicts = installer.check_conflicts(sample_agent, sample_ide_configs)
        assert len(conflicts) == 1
        assert "other_agent" in conflicts[0]
    
    @patch('aipkg.installer.console')
    def test_install_agent(self, mock_console, installer, config_manager, repo_manager, sample_agent, sample_ide_configs, temp_dirs):
        _, home_dir = temp_dirs
        
        # Setup repository
        config_manager.add_repository("test-repo", "https://github.com/test/repo.git")
        
        # Mock repository manager to return file content
        repo_manager.get_file_content = Mock(return_value=b"test content")
        
        installed_files = installer.install_agent(
            sample_agent,
            "test-repo",
            sample_ide_configs,
            force=False
        )
        
        # Check files were installed
        assert "vscode" in installed_files
        assert len(installed_files["vscode"]) == 2
        
        # Check files exist
        test_file = home_dir / ".cascade" / "rules" / "test.md"
        assert test_file.exists()
        assert test_file.read_text() == "test content"
        
        # Check state was updated
        state = config_manager.load_state()
        assert "test_agent" in state.installed_agents
        assert str(test_file) in state.file_ownership
    
    @patch('aipkg.installer.console')
    def test_uninstall_agent(self, mock_console, installer, config_manager, temp_dirs):
        _, home_dir = temp_dirs
        
        # Create test files
        test_file1 = home_dir / ".cascade" / "rules" / "test.md"
        test_file1.parent.mkdir(parents=True, exist_ok=True)
        test_file1.write_text("test content")
        
        test_file2 = home_dir / ".cascade" / "context" / "test.md"
        test_file2.parent.mkdir(parents=True, exist_ok=True)
        test_file2.write_text("test content")
        
        # Track agent
        config_manager.track_installed_agent(
            agent_name="test_agent",
            version="1.0.0",
            repository="test-repo",
            installed_files={
                "vscode": [str(test_file1), str(test_file2)]
            }
        )
        
        # Uninstall
        result = installer.uninstall_agent("test_agent", keep_files=False)
        
        assert result is True
        assert not test_file1.exists()
        assert not test_file2.exists()
        
        # Check state
        state = config_manager.load_state()
        assert "test_agent" not in state.installed_agents
    
    @patch('aipkg.installer.console')
    def test_uninstall_agent_keep_files(self, mock_console, installer, config_manager, temp_dirs):
        _, home_dir = temp_dirs
        
        # Create test file
        test_file = home_dir / ".cascade" / "rules" / "test.md"
        test_file.parent.mkdir(parents=True, exist_ok=True)
        test_file.write_text("test content")
        
        # Track agent
        config_manager.track_installed_agent(
            agent_name="test_agent",
            version="1.0.0",
            repository="test-repo",
            installed_files={"vscode": [str(test_file)]}
        )
        
        # Uninstall with keep_files=True
        result = installer.uninstall_agent("test_agent", keep_files=True)
        
        assert result is True
        assert test_file.exists()  # File should still exist
        
        # Check state
        state = config_manager.load_state()
        assert "test_agent" not in state.installed_agents
    
    @patch('aipkg.installer.console')
    def test_uninstall_nonexistent_agent(self, mock_console, installer):
        result = installer.uninstall_agent("nonexistent", keep_files=False)
        assert result is False
