"""Repository management for pulling agent configurations"""

import yaml
import shutil
from pathlib import Path
from typing import Dict, Optional
import git
from git.exc import GitCommandError

from .models import AipkgConfig, AgentDefinition, RepositoryConfig


class RepositoryManager:
    """Manages remote repositories containing agent configurations"""
    
    def __init__(self, cache_dir: Path):
        self.cache_dir = cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def clone_or_update(self, repo_config: RepositoryConfig) -> Path:
        """Clone a repository or update if it already exists"""
        repo_path = self.cache_dir / repo_config.name
        
        if repo_path.exists():
            try:
                repo = git.Repo(repo_path)
                origin = repo.remotes.origin
                origin.fetch()
                
                # If tag is specified, checkout the tag
                if repo_config.tag:
                    repo.git.checkout(f"tags/{repo_config.tag}")
                else:
                    # Otherwise checkout and pull the branch
                    repo.git.checkout(repo_config.branch)
                    repo.git.pull('origin', repo_config.branch)
            except GitCommandError as e:
                raise RuntimeError(f"Failed to update repository: {e}")
        else:
            try:
                # Clone the repository
                if repo_config.tag:
                    # Clone and checkout specific tag
                    repo = git.Repo.clone_from(
                        repo_config.url,
                        repo_path,
                        branch=repo_config.branch
                    )
                    repo.git.checkout(f"tags/{repo_config.tag}")
                else:
                    # Clone specific branch
                    git.Repo.clone_from(
                        repo_config.url,
                        repo_path,
                        branch=repo_config.branch
                    )
            except GitCommandError as e:
                raise RuntimeError(f"Failed to clone repository: {e}")
        
        return repo_path
    
    def load_config(self, repo_path: Path, config_path: str = "aipkg.yaml") -> AipkgConfig:
        """Load the aipkg.yaml configuration from a repository"""
        config_file = repo_path / config_path
        
        if not config_file.exists():
            raise FileNotFoundError(f"Configuration file not found: {config_file}")
        
        with open(config_file, 'r') as f:
            data = yaml.safe_load(f)
        
        return AipkgConfig(**data)
    
    def get_agent_definition(
        self,
        repo_config: RepositoryConfig,
        agent_name: str
    ) -> Optional[AgentDefinition]:
        """Get an agent definition from a repository"""
        repo_path = self.clone_or_update(repo_config)
        config = self.load_config(repo_path, repo_config.config_path)
        
        return config.agents.get(agent_name)
    
    def list_agents(self, repo_config: RepositoryConfig) -> Dict[str, AgentDefinition]:
        """List all available agents in a repository"""
        repo_path = self.clone_or_update(repo_config)
        config = self.load_config(repo_path, repo_config.config_path)
        
        return config.agents
    
    def get_file_content(
        self,
        repo_config: RepositoryConfig,
        file_path: str
    ) -> bytes:
        """Get the content of a file from the repository"""
        repo_path = self.clone_or_update(repo_config)
        full_path = repo_path / file_path
        
        if not full_path.exists():
            raise FileNotFoundError(f"File not found in repository: {file_path}")
        
        return full_path.read_bytes()
    
    def get_ide_config(self, repo_config: RepositoryConfig):
        """Get IDE configuration from repository"""
        repo_path = self.clone_or_update(repo_config)
        config = self.load_config(repo_path, repo_config.config_path)
        
        return config.ides
