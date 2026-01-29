"""Tests for aipkg models"""

import pytest
from pathlib import Path
from aipkg.models import (
    AgentFile,
    AgentDefinition,
    IDEConfig,
    RepositoryConfig,
    AipkgConfig,
    InstalledAgent,
    AipkgState
)


class TestAgentFile:
    def test_agent_file_creation(self):
        agent_file = AgentFile(
            source_path="agents/test/rules.md",
            dest_path="~/.cascade/rules/test.md",
            ide="vscode",
            description="Test rules"
        )
        assert agent_file.source_path == "agents/test/rules.md"
        assert agent_file.dest_path == "~/.cascade/rules/test.md"
        assert agent_file.ide == "vscode"
        assert agent_file.description == "Test rules"
    
    def test_agent_file_without_ide(self):
        agent_file = AgentFile(
            source_path="agents/test/rules.md",
            dest_path="~/.cascade/rules/test.md"
        )
        assert agent_file.ide is None


class TestAgentDefinition:
    def test_agent_definition_creation(self):
        files = [
            AgentFile(
                source_path="agents/test/rules.md",
                dest_path="~/.cascade/rules/test.md",
                ide="vscode"
            )
        ]
        agent = AgentDefinition(
            name="test_agent",
            description="Test agent",
            version="1.0.0",
            files=files
        )
        assert agent.name == "test_agent"
        assert agent.description == "Test agent"
        assert agent.version == "1.0.0"
        assert len(agent.files) == 1
        assert agent.dependencies == []
        assert agent.ides == []


class TestIDEConfig:
    def test_ide_config_creation(self):
        ide = IDEConfig(
            name="VSCode",
            base_path="~/.vscode",
            file_mappings={"rules": "~/.cascade/rules.md"}
        )
        assert ide.name == "VSCode"
        assert ide.base_path == "~/.vscode"
        assert "rules" in ide.file_mappings
    
    def test_resolve_path(self):
        ide = IDEConfig(
            name="VSCode",
            base_path="~/.vscode",
            file_mappings={"rules": "~/.cascade/rules.md"}
        )
        home = Path.home()
        resolved = ide.resolve_path("rules", home)
        assert resolved == Path.home() / ".cascade" / "rules.md"
    
    def test_resolve_path_invalid_type(self):
        ide = IDEConfig(
            name="VSCode",
            base_path="~/.vscode",
            file_mappings={"rules": "~/.cascade/rules.md"}
        )
        with pytest.raises(ValueError, match="File type 'invalid' not configured"):
            ide.resolve_path("invalid", Path.home())


class TestRepositoryConfig:
    def test_repository_config_creation(self):
        repo = RepositoryConfig(
            name="test-repo",
            url="https://github.com/test/repo.git",
            branch="main"
        )
        assert repo.name == "test-repo"
        assert repo.url == "https://github.com/test/repo.git"
        assert repo.branch == "main"
        assert repo.config_path == "aipkg.yaml"


class TestAipkgConfig:
    def test_aipkg_config_creation(self):
        ide = IDEConfig(
            name="VSCode",
            base_path="~/.vscode",
            file_mappings={}
        )
        agent = AgentDefinition(
            name="test",
            description="Test",
            files=[]
        )
        config = AipkgConfig(
            version="1.0",
            ides={"vscode": ide},
            agents={"test": agent}
        )
        assert config.version == "1.0"
        assert "vscode" in config.ides
        assert "test" in config.agents


class TestInstalledAgent:
    def test_installed_agent_creation(self):
        agent = InstalledAgent(
            name="test_agent",
            version="1.0.0",
            repository="test-repo",
            installed_files={"vscode": ["/path/to/file.md"]},
            activated_at="2024-01-01T00:00:00"
        )
        assert agent.name == "test_agent"
        assert agent.version == "1.0.0"
        assert agent.repository == "test-repo"
        assert "vscode" in agent.installed_files
        assert len(agent.installed_files["vscode"]) == 1


class TestAipkgState:
    def test_aipkg_state_creation(self):
        state = AipkgState()
        assert state.repositories == {}
        assert state.installed_agents == {}
        assert state.file_ownership == {}
    
    def test_aipkg_state_with_data(self):
        repo = RepositoryConfig(
            name="test",
            url="https://github.com/test/repo.git"
        )
        agent = InstalledAgent(
            name="test",
            version="1.0.0",
            repository="test",
            activated_at="2024-01-01T00:00:00"
        )
        state = AipkgState(
            repositories={"test": repo},
            installed_agents={"test": agent},
            file_ownership={"/path/to/file": "test"}
        )
        assert "test" in state.repositories
        assert "test" in state.installed_agents
        assert "/path/to/file" in state.file_ownership
