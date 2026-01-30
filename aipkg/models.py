"""Core data models for aipkg"""

from typing import Dict, List, Optional
from pathlib import Path
from pydantic import BaseModel, Field


class IDEConfig(BaseModel):
    """Configuration for a specific IDE's file locations"""
    name: str
    base_path: str
    file_mappings: Dict[str, str] = Field(default_factory=dict)
    
    def resolve_path(self, file_type: str, home_dir: Path) -> Path:
        """Resolve the actual path for a file type in this IDE"""
        if file_type not in self.file_mappings:
            raise ValueError(f"File type '{file_type}' not configured for IDE '{self.name}'")
        
        path_template = self.file_mappings[file_type]
        path_str = path_template.replace("~", str(home_dir))
        path_str = path_str.replace("{base}", self.base_path)
        
        return Path(path_str).expanduser()


class AgentFile(BaseModel):
    """Represents a single file in an agent configuration"""
    source_path: str
    dest_path: Optional[str] = None  # Legacy single path
    dest_path_global: Optional[str] = None  # Global scope path
    dest_path_workspace: Optional[str] = None  # Workspace scope path
    ide: Optional[str] = None
    description: Optional[str] = None
    
    def get_dest_path(self, scope: str = "global") -> str:
        """Get destination path based on scope"""
        if scope == "workspace" and self.dest_path_workspace:
            return self.dest_path_workspace
        if scope == "global" and self.dest_path_global:
            return self.dest_path_global
        # Fallback to legacy dest_path
        if self.dest_path:
            return self.dest_path
        raise ValueError(f"No destination path configured for scope '{scope}'")


class AgentDefinition(BaseModel):
    """Definition of an AI agent configuration"""
    name: str
    description: str
    version: str = "1.0.0"
    files: List[AgentFile]
    dependencies: List[str] = Field(default_factory=list)
    ides: List[str] = Field(default_factory=list)


class RepositoryConfig(BaseModel):
    """Configuration for a remote repository"""
    name: str
    url: str
    branch: str = "main"
    tag: Optional[str] = None
    config_path: str = "aipkg.yaml"


class AipkgConfig(BaseModel):
    """Main configuration file structure"""
    version: str = "1.0"
    ides: Dict[str, IDEConfig]
    agents: Dict[str, AgentDefinition]


class InstalledAgent(BaseModel):
    """Tracks an installed agent and its files"""
    name: str
    version: str
    repository: str
    scope: str = "global"  # "global" or "workspace"
    workspace_path: Optional[str] = None  # Path to workspace if scope is workspace
    installed_files: Dict[str, List[str]] = Field(default_factory=dict)
    activated_at: str


class AipkgState(BaseModel):
    """State tracking for installed agents"""
    repositories: Dict[str, RepositoryConfig] = Field(default_factory=dict)
    installed_agents: Dict[str, InstalledAgent] = Field(default_factory=dict)
    file_ownership: Dict[str, str] = Field(default_factory=dict)
