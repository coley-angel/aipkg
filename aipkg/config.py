"""Configuration and state management"""

import json
import yaml
from pathlib import Path
from typing import Optional
from datetime import datetime

from .models import AipkgState, RepositoryConfig, InstalledAgent


class ConfigManager:
    """Manages aipkg configuration and state"""
    
    def __init__(self, config_dir: Optional[Path] = None):
        if config_dir is None:
            self.config_dir = Path.home() / ".aipkg"
        else:
            self.config_dir = Path(config_dir)
        
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.state_file = self.config_dir / "state.json"
        self.cache_dir = self.config_dir / "cache"
        self.cache_dir.mkdir(exist_ok=True)
    
    def load_state(self) -> AipkgState:
        """Load the current state"""
        if not self.state_file.exists():
            return AipkgState()
        
        with open(self.state_file, 'r') as f:
            data = json.load(f)
            return AipkgState(**data)
    
    def save_state(self, state: AipkgState) -> None:
        """Save the current state"""
        with open(self.state_file, 'w') as f:
            json.dump(state.model_dump(), f, indent=2)
    
    def add_repository(self, name: str, url: str, branch: str = "main", tag: str = None) -> None:
        """Add a new repository to the state"""
        state = self.load_state()
        state.repositories[name] = RepositoryConfig(
            name=name,
            url=url,
            branch=branch,
            tag=tag
        )
        self.save_state(state)
    
    def remove_repository(self, name: str) -> None:
        """Remove a repository from the state"""
        state = self.load_state()
        if name in state.repositories:
            del state.repositories[name]
            self.save_state(state)
    
    def get_repository_cache_path(self, repo_name: str) -> Path:
        """Get the cache directory for a repository"""
        return self.cache_dir / repo_name
    
    def track_installed_agent(
        self,
        agent_name: str,
        version: str,
        repository: str,
        installed_files: dict,
        scope: str = "global",
        workspace_path: Optional[str] = None
    ) -> None:
        """Track an installed agent"""
        state = self.load_state()
        
        installed_agent = InstalledAgent(
            name=agent_name,
            version=version,
            repository=repository,
            scope=scope,
            workspace_path=workspace_path,
            installed_files=installed_files,
            activated_at=datetime.now().isoformat()
        )
        
        state.installed_agents[agent_name] = installed_agent
        
        for ide, files in installed_files.items():
            for file_path in files:
                state.file_ownership[file_path] = agent_name
        
        self.save_state(state)
    
    def untrack_agent(self, agent_name: str) -> Optional[InstalledAgent]:
        """Remove tracking for an agent and return its info"""
        state = self.load_state()
        
        if agent_name not in state.installed_agents:
            return None
        
        agent = state.installed_agents[agent_name]
        
        for ide, files in agent.installed_files.items():
            for file_path in files:
                if file_path in state.file_ownership:
                    del state.file_ownership[file_path]
        
        del state.installed_agents[agent_name]
        self.save_state(state)
        
        return agent
    
    def is_file_owned(self, file_path: str) -> Optional[str]:
        """Check if a file is owned by an agent"""
        state = self.load_state()
        return state.file_ownership.get(file_path)
    
    def get_installed_agents(self) -> dict:
        """Get all installed agents"""
        state = self.load_state()
        return state.installed_agents
