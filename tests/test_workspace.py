"""Tests for workspace detection functionality"""

import pytest
from pathlib import Path
import tempfile
import shutil

from aipkg.workspace import WorkspaceDetector


class TestWorkspaceDetector:
    """Test workspace detection functionality"""
    
    def test_detect_git_workspace(self, tmp_path):
        """Test detection of git repository"""
        # Create a git repository
        git_dir = tmp_path / ".git"
        git_dir.mkdir()
        
        # Should detect git root
        workspace = WorkspaceDetector.detect_workspace(tmp_path)
        assert workspace == tmp_path
    
    def test_detect_git_workspace_from_subdirectory(self, tmp_path):
        """Test detection of git repository from subdirectory"""
        # Create a git repository
        git_dir = tmp_path / ".git"
        git_dir.mkdir()
        
        # Create subdirectory
        subdir = tmp_path / "src" / "components"
        subdir.mkdir(parents=True)
        
        # Should detect git root from subdirectory
        workspace = WorkspaceDetector.detect_workspace(subdir)
        assert workspace == tmp_path
    
    def test_detect_aipkg_marker(self, tmp_path):
        """Test detection of .aipkg marker file"""
        # Create .aipkg marker
        marker = tmp_path / ".aipkg"
        marker.write_text("# aipkg workspace marker\n")
        
        # Should detect workspace
        workspace = WorkspaceDetector.detect_workspace(tmp_path)
        assert workspace == tmp_path
    
    def test_no_workspace_detected(self, tmp_path):
        """Test when no workspace is detected"""
        # Empty directory with no markers
        workspace = WorkspaceDetector.detect_workspace(tmp_path)
        assert workspace is None
    
    def test_create_workspace_marker(self, tmp_path):
        """Test creating workspace marker"""
        WorkspaceDetector.create_workspace_marker(tmp_path)
        
        marker = tmp_path / ".aipkg"
        assert marker.exists()
        assert "aipkg workspace marker" in marker.read_text()
    
    def test_ensure_workspace_structure(self, tmp_path):
        """Test creating workspace directory structure"""
        WorkspaceDetector.ensure_workspace_structure(tmp_path)
        
        assert (tmp_path / ".windsurf").exists()
        assert (tmp_path / ".windsurf" / "rules").exists()
        assert (tmp_path / ".windsurf" / "context").exists()
        assert (tmp_path / ".windsurf" / "workflows").exists()
    
    def test_add_to_gitignore(self, tmp_path):
        """Test adding pattern to .gitignore"""
        WorkspaceDetector.add_to_gitignore(tmp_path, ".windsurf/")
        
        gitignore = tmp_path / ".gitignore"
        assert gitignore.exists()
        
        content = gitignore.read_text()
        assert ".windsurf/" in content
        assert "aipkg workspace" in content
    
    def test_add_to_existing_gitignore(self, tmp_path):
        """Test adding pattern to existing .gitignore"""
        gitignore = tmp_path / ".gitignore"
        gitignore.write_text("*.pyc\n__pycache__/\n")
        
        WorkspaceDetector.add_to_gitignore(tmp_path, ".windsurf/")
        
        content = gitignore.read_text()
        assert "*.pyc" in content
        assert ".windsurf/" in content
    
    def test_add_to_gitignore_idempotent(self, tmp_path):
        """Test that adding same pattern twice doesn't duplicate"""
        WorkspaceDetector.add_to_gitignore(tmp_path, ".windsurf/")
        WorkspaceDetector.add_to_gitignore(tmp_path, ".windsurf/")
        
        gitignore = tmp_path / ".gitignore"
        content = gitignore.read_text()
        
        # Should only appear once
        assert content.count(".windsurf/") == 1
    
    def test_remove_from_gitignore(self, tmp_path):
        """Test removing pattern from .gitignore"""
        # Add pattern first
        WorkspaceDetector.add_to_gitignore(tmp_path, ".windsurf/")
        
        # Remove it
        WorkspaceDetector.remove_from_gitignore(tmp_path, ".windsurf/")
        
        gitignore = tmp_path / ".gitignore"
        content = gitignore.read_text()
        
        assert ".windsurf/" not in content
        assert "aipkg workspace" not in content
    
    def test_should_gitignore_agents(self, tmp_path):
        """Test checking if .windsurf is in .gitignore"""
        # Initially should be False
        assert not WorkspaceDetector.should_gitignore_agents(tmp_path)
        
        # Add to gitignore
        WorkspaceDetector.add_to_gitignore(tmp_path, ".windsurf/")
        
        # Now should be True
        assert WorkspaceDetector.should_gitignore_agents(tmp_path)
