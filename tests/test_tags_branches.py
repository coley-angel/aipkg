"""Tests for tag and branch functionality"""

import pytest
import tempfile
import subprocess
from pathlib import Path
from click.testing import CliRunner
from aipkg.cli import cli
from aipkg.config import ConfigManager
from aipkg.repository import RepositoryManager
from aipkg.models import RepositoryConfig


class TestTagsAndBranches:
    @pytest.fixture
    def temp_home(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            yield Path(tmpdir)
    
    @pytest.fixture
    def config_manager(self, temp_home):
        config_dir = temp_home / ".aipkg"
        return ConfigManager(config_dir)
    
    def test_add_repository_with_branch(self, config_manager):
        config_manager.add_repository("test", "https://github.com/test/repo.git", branch="develop")
        
        state = config_manager.load_state()
        assert "test" in state.repositories
        assert state.repositories["test"].branch == "develop"
        assert state.repositories["test"].tag is None
    
    def test_add_repository_with_tag(self, config_manager):
        config_manager.add_repository("test", "https://github.com/test/repo.git", tag="v1.0.0")
        
        state = config_manager.load_state()
        assert "test" in state.repositories
        assert state.repositories["test"].tag == "v1.0.0"
        assert state.repositories["test"].branch == "main"
    
    def test_repository_config_with_tag(self):
        repo = RepositoryConfig(
            name="test",
            url="https://github.com/test/repo.git",
            branch="main",
            tag="v1.0.0"
        )
        assert repo.tag == "v1.0.0"
        assert repo.branch == "main"
    
    def test_cli_add_repo_with_branch(self, temp_home, monkeypatch):
        monkeypatch.setenv("HOME", str(temp_home))
        runner = CliRunner()
        
        result = runner.invoke(cli, ['add-repo', 'test', 'https://github.com/test/repo.git', '--branch', 'develop'])
        assert result.exit_code == 0
        assert "added successfully" in result.output
        assert "develop" in result.output
    
    def test_cli_add_repo_with_tag(self, temp_home, monkeypatch):
        monkeypatch.setenv("HOME", str(temp_home))
        runner = CliRunner()
        
        result = runner.invoke(cli, ['add-repo', 'test', 'https://github.com/test/repo.git', '--tag', 'v1.0.0'])
        assert result.exit_code == 0
        assert "added successfully" in result.output
        assert "v1.0.0" in result.output
    
    def test_cli_list_repos_shows_tag(self, temp_home, monkeypatch):
        monkeypatch.setenv("HOME", str(temp_home))
        runner = CliRunner()
        
        # Add repo with tag
        runner.invoke(cli, ['add-repo', 'test', 'https://github.com/test/repo.git', '--tag', 'v1.0.0'])
        
        # List repos
        result = runner.invoke(cli, ['list-repos'])
        assert result.exit_code == 0
        assert "test" in result.output
        assert "v1.0.0" in result.output
    
    def test_cli_list_repos_shows_branch(self, temp_home, monkeypatch):
        monkeypatch.setenv("HOME", str(temp_home))
        runner = CliRunner()
        
        # Add repo with branch
        runner.invoke(cli, ['add-repo', 'test', 'https://github.com/test/repo.git', '--branch', 'develop'])
        
        # List repos
        result = runner.invoke(cli, ['list-repos'])
        assert result.exit_code == 0
        assert "test" in result.output
        assert "develop" in result.output
    
    def test_repository_manager_checkout_tag(self, temp_home):
        """Test that repository manager can checkout a specific tag"""
        import yaml
        
        # Create a test git repository with a tag
        repo_dir = temp_home / "test-repo"
        repo_dir.mkdir()
        
        subprocess.run(['git', 'init'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'config', 'user.email', 'test@example.com'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'config', 'user.name', 'Test User'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'config', 'commit.gpgsign', 'false'], cwd=repo_dir, check=True, capture_output=True)
        
        # Create aipkg.yaml
        config = {
            "version": "1.0",
            "ides": {},
            "agents": {}
        }
        config_file = repo_dir / "aipkg.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config, f)
        
        # Commit and create tag
        subprocess.run(['git', 'add', '.'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'commit', '-m', 'Initial commit'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'tag', 'v1.0.0'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'branch', '-M', 'main'], cwd=repo_dir, check=True, capture_output=True)
        
        # Make another commit after the tag
        (repo_dir / "newfile.txt").write_text("new content")
        subprocess.run(['git', 'add', '.'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'commit', '-m', 'After tag'], cwd=repo_dir, check=True, capture_output=True)
        
        # Test cloning with tag
        cache_dir = temp_home / "cache"
        repo_manager = RepositoryManager(cache_dir)
        
        repo_config = RepositoryConfig(
            name="test",
            url=f"file://{repo_dir}",
            branch="main",
            tag="v1.0.0"
        )
        
        cloned_path = repo_manager.clone_or_update(repo_config)
        
        # Verify we're on the tag (newfile.txt should not exist)
        assert cloned_path.exists()
        assert (cloned_path / "aipkg.yaml").exists()
        assert not (cloned_path / "newfile.txt").exists()
    
    def test_repository_manager_checkout_branch(self, temp_home):
        """Test that repository manager can checkout a specific branch"""
        import yaml
        
        # Create a test git repository with multiple branches
        repo_dir = temp_home / "test-repo"
        repo_dir.mkdir()
        
        subprocess.run(['git', 'init'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'config', 'user.email', 'test@example.com'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'config', 'user.name', 'Test User'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'config', 'commit.gpgsign', 'false'], cwd=repo_dir, check=True, capture_output=True)
        
        # Create aipkg.yaml on main
        config = {
            "version": "1.0",
            "ides": {},
            "agents": {"main_agent": {"name": "main_agent", "description": "Main", "files": []}}
        }
        config_file = repo_dir / "aipkg.yaml"
        with open(config_file, 'w') as f:
            yaml.dump(config, f)
        
        subprocess.run(['git', 'add', '.'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'commit', '-m', 'Initial commit'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'branch', '-M', 'main'], cwd=repo_dir, check=True, capture_output=True)
        
        # Create develop branch with different content
        subprocess.run(['git', 'checkout', '-b', 'develop'], cwd=repo_dir, check=True, capture_output=True)
        config["agents"]["dev_agent"] = {"name": "dev_agent", "description": "Dev", "files": []}
        with open(config_file, 'w') as f:
            yaml.dump(config, f)
        subprocess.run(['git', 'add', '.'], cwd=repo_dir, check=True, capture_output=True)
        subprocess.run(['git', 'commit', '-m', 'Add dev agent'], cwd=repo_dir, check=True, capture_output=True)
        
        # Test cloning develop branch
        cache_dir = temp_home / "cache"
        repo_manager = RepositoryManager(cache_dir)
        
        repo_config = RepositoryConfig(
            name="test",
            url=f"file://{repo_dir}",
            branch="develop"
        )
        
        cloned_path = repo_manager.clone_or_update(repo_config)
        
        # Verify we're on develop branch
        aipkg_config = repo_manager.load_config(cloned_path)
        assert "dev_agent" in aipkg_config.agents
