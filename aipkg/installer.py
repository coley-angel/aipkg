"""Agent installation and file placement logic"""

import shutil
from pathlib import Path
from typing import Dict, List, Optional
from rich.console import Console

from .models import AgentDefinition, IDEConfig, AgentFile
from .repository import RepositoryManager
from .config import ConfigManager


console = Console()


class AgentInstaller:
    """Handles installation and removal of agent files"""
    
    def __init__(self, config_manager: ConfigManager, repo_manager: RepositoryManager):
        self.config_manager = config_manager
        self.repo_manager = repo_manager
        self.home_dir = Path.home()
    
    def install_agent(
        self,
        agent_def: AgentDefinition,
        repo_name: str,
        ide_configs: Dict[str, IDEConfig],
        force: bool = False
    ) -> Dict[str, List[str]]:
        """Install an agent's files to the appropriate IDE locations"""
        installed_files = {}
        state = self.config_manager.load_state()
        repo_config = state.repositories[repo_name]
        
        for agent_file in agent_def.files:
            try:
                # Resolve destination path with ~ expansion
                dest_path_str = agent_file.dest_path.replace("~", str(self.home_dir))
                target_path = Path(dest_path_str).expanduser()
                
                # Skip if file is IDE-specific and doesn't match
                if agent_file.ide:
                    ide_name = agent_file.ide
                    if ide_name not in installed_files:
                        installed_files[ide_name] = []
                else:
                    # Non-IDE-specific file goes under "global"
                    ide_name = "global"
                    if ide_name not in installed_files:
                        installed_files[ide_name] = []
                
                # Check for conflicts
                if target_path.exists() and not force:
                    owner = self.config_manager.is_file_owned(str(target_path))
                    if owner and owner != agent_def.name:
                        console.print(
                            f"[yellow]Warning: {target_path} is owned by '{owner}', skipping[/yellow]"
                        )
                        continue
                
                # Create parent directories
                target_path.parent.mkdir(parents=True, exist_ok=True)
                
                # Get file content from repository
                file_content = self.repo_manager.get_file_content(
                    repo_config,
                    agent_file.source_path
                )
                
                # Write file
                target_path.write_bytes(file_content)
                installed_files[ide_name].append(str(target_path))
                
                console.print(f"[green]✓[/green] Installed {target_path}")
                
            except Exception as e:
                console.print(f"[red]✗[/red] Failed to install {agent_file.source_path}: {e}")
        
        self.config_manager.track_installed_agent(
            agent_name=agent_def.name,
            version=agent_def.version,
            repository=repo_name,
            installed_files=installed_files
        )
        
        return installed_files
    
    def uninstall_agent(self, agent_name: str, keep_files: bool = False) -> bool:
        """Uninstall an agent and optionally remove its files"""
        agent = self.config_manager.untrack_agent(agent_name)
        
        if not agent:
            console.print(f"[yellow]Agent '{agent_name}' is not installed[/yellow]")
            return False
        
        if not keep_files:
            for ide, files in agent.installed_files.items():
                for file_path in files:
                    try:
                        path = Path(file_path)
                        if path.exists():
                            path.unlink()
                            console.print(f"[green]✓[/green] Removed {file_path}")
                    except Exception as e:
                        console.print(f"[red]✗[/red] Failed to remove {file_path}: {e}")
        
        console.print(f"[green]Agent '{agent_name}' uninstalled successfully[/green]")
        return True
    
    def check_conflicts(self, agent_def: AgentDefinition, ide_configs: Dict[str, IDEConfig]) -> List[str]:
        """Check for potential file conflicts before installation"""
        conflicts = []
        
        for agent_file in agent_def.files:
            try:
                # Resolve destination path
                dest_path_str = agent_file.dest_path.replace("~", str(self.home_dir))
                target_path = Path(dest_path_str).expanduser()
                
                if target_path.exists():
                    owner = self.config_manager.is_file_owned(str(target_path))
                    if owner and owner != agent_def.name:
                        conflicts.append(f"{target_path} (owned by '{owner}')")
                    elif not owner:
                        conflicts.append(f"{target_path} (unmanaged file)")
            
            except Exception:
                pass
        
        return conflicts
