"""
display.py — Rich-based pretty-printing utilities for CLI output.
Falls back to plain text if rich is not installed.
"""
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich import box
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

from utils.helpers import format_date, truncate

console = Console() if RICH_AVAILABLE else None


# ── Generic helpers ──────────────────────────────────────────────────────────

def print_success(msg: str):
    """Print a green success message."""
    if RICH_AVAILABLE:
        console.print(f"[bold green]✓ {msg}[/bold green]")
    else:
        print(f"[OK] {msg}")


def print_error(msg: str):
    """Print a red error message."""
    if RICH_AVAILABLE:
        console.print(f"[bold red]✗ {msg}[/bold red]")
    else:
        print(f"[ERROR] {msg}")


def print_info(msg: str):
    """Print a cyan informational message."""
    if RICH_AVAILABLE:
        console.print(f"[cyan]{msg}[/cyan]")
    else:
        print(msg)


def print_warning(msg: str):
    """Print a yellow warning message."""
    if RICH_AVAILABLE:
        console.print(f"[yellow]⚠ {msg}[/yellow]")
    else:
        print(f"[WARN] {msg}")


def print_header(title: str):
    """Print a styled section header panel."""
    if RICH_AVAILABLE:
        console.print(Panel(f"[bold]{title}[/bold]", style="blue"))
    else:
        print(f"\n{'='*50}\n  {title}\n{'='*50}")


# ── User table ───────────────────────────────────────────────────────────────

def display_users(users: list):
    """
    Render a table of users.

    Args:
        users (list): List of User instances.
    """
    if not users:
        print_warning("No users found.")
        return

    if RICH_AVAILABLE:
        table = Table(title="Users", box=box.ROUNDED, header_style="bold magenta")
        table.add_column("ID", style="dim", width=10)
        table.add_column("Name", style="bold")
        table.add_column("Email")
        table.add_column("Projects", justify="right")
        for u in users:
            table.add_row(u.user_id, u.name, u.email, str(len(u.project_ids)))
        console.print(table)
    else:
        print(f"{'ID':<12} {'Name':<20} {'Email':<30} Projects")
        print("-" * 70)
        for u in users:
            print(f"{u.user_id:<12} {u.name:<20} {u.email:<30} {len(u.project_ids)}")


# ── Project table ────────────────────────────────────────────────────────────

def display_projects(projects: list, owner_name: str = None):
    """
    Render a table of projects.

    Args:
        projects (list): List of Project instances.
        owner_name (str): Optional owner name shown in the title.
    """
    if not projects:
        print_warning("No projects found.")
        return

    title = f"Projects — {owner_name}" if owner_name else "Projects"
    status_colors = {"active": "green", "completed": "blue", "archived": "dim"}

    if RICH_AVAILABLE:
        table = Table(title=title, box=box.ROUNDED, header_style="bold cyan")
        table.add_column("ID", style="dim", width=10)
        table.add_column("Name", style="bold")
        table.add_column("Description")
        table.add_column("Status")
        table.add_column("Tasks", justify="right")
        table.add_column("Created")
        for p in projects:
            color = status_colors.get(p.status, "white")
            table.add_row(
                p.project_id,
                p.name,
                truncate(p.description, 40),
                f"[{color}]{p.status}[/{color}]",
                str(len(p.task_ids)),
                format_date(p.created_at[:10]),
            )
        console.print(table)
    else:
        print(f"\n{title}")
        print(f"{'ID':<12} {'Name':<20} {'Status':<12} Tasks  Created")
        print("-" * 70)
        for p in projects:
            print(f"{p.project_id:<12} {p.name:<20} {p.status:<12} "
                  f"{len(p.task_ids):<6} {format_date(p.created_at[:10])}")


# ── Task table ───────────────────────────────────────────────────────────────

def display_tasks(tasks: list, project_name: str = None):
    """
    Render a table of tasks for a project.

    Args:
        tasks (list): List of Task instances.
        project_name (str): Optional project name shown in the title.
    """
    if not tasks:
        print_warning("No tasks found.")
        return

    title = f"Tasks — {project_name}" if project_name else "Tasks"

    if RICH_AVAILABLE:
        table = Table(title=title, box=box.ROUNDED, header_style="bold yellow")
        table.add_column("ID", style="dim", width=10)
        table.add_column("Title", style="bold")
        table.add_column("Description")
        table.add_column("Due Date")
        table.add_column("Status")
        table.add_column("Contributors", justify="right")
        for t in tasks:
            status = "[green]Done[/green]" if t.completed else "[yellow]Open[/yellow]"
            table.add_row(
                t.task_id,
                t.title,
                truncate(t.description, 35),
                format_date(t.due_date),
                status,
                str(len(t.contributor_ids)),
            )
        console.print(table)
    else:
        print(f"\n{title}")
        print(f"{'ID':<12} {'Title':<22} {'Due':<14} {'Status':<8} Contributors")
        print("-" * 70)
        for t in tasks:
            status = "Done" if t.completed else "Open"
            print(f"{t.task_id:<12} {t.title:<22} "
                  f"{format_date(t.due_date):<14} {status:<8} "
                  f"{len(t.contributor_ids)}")
