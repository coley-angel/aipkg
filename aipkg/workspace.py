"""Workspace detection and management"""

from pathlib import Path
from typing import Optional


class WorkspaceDetector:
    """Detects and manages workspace contexts"""
    
    @staticmethod
    def detect_workspace(start_path: Optional[Path] = None) -> Optional[Path]:
        """
        Detect if we're in a workspace by looking for:
        1. Git repository root
        2. .aipkg marker file
        
        Returns the workspace root path or None if not in a workspace
        """
        if start_path is None:
            start_path = Path.cwd()
        
        # First try to find git root
        git_root = WorkspaceDetector._find_git_root(start_path)
        if git_root:
            return git_root
        
        # Then try to find .aipkg marker
        marker_root = WorkspaceDetector._find_marker_file(start_path, ".aipkg")
        if marker_root:
            return marker_root
        
        return None
    
    @staticmethod
    def _find_git_root(path: Path) -> Optional[Path]:
        """Find git repository root by walking up directories"""
        current = path.resolve()
        
        # Walk up to root
        while current != current.parent:
            if (current / ".git").exists():
                return current
            current = current.parent
        
        return None
    
    @staticmethod
    def _find_marker_file(path: Path, marker: str) -> Optional[Path]:
        """Find directory containing marker file by walking up"""
        current = path.resolve()
        
        # Walk up to root
        while current != current.parent:
            if (current / marker).exists():
                return current
            current = current.parent
        
        return None
    
    @staticmethod
    def create_workspace_marker(path: Path) -> None:
        """Create .aipkg marker file to designate a workspace"""
        marker_file = path / ".aipkg"
        if not marker_file.exists():
            marker_file.write_text("# aipkg workspace marker\n")
    
    @staticmethod
    def get_workspace_config_dir(workspace_path: Path) -> Path:
        """Get the .windsurf config directory for a workspace"""
        return workspace_path / ".windsurf"
    
    @staticmethod
    def ensure_workspace_structure(workspace_path: Path) -> None:
        """Create necessary workspace directory structure"""
        config_dir = WorkspaceDetector.get_workspace_config_dir(workspace_path)
        
        # Create directories
        (config_dir / "rules").mkdir(parents=True, exist_ok=True)
        (config_dir / "context").mkdir(parents=True, exist_ok=True)
        (config_dir / "workflows").mkdir(parents=True, exist_ok=True)
    
    @staticmethod
    def should_gitignore_agents(workspace_path: Path) -> bool:
        """Check if .windsurf should be in .gitignore"""
        gitignore = workspace_path / ".gitignore"
        if not gitignore.exists():
            return False
        
        content = gitignore.read_text()
        return ".windsurf/" in content or ".windsurf" in content
    
    @staticmethod
    def add_to_gitignore(workspace_path: Path, pattern: str = ".windsurf/") -> None:
        """Add pattern to .gitignore"""
        gitignore = workspace_path / ".gitignore"
        
        # Read existing content
        if gitignore.exists():
            content = gitignore.read_text()
            lines = content.splitlines()
        else:
            lines = []
        
        # Check if pattern already exists
        if pattern.rstrip('/') in [line.rstrip('/') for line in lines]:
            return  # Already present
        
        # Add pattern with comment
        if lines and lines[-1] != "":
            lines.append("")  # Add blank line before comment
        
        lines.append("# aipkg workspace agent configurations")
        lines.append(pattern)
        
        # Write back
        gitignore.write_text("\n".join(lines) + "\n")
    
    @staticmethod
    def remove_from_gitignore(workspace_path: Path, pattern: str = ".windsurf/") -> None:
        """Remove pattern from .gitignore"""
        gitignore = workspace_path / ".gitignore"
        
        if not gitignore.exists():
            return
        
        content = gitignore.read_text()
        lines = content.splitlines()
        
        # Remove pattern and related comment
        new_lines = []
        skip_next = False
        
        for i, line in enumerate(lines):
            if skip_next:
                skip_next = False
                continue
            
            # Skip the pattern line
            if line.rstrip('/') == pattern.rstrip('/'):
                # Also remove preceding comment if it's aipkg-related
                if new_lines and "aipkg workspace" in new_lines[-1]:
                    new_lines.pop()
                continue
            
            new_lines.append(line)
        
        # Write back
        gitignore.write_text("\n".join(new_lines) + "\n")
