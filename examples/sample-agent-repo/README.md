# Sample AI Agents Repository

This is an example repository structure for use with aipkg AI Agent Configuration Manager.

## Structure

```
sample-agent-repo/
├── aipkg.yaml           # Main configuration
├── agents/
│   ├── terraform/        # Terraform development agent
│   ├── python/           # Python development agent
│   └── kubernetes/       # Kubernetes operations agent
└── README.md
```

## Usage

1. **Fork or clone this repository** to create your own agent repository

2. **Add to aipkg**:
   ```bash
   aipkg add-repo my-agents https://github.com/yourusername/your-agents-repo.git
   ```

3. **List available agents**:
   ```bash
   aipkg list-agents
   ```

4. **Activate an agent**:
   ```bash
   aipkg activate terraform_agents
   ```

## Customization

### Adding New Agents

1. Create a new directory under `agents/`
2. Add your agent files (rules, context, workflows, etc.)
3. Update `aipkg.yaml` to include the new agent definition

### Modifying IDE Paths

Edit the `ides` section in `aipkg.yaml` to match your IDE configuration paths.

### Creating Agent Files

Common file types:
- `rules.md` - Coding standards and guidelines
- `context.md` - Background information and patterns
- `workflows.json` - Automated workflow definitions
- `snippets.json` - Code snippets
- `prompts.md` - Prompt templates

## Contributing

Feel free to add more agents and share with your team!
