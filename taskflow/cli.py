"""Click-based command-line interface for taskflow."""

import sys
from datetime import datetime
from typing import Optional

import click
from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from taskflow.models import Priority, Status, Tag
from taskflow.storage import StorageError, TaskStorage

console = Console()
_storage: Optional[TaskStorage] = None


def get_storage() -> TaskStorage:
    global _storage
    if _storage is None:
        _storage = TaskStorage()
    return _storage


# ──────────────────────────────────────────────────────────────
# Root group
# ──────────────────────────────────────────────────────────────

@click.group()
@click.version_option(package_name="taskflow")
def main() -> None:
    """Taskflow – command-line task management for teams."""


# ──────────────────────────────────────────────────────────────
# task subcommands
# ──────────────────────────────────────────────────────────────

@main.group()
def task() -> None:
    """Manage tasks."""


@task.command("add")
@click.argument("title")
@click.option("--description", "-d", default="", help="Longer description of the work")
@click.option(
    "--priority", "-p",
    type=click.Choice(["low", "medium", "high", "critical"]),
    default="medium",
    show_default=True,
)
@click.option("--assignee", "-a", default=None, metavar="USER")
@click.option("--due", default=None, metavar="YYYY-MM-DD", help="Due date")
def task_add(
    title: str,
    description: str,
    priority: str,
    assignee: Optional[str],
    due: Optional[str],
) -> None:
    """Add a new task."""
    due_date: Optional[datetime] = None
    if due:
        try:
            due_date = datetime.strptime(due, "%Y-%m-%d")
        except ValueError:
            console.print("[red]Error:[/red] Invalid date – expected YYYY-MM-DD.")
            sys.exit(1)
    try:
        t = get_storage().add(
            title=title,
            description=description,
            priority=Priority(priority),
            assignee=assignee,
            due_date=due_date,
        )
    except StorageError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        sys.exit(1)
    console.print(f"[green]✓[/green] Created task [bold]#{t.id}[/bold]: {t.title}")


@task.command("list")
@click.option("--status", "-s", type=click.Choice(["todo", "in_progress", "done", "cancelled"]))
@click.option("--priority", "-p", type=click.Choice(["low", "medium", "high", "critical"]))
@click.option("--assignee", "-a", default=None)
@click.option("--all", "show_all", is_flag=True, help="Include closed tasks")
def task_list(
    status: Optional[str],
    priority: Optional[str],
    assignee: Optional[str],
    show_all: bool,
) -> None:
    """List tasks."""
    tasks = get_storage().list(
        status=Status(status) if status else None,
        priority=Priority(priority) if priority else None,
        assignee=assignee,
    )
    if not show_all and not status:
        tasks = [t for t in tasks if t.status not in (Status.DONE, Status.CANCELLED)]

    if not tasks:
        console.print("[dim]No tasks found.[/dim]")
        return

    table = Table(box=box.ROUNDED, header_style="bold cyan", show_header=True)
    table.add_column("#", style="dim", width=6)
    table.add_column("Title", min_width=35)
    table.add_column("Status", width=13)
    table.add_column("Priority", width=10)
    table.add_column("Assignee", width=14)
    table.add_column("Due", width=12)

    PRIORITY_STYLE = {"low": "dim", "medium": "white", "high": "yellow", "critical": "bold red"}
    STATUS_STYLE = {
        "todo": "white",
        "in_progress": "cyan",
        "done": "green",
        "cancelled": "dim",
    }

    for t in tasks:
        ps = PRIORITY_STYLE.get(t.priority.value, "white")
        ss = STATUS_STYLE.get(t.status.value, "white")
        title_markup = f"[red]{t.title}[/red]" if t.is_overdue() else t.title
        due_str = t.due_date.strftime("%Y-%m-%d") if t.due_date else ""
        table.add_row(
            str(t.id),
            title_markup,
            f"[{ss}]{t.status.value}[/{ss}]",
            f"[{ps}]{t.priority.value}[/{ps}]",
            t.assignee or "",
            due_str,
        )

    console.print(table)
    console.print(f"[dim]{len(tasks)} task(s)[/dim]")


@task.command("show")
@click.argument("task_id", type=int)
def task_show(task_id: int) -> None:
    """Show full details of a task."""
    try:
        t = get_storage().get(task_id)
    except StorageError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        sys.exit(1)

    lines = [
        f"[bold]Title:[/bold]      {t.title}",
        f"[bold]Status:[/bold]     {t.status.value}",
        f"[bold]Priority:[/bold]   {t.priority.value}",
        f"[bold]Assignee:[/bold]   {t.assignee or '—'}",
        f"[bold]Due date:[/bold]   {t.due_date.strftime('%Y-%m-%d') if t.due_date else '—'}",
        f"[bold]Tags:[/bold]       {', '.join(tg.name for tg in t.tags) or '—'}",
        f"[bold]Created:[/bold]    {t.created_at.strftime('%Y-%m-%d %H:%M')}",
        f"[bold]Updated:[/bold]    {t.updated_at.strftime('%Y-%m-%d %H:%M')}",
    ]
    if t.description:
        lines.append(f"\n{t.description}")

    console.print(Panel("\n".join(lines), title=f"Task #{t.id}", expand=False))


@task.command("done")
@click.argument("task_id", type=int)
def task_done(task_id: int) -> None:
    """Mark a task as done."""
    try:
        t = get_storage().update(task_id, status=Status.DONE)
    except StorageError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        sys.exit(1)
    console.print(f"[green]✓[/green] Task [bold]#{t.id}[/bold] marked as done.")


@task.command("update")
@click.argument("task_id", type=int)
@click.option("--title", default=None)
@click.option("--description", "-d", default=None)
@click.option("--priority", "-p", type=click.Choice(["low", "medium", "high", "critical"]))
@click.option("--assignee", "-a", default=None)
@click.option("--status", "-s", type=click.Choice(["todo", "in_progress", "done", "cancelled"]))
def task_update(
    task_id: int,
    title: Optional[str],
    description: Optional[str],
    priority: Optional[str],
    assignee: Optional[str],
    status: Optional[str],
) -> None:
    """Update fields on an existing task."""
    updates = {k: v for k, v in dict(
        title=title, description=description,
        priority=priority, assignee=assignee, status=status,
    ).items() if v is not None}

    if not updates:
        console.print("[yellow]Nothing to update.[/yellow]")
        return

    try:
        t = get_storage().update(task_id, **updates)
    except StorageError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        sys.exit(1)
    console.print(f"[green]✓[/green] Updated task [bold]#{t.id}[/bold].")


@task.command("delete")
@click.argument("task_id", type=int)
@click.option("--yes", is_flag=True, help="Skip confirmation prompt")
def task_delete(task_id: int, yes: bool) -> None:
    """Permanently delete a task."""
    if not yes:
        click.confirm(f"Delete task #{task_id}? This cannot be undone.", abort=True)
    try:
        get_storage().delete(task_id)
    except StorageError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        sys.exit(1)
    console.print(f"[green]✓[/green] Deleted task [bold]#{task_id}[/bold].")


@task.command("tag")
@click.argument("task_id", type=int)
@click.argument("tag_name")
@click.option("--remove", is_flag=True, help="Remove this tag instead of adding it")
@click.option("--color", default="#0075ca", show_default=True)
def task_tag(task_id: int, tag_name: str, remove: bool, color: str) -> None:
    """Add or remove a tag on a task."""
    store = get_storage()
    try:
        if remove:
            t = store.remove_tag(task_id, tag_name)
            console.print(f"[green]✓[/green] Removed tag '{tag_name}' from task #{t.id}.")
        else:
            t = store.add_tag(task_id, Tag(name=tag_name, color=color))
            console.print(f"[green]✓[/green] Added tag '{tag_name}' to task #{t.id}.")
    except StorageError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()


# ──────────────────────────────────────────────────────────────
# tag subcommands
# ──────────────────────────────────────────────────────────────

@main.group()
def tags() -> None:
    """Search and inspect tags across all tasks."""


@tags.command("find")
@click.argument("tag_name")
def tags_find(tag_name: str) -> None:
    """List all tasks that carry TAG_NAME."""
    from taskflow.tags import TagManager
    mgr = TagManager(get_storage())
    tasks = mgr.find_by_tag(tag_name)
    if not tasks:
        console.print(f"[dim]No tasks found with tag '{tag_name}'.[/dim]")
        return
    for t in tasks:
        console.print(f"  [bold]#{t.id}[/bold] {t.title} [{t.priority.value}]")


# ──────────────────────────────────────────────────────────────
# export subcommands
# ──────────────────────────────────────────────────────────────

@main.group()
def export() -> None:
    """Export tasks to a file."""


@export.command("csv")
@click.argument("output_file", type=click.Path())
@click.option("--status", "-s", type=click.Choice(["todo", "in_progress", "done", "cancelled"]))
@click.option("--all", "include_all", is_flag=True, help="Include closed tasks")
def export_csv_cmd(output_file: str, status: Optional[str], include_all: bool) -> None:
    """Export tasks to a CSV file."""
    from taskflow.exporters import export_csv
    tasks = get_storage().list(status=Status(status) if status else None)
    if not include_all and not status:
        tasks = [t for t in tasks if t.status not in (Status.DONE, Status.CANCELLED)]
    export_csv(tasks, output_file)
    console.print(f"[green]✓[/green] Exported {len(tasks)} task(s) to [bold]{output_file}[/bold].")


@export.command("json")
@click.argument("output_file", type=click.Path())
@click.option("--all", "include_all", is_flag=True)
def export_json_cmd(output_file: str, include_all: bool) -> None:
    """Export tasks to a JSON file."""
    from taskflow.exporters import export_json
    tasks = get_storage().list()
    if not include_all:
        tasks = [t for t in tasks if t.status not in (Status.DONE, Status.CANCELLED)]
    export_json(tasks, output_file)
    console.print(f"[green]✓[/green] Exported {len(tasks)} task(s) to [bold]{output_file}[/bold].")
