# aipkg - AI Agent Configuration Manager

A powerful CLI tool for managing AI agent configurations across multiple IDEs (VSCode, Claude, Windsurf, etc.). Think of it as a package manager for your AI development environment.

## Features

- 🎯 **Centralized Management**: Pull agent configurations from Git repositories
- 🔄 **Multi-IDE Support**: Deploy to VSCode, Claude Desktop, Windsurf, and more
- 📦 **State Tracking**: Track installed agents and prevent conflicts
- 🛡️ **Conflict Resolution**: Safely manage overlapping configurations
- 🔌 **Multiple Repositories**: Support for multiple agent repositories
- 📝 **YAML Configuration**: Simple, readable configuration format

## Installation

### Option 1: Install from GitHub

```bash
# Install directly from GitHub using uv (after repo is public)
uv tool install git+https://github.com/coley-angel/aipkg.git

# Verify installation
aipkg --version
```

### Option 2: Install from Source (Recommended for Development)

```bash
# Clone the repository
git clone https://github.com/coley-angel/aipkg.git
cd aipkg

# Install with uv
uv sync

# Run directly with uv
uv run aipkg --help

# Or install as a tool
uv tool install .
```

### Option 3: Run Without Installing

```bash
# Clone and run directly
git clone https://github.com/coley-angel/aipkg.git
cd aipkg
uv run aipkg --help
```

## Quick Start

### 1. Add a Repository

```bash
# Add repository using default branch (main)
aipkg add-repo my-agents https://github.com/username/ai-agents.git

# Add repository using specific branch
aipkg add-repo my-agents https://github.com/username/ai-agents.git --branch develop

# Add repository using specific tag
aipkg add-repo my-agents https://github.com/username/ai-agents.git --tag v1.0.0
```

### 2. List Available Agents

```bash
aipkg list-agents
```

### 3. Activate an Agent

```bash
aipkg activate terraform_agents
```

### 4. Check Status

```bash
aipkg status
```

### 5. Deactivate an Agent

```bash
aipkg deactivate terraform_agents
```

## CLI Commands

### Repository Management

- `aipkg add-repo <name> <url> [--branch main] [--tag v1.0.0]` - Add a new repository
- `aipkg remove-repo <name>` - Remove a repository
- `aipkg list-repos` - List all configured repositories

### Agent Management

- `aipkg list-agents [--repo name]` - List available agents
- `aipkg activate <agent> [--repo name] [--force] [--dry-run]` - Activate an agent
- `aipkg deactivate <agent> [--keep-files]` - Deactivate an agent
- `aipkg status` - Show installed agents
- `aipkg info <agent>` - Show detailed agent information

## Repository Structure

Create a Git repository with the following structure:

```
my-agents-repo/
├── aipkg.yaml           # Main configuration file
├── agents/
│   ├── terraform/
│   │   ├── rules.md
│   │   ├── workflows.json
│   │   └── prompts.md
│   ├── python/
│   │   ├── rules.md
│   │   └── snippets.json
│   └── kubernetes/
│       └── context.md
└── README.md
```

## Configuration Format (aipkg.yaml)

```yaml
version: "1.0"

# Define IDE-specific paths (optional, for reference)
ides:
  vscode:
    name: "VSCode"
    base_path: "~/.vscode"
  
  claude:
    name: "Claude Desktop"
    base_path: "~/Library/Application Support/Claude"
  
  windsurf:
    name: "Windsurf"
    base_path: "~/.windsurf"

# Define agents and their files with explicit destination paths
agents:
  terraform_agents:
    name: "terraform_agents"
    description: "Terraform development agent with IaC best practices"
    version: "1.0.0"
    files:
      # Each file has an explicit destination path
      # This prevents conflicts and enables clean removal
      - source_path: "agents/terraform/rules.md"
        dest_path: "~/.cascade/rules/terraform.md"
        ide: "vscode"
        description: "Terraform coding standards for VSCode"
      
      - source_path: "agents/terraform/rules.md"
        dest_path: "~/.windsurf/cascade/rules/terraform.md"
        ide: "windsurf"
        description: "Terraform coding standards for Windsurf"
      
      - source_path: "agents/terraform/workflows.json"
        dest_path: "~/.vscode/workflows/terraform.json"
        ide: "vscode"
        description: "Terraform workflow automation"
  
  python_dev:
    name: "python_dev"
    description: "Python development agent with modern best practices"
    version: "1.0.0"
    files:
      - source_path: "agents/python/rules.md"
        dest_path: "~/.cascade/rules/python.md"
        ide: "vscode"
        description: "Python coding standards"
      
      - source_path: "agents/python/snippets.json"
        dest_path: "~/.vscode/snippets/python.json"
        ide: "vscode"
        description: "Python code snippets"
  
  kubernetes_ops:
    name: "kubernetes_ops"
    description: "Kubernetes operations and deployment agent"
    version: "1.0.0"
    files:
      - source_path: "agents/kubernetes/context.md"
        dest_path: "~/.cascade/context/kubernetes.md"
        ide: "vscode"
        description: "Kubernetes operational context"
```

### Key Design Principles

**Explicit Destination Paths**: Each file specifies exactly where it will be installed. This:
- Prevents accidental overwrites between agents
- Enables clean removal (CLI knows exactly which files to delete)
- Makes configuration transparent and predictable
- Allows multiple agents to coexist safely

**Agent-Specific Filenames**: Use unique names like `terraform.md`, `python.md` instead of generic `rules.md`. This ensures agents don't conflict even when installing to the same directory.

## How It Works

1. **Repository Configuration**: Each repository contains a `aipkg.yaml` that defines:
   - IDE-specific file paths
   - Available agents
   - File mappings for each agent

2. **State Management**: aipkg maintains state in `~/.aipkg/state.json`:
   - Tracks installed agents
   - Records file ownership
   - Prevents conflicts

3. **File Placement**: When activating an agent:
   - Pulls latest from Git repository
   - Resolves IDE-specific paths
   - Checks for conflicts
   - Copies files to correct locations
   - Updates state tracking

4. **Conflict Prevention**: 
   - Tracks which agent owns each file
   - Warns about conflicts before installation
   - Allows force overwrite with `--force` flag

## Example Workflows

### Setting Up Terraform Development

```bash
# Add your team's agent repository
aipkg add-repo company-agents git@github.com:company/ai-agents.git

# List available agents
aipkg list-agents

# Activate Terraform agent
aipkg activate terraform_agents

# Check what was installed
aipkg info terraform_agents
```

### Managing Multiple Projects

```bash
# Activate Python agent for backend work
aipkg activate python_dev

# Later, switch to Kubernetes work
aipkg deactivate python_dev
aipkg activate kubernetes_ops

# Check current setup
aipkg status
```

### Testing Before Installation

```bash
# Dry run to see what would be installed
aipkg activate terraform_agents --dry-run

# Check for conflicts
aipkg activate terraform_agents
# (Will warn about conflicts)

# Force install if needed
aipkg activate terraform_agents --force
```

## Advanced Usage

### Multiple Repositories

```bash
# Add multiple repositories
aipkg add-repo work-agents git@github.com:company/agents.git
aipkg add-repo personal-agents git@github.com:me/my-agents.git

# List agents from specific repo
aipkg list-agents --repo work-agents

# Activate from specific repo
aipkg activate terraform_agents --repo work-agents
```

### Using Specific Versions (Tags/Branches)

```bash
# Pin to a specific release tag for stability
aipkg add-repo stable-agents https://github.com/company/agents.git --tag v1.2.0

# Use development branch for latest features
aipkg add-repo dev-agents https://github.com/company/agents.git --branch develop

# Switch between versions by re-adding with different tag
aipkg remove-repo my-agents
aipkg add-repo my-agents https://github.com/company/agents.git --tag v2.0.0
```

### Custom IDE Paths

Modify the `aipkg.yaml` in your repository to support custom IDE configurations:

```yaml
ides:
  custom_ide:
    name: "My Custom IDE"
    base_path: "~/.my-ide"
    file_mappings:
      rules: "~/.my-ide/config/rules.md"
      context: "~/.my-ide/context/ai.md"
```

## File Types

Common file types you can use:

- `rules` - AI coding rules and guidelines
- `workflows` - Workflow automation configurations
- `context` - Context files for AI assistants
- `snippets` - Code snippets
- `prompts` - Prompt templates
- `settings` - IDE settings

## State Management

aipkg stores its state in `~/.aipkg/`:

```
~/.aipkg/
├── state.json          # Installed agents and file ownership
└── cache/              # Cached repository clones
    ├── work-agents/
    └── personal-agents/
```

## Troubleshooting

### Agent Not Found

```bash
# Make sure repository is added
aipkg list-repos

# Update repository cache
aipkg list-agents --repo <repo-name>
```

### File Conflicts

```bash
# Check what's installed
aipkg status

# See which agent owns files
aipkg info <agent-name>

# Force overwrite if needed
aipkg activate <agent> --force
```

### Remove Tracking Without Deleting Files

```bash
# Keep files but remove from aipkg tracking
aipkg deactivate <agent> --keep-files
```

## Contributing

Contributions welcome! Please ensure:

1. Follow the existing code style
2. Add tests for new features
3. Update documentation
4. Test with multiple IDEs

## License

MIT License - See LICENSE file for details

## Support

- Issues: GitHub Issues
- Docs: This README
- Examples: See `examples/` directory
