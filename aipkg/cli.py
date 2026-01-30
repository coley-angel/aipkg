"""CLI interface for aipkg"""

import click
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel

from .config import ConfigManager
from .repository import RepositoryManager
from .installer import AgentInstaller
from .models import RepositoryConfig


console = Console()


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """aipkg - AI Agent Configuration Manager for IDEs
    
    Manage AI agent configurations across VSCode, Claude, Windsurf, and other IDEs.
    """
    pass


@cli.command()
@click.argument('name')
@click.argument('url')
@click.option('--branch', default='main', help='Git branch to use')
@click.option('--tag', default=None, help='Git tag to use (takes precedence over branch)')
def add_repo(name: str, url: str, branch: str, tag: str):
    """Add a new agent repository"""
    config_manager = ConfigManager()
    
    try:
        config_manager.add_repository(name, url, branch, tag)
        console.print(f"[green]✓[/green] Repository '{name}' added successfully")
        console.print(f"  URL: {url}")
        if tag:
            console.print(f"  Tag: {tag}")
        else:
            console.print(f"  Branch: {branch}")
    except Exception as e:
        console.print(f"[red]✗[/red] Failed to add repository: {e}")
        raise click.Abort()


@cli.command()
@click.argument('name')
def remove_repo(name: str):
    """Remove a repository"""
    config_manager = ConfigManager()
    
    try:
        config_manager.remove_repository(name)
        console.print(f"[green]✓[/green] Repository '{name}' removed")
    except Exception as e:
        console.print(f"[red]✗[/red] Failed to remove repository: {e}")
        raise click.Abort()


@cli.command()
def list_repos():
    """List all configured repositories"""
    config_manager = ConfigManager()
    state = config_manager.load_state()
    
    if not state.repositories:
        console.print("[yellow]No repositories configured[/yellow]")
        console.print("\nAdd a repository with: aipkg add-repo <name> <url>")
        return
    
    table = Table(title="Configured Repositories")
    table.add_column("Name", style="cyan")
    table.add_column("URL", style="blue")
    table.add_column("Branch/Tag", style="green")
    
    for repo in state.repositories.values():
        ref = f"tag: {repo.tag}" if repo.tag else f"branch: {repo.branch}"
        table.add_row(repo.name, repo.url, ref)
    
    console.print(table)


@cli.command()
@click.option('--repo', help='Filter by repository')
def list_agents(repo: str):
    """List available agents from all repositories"""
    config_manager = ConfigManager()
    repo_manager = RepositoryManager(config_manager.cache_dir)
    state = config_manager.load_state()
    
    if not state.repositories:
        console.print("[yellow]No repositories configured[/yellow]")
        console.print("\nAdd a repository with: aipkg add-repo <name> <url>")
        return
    
    repos_to_check = [repo] if repo else list(state.repositories.keys())
    
    for repo_name in repos_to_check:
        if repo_name not in state.repositories:
            console.print(f"[red]Repository '{repo_name}' not found[/red]")
            continue
        
        repo_config = state.repositories[repo_name]
        
        try:
            console.print(f"\n[bold cyan]Repository: {repo_name}[/bold cyan]")
            agents = repo_manager.list_agents(repo_config)
            
            if not agents:
                console.print("  [yellow]No agents found[/yellow]")
                continue
            
            table = Table(show_header=True, header_style="bold magenta")
            table.add_column("Agent", style="cyan")
            table.add_column("Version", style="green")
            table.add_column("Description", style="white")
            table.add_column("IDEs", style="yellow")
            table.add_column("Status", style="blue")
            
            for agent_name, agent_def in agents.items():
                status = "✓ Installed" if agent_name in state.installed_agents else "Available"
                ides = ", ".join(agent_def.ides) if agent_def.ides else "All"
                
                table.add_row(
                    agent_name,
                    agent_def.version,
                    agent_def.description[:50] + "..." if len(agent_def.description) > 50 else agent_def.description,
                    ides,
                    status
                )
            
            console.print(table)
            
        except Exception as e:
            console.print(f"[red]✗[/red] Failed to list agents from '{repo_name}': {e}")


@cli.command()
@click.argument('agent_name')
@click.option('--repo', help='Repository name (required if agent exists in multiple repos)')
@click.option('--scope', type=click.Choice(['auto', 'global', 'workspace']), default='auto', 
              help='Installation scope: auto (detect), global (all workspaces), or workspace (current only)')
@click.option('--force', is_flag=True, help='Force installation, overwriting existing files')
@click.option('--dry-run', is_flag=True, help='Show what would be installed without actually installing')
@click.option('--no-gitignore', is_flag=True, help='Do not add .windsurf/ to .gitignore for workspace installs')
def activate(agent_name: str, repo: str, scope: str, force: bool, dry_run: bool, no_gitignore: bool):
    """Activate an agent configuration"""
    config_manager = ConfigManager()
    repo_manager = RepositoryManager(config_manager.cache_dir)
    installer = AgentInstaller(config_manager, repo_manager)
    state = config_manager.load_state()
    
    if not state.repositories:
        console.print("[red]No repositories configured[/red]")
        return
    
    target_repo = None
    agent_def = None
    
    if repo:
        if repo not in state.repositories:
            console.print(f"[red]Repository '{repo}' not found[/red]")
            return
        target_repo = repo
        repo_config = state.repositories[repo]
        agent_def = repo_manager.get_agent_definition(repo_config, agent_name)
        
        if not agent_def:
            console.print(f"[red]Agent '{agent_name}' not found in repository '{repo}'[/red]")
            return
    else:
        for repo_name, repo_config in state.repositories.items():
            try:
                agent_def = repo_manager.get_agent_definition(repo_config, agent_name)
                if agent_def:
                    target_repo = repo_name
                    break
            except Exception:
                continue
        
        if not agent_def:
            console.print(f"[red]Agent '{agent_name}' not found in any repository[/red]")
            return
    
    repo_config = state.repositories[target_repo]
    ide_configs = repo_manager.get_ide_config(repo_config)
    
    console.print(Panel(
        f"[bold]Agent:[/bold] {agent_def.name}\n"
        f"[bold]Version:[/bold] {agent_def.version}\n"
        f"[bold]Description:[/bold] {agent_def.description}\n"
        f"[bold]Repository:[/bold] {target_repo}",
        title="Agent Information",
        border_style="cyan"
    ))
    
    conflicts = installer.check_conflicts(agent_def, ide_configs)
    
    if conflicts and not force:
        console.print("\n[yellow]⚠ File conflicts detected:[/yellow]")
        for conflict in conflicts:
            console.print(f"  • {conflict}")
        console.print("\nUse --force to overwrite existing files")
        return
    
    if dry_run:
        console.print("\n[bold]Files that would be installed:[/bold]")
        target_ides = agent_def.ides if agent_def.ides else list(ide_configs.keys())
        
        for ide_name in target_ides:
            if ide_name not in ide_configs:
                continue
            
            console.print(f"\n[cyan]{ide_name}:[/cyan]")
            ide_config = ide_configs[ide_name]
            
            for agent_file in agent_def.files:
                try:
                    dest_path_str = agent_file.dest_path.replace("~", str(Path.home()))
                    target_path = Path(dest_path_str).expanduser()
                    ide_label = f" ({agent_file.ide})" if agent_file.ide else ""
                    console.print(f"  • {target_path}{ide_label}")
                except Exception as e:
                    console.print(f"  • [red]Error: {e}[/red]")
        
        return
    
    console.print("\n[bold]Installing agent...[/bold]\n")
    
    try:
        installed_files = installer.install_agent(
            agent_def, 
            target_repo, 
            ide_configs, 
            scope=scope,
            force=force,
            gitignore=not no_gitignore
        )
        
        total_files = sum(len(files) for files in installed_files.values())
        console.print(f"\n[green]✓[/green] Agent '{agent_name}' activated successfully!")
        console.print(f"  Installed {total_files} file(s) across {len(installed_files)} IDE(s)")
        
    except Exception as e:
        console.print(f"\n[red]✗[/red] Failed to activate agent: {e}")
        raise click.Abort()


@cli.command()
@click.argument('agent_name')
@click.option('--keep-files', is_flag=True, help='Keep files but remove from tracking')
def deactivate(agent_name: str, keep_files: bool):
    """Deactivate an agent configuration"""
    config_manager = ConfigManager()
    repo_manager = RepositoryManager(config_manager.cache_dir)
    installer = AgentInstaller(config_manager, repo_manager)
    
    state = config_manager.load_state()
    
    if agent_name not in state.installed_agents:
        console.print(f"[yellow]Agent '{agent_name}' is not installed[/yellow]")
        return
    
    agent = state.installed_agents[agent_name]
    
    console.print(Panel(
        f"[bold]Agent:[/bold] {agent.name}\n"
        f"[bold]Version:[/bold] {agent.version}\n"
        f"[bold]Repository:[/bold] {agent.repository}\n"
        f"[bold]Installed:[/bold] {agent.activated_at}",
        title="Agent to Deactivate",
        border_style="yellow"
    ))
    
    if not keep_files:
        total_files = sum(len(files) for files in agent.installed_files.values())
        console.print(f"\n[yellow]This will remove {total_files} file(s)[/yellow]")
    
    if not click.confirm("Continue?"):
        console.print("Cancelled")
        return
    
    installer.uninstall_agent(agent_name, keep_files)


@cli.command()
def status():
    """Show status of installed agents"""
    config_manager = ConfigManager()
    state = config_manager.load_state()
    
    if not state.installed_agents:
        console.print("[yellow]No agents installed[/yellow]")
        console.print("\nActivate an agent with: aipkg activate <agent_name>")
        return
    
    table = Table(title="Installed Agents")
    table.add_column("Agent", style="cyan")
    table.add_column("Version", style="green")
    table.add_column("Scope", style="blue")
    table.add_column("Repository", style="blue")
    table.add_column("Files", style="yellow")
    table.add_column("Installed", style="magenta")
    
    for agent in state.installed_agents.values():
        total_files = sum(len(files) for files in agent.installed_files.values())
        scope_display = agent.scope
        if agent.scope == "workspace" and agent.workspace_path:
            scope_display = f"workspace\n({Path(agent.workspace_path).name})"
        
        table.add_row(
            agent.name,
            agent.version,
            scope_display,
            agent.repository,
            str(total_files),
            agent.activated_at.split('T')[0]
        )
    
    console.print(table)


@cli.command()
@click.argument('agent_name')
def info(agent_name: str):
    """Show detailed information about an installed agent"""
    config_manager = ConfigManager()
    state = config_manager.load_state()
    
    if agent_name not in state.installed_agents:
        console.print(f"[yellow]Agent '{agent_name}' is not installed[/yellow]")
        return
    
    agent = state.installed_agents[agent_name]
    
    scope_info = f"[bold]Scope:[/bold] {agent.scope}\n"
    if agent.scope == "workspace" and agent.workspace_path:
        scope_info += f"[bold]Workspace:[/bold] {agent.workspace_path}\n"
    
    console.print(Panel(
        f"[bold]Agent:[/bold] {agent.name}\n"
        f"[bold]Version:[/bold] {agent.version}\n"
        f"{scope_info}"
        f"[bold]Repository:[/bold] {agent.repository}\n"
        f"[bold]Installed:[/bold] {agent.activated_at}",
        title="Agent Information",
        border_style="cyan"
    ))
    
    console.print("\n[bold]Installed Files:[/bold]\n")
    
    for ide, files in agent.installed_files.items():
        console.print(f"[cyan]{ide}:[/cyan]")
        for file_path in files:
            exists = Path(file_path).exists()
            status = "[green]✓[/green]" if exists else "[red]✗[/red]"
            console.print(f"  {status} {file_path}")


if __name__ == '__main__':
    cli()
