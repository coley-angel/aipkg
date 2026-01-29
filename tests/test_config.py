"""Tests for configuration management"""

import pytest
import json
import tempfile
from pathlib import Path
from aipkg.config import ConfigManager
from aipkg.models import RepositoryConfig, InstalledAgent


class TestConfigManager:
    @pytest.fixture
    def temp_config_dir(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)
    
    @pytest.fixture
    def config_manager(self, temp_config_dir):
        return ConfigManager(temp_config_dir)
    
    def test_config_manager_initialization(self, config_manager, temp_config_dir):
        assert config_manager.config_dir == temp_config_dir
        assert config_manager.config_dir.exists()
        assert config_manager.cache_dir.exists()
        assert config_manager.state_file == temp_config_dir / "state.json"
    
    def test_load_state_empty(self, config_manager):
        state = config_manager.load_state()
        assert state.repositories == {}
        assert state.installed_agents == {}
        assert state.file_ownership == {}
    
    def test_save_and_load_state(self, config_manager):
        from aipkg.models import AipkgState
        
        state = AipkgState()
        state.repositories["test"] = RepositoryConfig(
            name="test",
            url="https://github.com/test/repo.git"
        )
        
        config_manager.save_state(state)
        loaded_state = config_manager.load_state()
        
        assert "test" in loaded_state.repositories
        assert loaded_state.repositories["test"].url == "https://github.com/test/repo.git"
    
    def test_add_repository(self, config_manager):
        config_manager.add_repository("test-repo", "https://github.com/test/repo.git", "main")
        
        state = config_manager.load_state()
        assert "test-repo" in state.repositories
        assert state.repositories["test-repo"].url == "https://github.com/test/repo.git"
        assert state.repositories["test-repo"].branch == "main"
    
    def test_remove_repository(self, config_manager):
        config_manager.add_repository("test-repo", "https://github.com/test/repo.git")
        config_manager.remove_repository("test-repo")
        
        state = config_manager.load_state()
        assert "test-repo" not in state.repositories
    
    def test_track_installed_agent(self, config_manager):
        installed_files = {
            "vscode": ["/path/to/file1.md", "/path/to/file2.md"]
        }
        
        config_manager.track_installed_agent(
            agent_name="test_agent",
            version="1.0.0",
            repository="test-repo",
            installed_files=installed_files
        )
        
        state = config_manager.load_state()
        assert "test_agent" in state.installed_agents
        assert state.installed_agents["test_agent"].version == "1.0.0"
        assert state.installed_agents["test_agent"].repository == "test-repo"
        assert "/path/to/file1.md" in state.file_ownership
        assert state.file_ownership["/path/to/file1.md"] == "test_agent"
    
    def test_untrack_agent(self, config_manager):
        installed_files = {
            "vscode": ["/path/to/file.md"]
        }
        
        config_manager.track_installed_agent(
            agent_name="test_agent",
            version="1.0.0",
            repository="test-repo",
            installed_files=installed_files
        )
        
        agent = config_manager.untrack_agent("test_agent")
        
        assert agent is not None
        assert agent.name == "test_agent"
        
        state = config_manager.load_state()
        assert "test_agent" not in state.installed_agents
        assert "/path/to/file.md" not in state.file_ownership
    
    def test_untrack_nonexistent_agent(self, config_manager):
        result = config_manager.untrack_agent("nonexistent")
        assert result is None
    
    def test_is_file_owned(self, config_manager):
        installed_files = {
            "vscode": ["/path/to/file.md"]
        }
        
        config_manager.track_installed_agent(
            agent_name="test_agent",
            version="1.0.0",
            repository="test-repo",
            installed_files=installed_files
        )
        
        owner = config_manager.is_file_owned("/path/to/file.md")
        assert owner == "test_agent"
        
        no_owner = config_manager.is_file_owned("/path/to/other.md")
        assert no_owner is None
    
    def test_get_installed_agents(self, config_manager):
        installed_files = {"vscode": ["/path/to/file.md"]}
        
        config_manager.track_installed_agent(
            agent_name="agent1",
            version="1.0.0",
            repository="repo1",
            installed_files=installed_files
        )
        
        config_manager.track_installed_agent(
            agent_name="agent2",
            version="2.0.0",
            repository="repo2",
            installed_files=installed_files
        )
        
        agents = config_manager.get_installed_agents()
        assert len(agents) == 2
        assert "agent1" in agents
        assert "agent2" in agents
    
    def test_get_repository_cache_path(self, config_manager):
        cache_path = config_manager.get_repository_cache_path("test-repo")
        assert cache_path == config_manager.cache_dir / "test-repo"
