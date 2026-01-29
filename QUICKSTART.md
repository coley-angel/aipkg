# aipkg Quick Start Guide

## Installation

```bash
cd aipkgPackage
uv pip install -e .
```

## First Time Setup

### 1. Add Your First Repository

```bash
# Add a repository containing agent configurations
aipkg add-repo my-agents https://github.com/username/ai-agents.git

# Or use the example repository structure
aipkg add-repo examples file:///path/to/aipkgPackage/examples/sample-agent-repo
```

### 2. Explore Available Agents

```bash
# List all repositories
aipkg list-repos

# List available agents
aipkg list-agents

# List agents from specific repository
aipkg list-agents --repo my-agents
```

### 3. Activate Your First Agent

```bash
# Preview what will be installed (dry run)
aipkg activate terraform_agents --dry-run

# Activate the agent
aipkg activate terraform_agents

# Force activation if there are conflicts
aipkg activate terraform_agents --force
```

### 4. Check Installation Status

```bash
# View all installed agents
aipkg status

# View detailed info about specific agent
aipkg info terraform_agents
```

### 5. Manage Agents

```bash
# Deactivate and remove files
aipkg deactivate terraform_agents

# Deactivate but keep files
aipkg deactivate terraform_agents --keep-files
```

## Creating Your Own Agent Repository

### Step 1: Create Repository Structure

```bash
mkdir my-agents-repo
cd my-agents-repo
git init

# Create directory structure
mkdir -p agents/my-agent
```

### Step 2: Create aipkg.yaml

```yaml
version: "1.0"

ides:
  vscode:
    name: "VSCode"
    base_path: "~/.vscode"
    file_mappings:
      rules: "~/.cascade/rules.md"
      context: "~/.cascade/context.md"

agents:
  my_agent:
    name: "my_agent"
    description: "My custom AI agent"
    version: "1.0.0"
    ides:
      - vscode
    files:
      - source_path: "agents/my-agent/rules.md"
        file_type: "rules"
        description: "Custom rules"
```

### Step 3: Create Agent Files

```bash
# Create your agent's rules file
cat > agents/my-agent/rules.md << 'EOF'
# My Agent Rules

## Custom Guidelines
- Your custom rules here
- Best practices
- Code standards
EOF
```

### Step 4: Push to Git

```bash
git add .
git commit -m "Initial agent configuration"
git remote add origin https://github.com/username/my-agents-repo.git
git push -u origin main
```

### Step 5: Use Your Repository

```bash
aipkg add-repo my-agents https://github.com/username/my-agents-repo.git
aipkg list-agents --repo my-agents
aipkg activate my_agent
```

## Common Workflows

### Team Setup

```bash
# Everyone on the team runs:
aipkg add-repo team-agents git@github.com:company/team-agents.git
aipkg activate terraform_agents
aipkg activate python_dev
```

### Project-Specific Agents

```bash
# Switch between projects
aipkg deactivate project-a-agent
aipkg activate project-b-agent
```

### Testing New Agents

```bash
# Always test with dry-run first
aipkg activate new-agent --dry-run

# Review what will be installed
# Then activate
aipkg activate new-agent
```

## Troubleshooting

### Repository Not Updating

```bash
# Remove and re-add repository
aipkg remove-repo my-agents
aipkg add-repo my-agents https://github.com/username/my-agents-repo.git
```

### File Conflicts

```bash
# Check what's installed
aipkg status
aipkg info conflicting-agent

# Force overwrite if needed
aipkg activate new-agent --force
```

### Files Not Appearing

1. Check IDE paths in aipkg.yaml match your system
2. Verify file_type mappings are correct
3. Check file permissions in target directories

## Tips

- Use `--dry-run` to preview changes before activating
- Keep agent files in version control
- Document your agents in the repository README
- Use semantic versioning for agent versions
- Test agents in isolation before team rollout

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check out [examples/sample-agent-repo](examples/sample-agent-repo) for reference
- Create your own agent repository
- Share agents with your team
