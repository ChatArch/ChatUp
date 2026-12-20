"""Select Windows tools from the WinGet catalog."""

from __future__ import annotations

import subprocess

import click

from chatup.interaction import (
    abort_if_force_without_tty,
    add_interactive_option,
    ask_checkbox,
    create_choice,
    resolve_interactive_mode,
)
from chatup.setup import windows


def preview(packages) -> None:
    for name in packages:
        command = subprocess.list2cmdline(windows.install_command(name))
        click.echo(f"Would run if missing: {command}")


@click.command(name="windows")
@click.option("--app", "--package", "apps", multiple=True,
              type=click.Choice(list(windows.CATALOG), case_sensitive=False),
              help="Select only these tools. Repeat to select several.")
@click.option("--list", "list_items", is_flag=True, help="List tools, selections and WinGet IDs.")
@click.option("--dry-run", is_flag=True, help="Preview offline without running WinGet.")
@click.option("--yes", "-y", is_flag=True, help="Confirm installation and accept source and package agreements.")
@add_interactive_option
def windows_cli(apps, list_items, dry_run, yes, interactive) -> None:
    """Install missing Windows tools with WinGet (x64 or ARM64)."""
    selected = list(dict.fromkeys(apps or windows.DEFAULT_PACKAGES))

    def label(name: str) -> str:
        return f"{name} ({windows.CATALOG[name]})"

    if list_items:
        for name in windows.CATALOG:
            click.echo(f"[{'x' if name in selected else ' '}] {label(name)}")
        return
    if not dry_run and not windows.supported():
        raise click.ClickException("Installation requires Windows x64 or ARM64. Use --dry-run to preview.")
    mode, can_prompt, force, _, prompt = resolve_interactive_mode(
        interactive, auto_prompt_condition=not apps and not dry_run and not yes,
    )
    abort_if_force_without_tty(force, can_prompt, "Usage: chatup windows [--app NAME] [-i|-I]")
    if prompt:
        selected = ask_checkbox(
            "Select Windows software",
            choices=[create_choice(label(name), name) for name in windows.CATALOG],
            default_values=selected,
            instruction="(Space: toggle, Enter: review selection, Ctrl-C: cancel)",
        )
    if not selected:
        click.echo("No tools selected. Nothing changed.")
        return
    click.echo("Selected tools: " + ", ".join(selected))
    if dry_run:
        preview(selected)
        click.echo("Dry run: no commands executed.")
        return
    if not yes:
        if mode is False or not can_prompt:
            raise click.UsageError("Pass --yes to confirm installation and accept WinGet source and package agreements.")
        if not click.confirm("Accept WinGet source and package agreements and install missing tools?", default=False):
            raise click.Abort()
    try:
        installed = windows.install_packages(selected)
    except (OSError, RuntimeError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc
    if installed:
        click.echo("Installed and verified: " + ", ".join(installed))
    else:
        click.echo("All selected tools are already installed.")
