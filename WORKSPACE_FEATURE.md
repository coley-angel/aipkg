# Workspace-Specific Agent Configuration Feature

## Overview

aipkg now supports **workspace-specific agent installation** with automatic detection. Agents can be installed globally (all workspaces) or locally (current workspace only).

## Key Features

### 1. Auto-Detecting Scope
```bash
# Run in a git repository - automatically installs to workspace
cd ~/projects/my-terraform-project
aipkg activate terraform_pro
# → Installs to ./windsurf/ (workspace scope)

# Run outside a workspace - automatically installs globally
cd ~
aipkg activate terraform_pro --scope global
# → Installs to ~/.windsurf/cascade/ (global scope)
```

### 2. Explicit Scope Control
```bash
# Force global installation (all workspaces)
aipkg activate terraform_pro --scope global

# Force workspace installation (current workspace only)
aipkg activate terraform_pro --scope workspace

# Auto-detect (default behavior)
aipkg activate terraform_pro --scope auto
```

### 3. Automatic Gitignore Management
```bash
# Automatically adds .windsurf/ to .gitignore (default)
aipkg activate terraform_pro

# Skip gitignore modification
aipkg activate terraform_pro --no-gitignore
```

## How It Works

### Workspace Detection

aipkg detects workspaces by looking for:
1. **Git repository root** (`.git` directory)
2. **`.aipkg` marker file** (manual workspace designation)

The detection walks up the directory tree from the current working directory.

### File Paths by Scope

#### Global Scope
```
~/.windsurf/cascade/rules/terraform_pro.md
~/.windsurf/cascade/context/terraform_pro.md
~/.codeium/windsurf/global_workflows/terraform-init-plan-apply.md
```

#### Workspace Scope
```
<workspace>/.windsurf/rules/terraform_pro.md
<workspace>/.windsurf/context/terraform_pro.md
<workspace>/.windsurf/workflows/terraform-init-plan-apply.md
```

### Configuration Hierarchy

Windsurf applies configurations in this order (most specific wins):
1. **Workspace-level** (`.windsurf/`)
2. **Global-level** (`~/.windsurf/cascade/`)

This means workspace agents override global ones!

## Usage Examples

### Example 1: Infrastructure Repository
```bash
cd ~/projects/terraform-infra
aipkg activate terraform_pro
# Installs to ~/projects/terraform-infra/.windsurf/
# Only applies when working in this repo
```

### Example 2: Python Microservice
```bash
cd ~/projects/api-service
aipkg activate python_dev
# Installs to ~/projects/api-service/.windsurf/
# Only applies to this service
```

### Example 3: Global Standards
```bash
aipkg activate terraform_pro --scope global
# Installs to ~/.windsurf/cascade/
# Applies to ALL Terraform work
```

### Example 4: Override Global with Workspace
```bash
# Global agent installed
aipkg activate python_dev --scope global

# In specific project, use different rules
cd ~/projects/legacy-app
aipkg activate python_legacy --scope workspace
# Workspace rules override global ones for this project
```

## CLI Commands

### Status with Scope Information
```bash
aipkg status
```
Output shows scope and workspace path:
```
Agent: terraform_pro
Version: 1.0.0
Scope: workspace (terraform-infra)
Repository: my-agents
Files: 8
```

### Agent Information
```bash
aipkg info terraform_pro
```
Shows detailed scope and workspace information.

## Agent Configuration Format

Agents in `aipkg.yaml` now support dual paths:

```yaml
agents:
  terraform_pro:
    files:
      - source_path: "agents/terraform/rules.md"
        dest_path_global: "~/.windsurf/cascade/rules/terraform_pro.md"
        dest_path_workspace: ".windsurf/rules/terraform_pro.md"
        ide: "windsurf"
```

**Backward Compatibility:** Legacy `dest_path` still works for global-only installations.

## Implementation Details

### New Files
- `aipkg/workspace.py` - Workspace detection and management
- `tests/test_workspace.py` - Comprehensive test suite (11 tests, all passing)

### Updated Files
- `aipkg/models.py` - Added scope fields and dual path support
- `aipkg/installer.py` - Scope-aware installation logic
- `aipkg/config.py` - Scope tracking in state
- `aipkg/cli.py` - Added `--scope` and `--no-gitignore` flags

### Model Changes

**AgentFile:**
```python
class AgentFile(BaseModel):
    source_path: str
    dest_path: Optional[str] = None  # Legacy
    dest_path_global: Optional[str] = None
    dest_path_workspace: Optional[str] = None
    
    def get_dest_path(self, scope: str = "global") -> str:
        # Returns appropriate path based on scope
```

**InstalledAgent:**
```python
class InstalledAgent(BaseModel):
    name: str
    version: str
    repository: str
    scope: str = "global"  # "global" or "workspace"
    workspace_path: Optional[str] = None
    installed_files: Dict[str, List[str]]
    activated_at: str
```

## Benefits

1. **Project Isolation** - Each project can have its own agents
2. **Team Collaboration** - Commit `.windsurf/` to git for team-wide configs
3. **Flexibility** - Mix global and workspace agents
4. **No Conflicts** - Workspace agents override global ones naturally
5. **Clean Separation** - Different standards for different projects

## Gitignore Management

### Automatic Addition
When installing to a workspace, aipkg automatically adds:
```gitignore
# aipkg workspace agent configurations
.windsurf/
```

### Manual Control
```bash
# Skip gitignore modification
aipkg activate terraform_pro --no-gitignore
```

### Team Collaboration
If you want team members to use the same agents:
1. Don't add `.windsurf/` to `.gitignore`
2. Commit `.windsurf/` to version control
3. Team members get configs automatically via git

## Testing

All workspace detection features are tested:
```bash
uv run pytest tests/test_workspace.py -v
# 11 tests, all passing
```

Tests cover:
- Git repository detection
- Subdirectory detection
- `.aipkg` marker detection
- Workspace structure creation
- Gitignore management
- Idempotent operations

## Migration from Global-Only

Existing global installations continue to work. No migration needed.

To convert a global agent to workspace-specific:
```bash
# Deactivate global
aipkg deactivate terraform_pro

# Activate in workspace
cd ~/projects/my-project
aipkg activate terraform_pro --scope workspace
```

## Future Enhancements

Potential future features:
- `aipkg workspaces` - List all workspaces with agents
- `aipkg init` - Initialize workspace structure
- Multi-workspace agent updates
- Workspace templates
