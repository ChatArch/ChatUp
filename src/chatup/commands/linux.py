"""Linux APT package selection."""

from __future__ import annotations

import shlex

import click

from chatup.interaction import (
    abort_if_force_without_tty,
    add_interactive_option,
    ask_checkbox,
    create_choice,
    resolve_interactive_mode,
)
from chatup.setup import linux


@click.command(name="linux")
@click.option("--profile", type=click.Choice(["common", "quicksetup"]), default="common",
              show_default=True, help="Use quicksetup to include web, SSH and network services.")
@click.option("--app", "--package", "apps", multiple=True, metavar="NAME",
              help="Select a package instead of the profile. Repeat for several.")
@click.option("--list", "list_items", is_flag=True, help="Show available packages and selection.")
@click.option("--dry-run", is_flag=True, help="Preview the plan offline without running commands.")
@click.option("--no-update", is_flag=True, help="Skip apt-get update.")
@click.option("--sudo", is_flag=True, help="Allow sudo when installing as a non-root user.")
@click.option("--yes", "-y", is_flag=True, help="Confirm installation without prompting.")
@add_interactive_option
def linux_cli(profile, apps, list_items, dry_run, no_update, sudo, yes, interactive) -> None:
    """Install common Ubuntu or Debian software with APT."""
    distro = linux.distribution()
    if not distro and not (list_items or dry_run):
        raise click.ClickException("chatup linux requires Ubuntu or Debian. Use --dry-run to preview.")
    if not distro:
        click.echo("Previewing the Ubuntu catalog on this host.")
    packages = linux.catalog(distro or "ubuntu")
    selected = list(dict.fromkeys(apps)) if apps else [
        name for name in packages if profile == "quicksetup" or name not in linux.SERVICE_PACKAGES
    ]
    unknown = [name for name in selected if name not in packages]
    if unknown:
        raise click.UsageError("Unknown package: " + ", ".join(unknown) + ". See chatup linux --list.")

    def label(name: str) -> str:
        return name + (" (system service)" if name in linux.SERVICE_PACKAGES else "")

    if list_items:
        for name in packages:
            click.echo(f"[{'x' if name in selected else ' '}] {label(name)}")
        return
    mode, can_prompt, force, _, prompt = resolve_interactive_mode(
        interactive, auto_prompt_condition=not apps and not dry_run and not yes,
    )
    abort_if_force_without_tty(force, can_prompt, "Usage: chatup linux [--app NAME] [-i|-I]")
    if prompt:
        selected = ask_checkbox(
            "Select Linux packages to install",
            choices=[create_choice(label(name), name) for name in packages],
            default_values=selected,
            instruction="(Space: toggle, Enter: review selection, Ctrl-C: cancel)",
        )
    if not selected:
        click.echo("No packages selected. Nothing changed.")
        return
    click.echo("Selected packages: " + ", ".join(selected))
    services = sorted(linux.SERVICE_PACKAGES.intersection(selected))
    if services:
        click.echo("These packages may start services or change networking: " + ", ".join(services))
    if {"smartmontools", "lvm2"}.intersection(selected):
        click.echo("Installing disk tools may enable system monitoring services.")
    if dry_run:
        for command in linux.apt_commands(selected, sudo=sudo, update=not no_update):
            click.echo("Would run for missing packages: " + shlex.join(command))
        click.echo("Dry run: no commands executed.")
        return
    if not yes:
        if mode is False or not can_prompt:
            raise click.UsageError("Pass --yes to confirm a non-interactive installation.")
        if not click.confirm("Install the missing packages?", default=False):
            raise click.Abort()
    try:
        installed = linux.install_packages(selected, sudo=sudo, update=not no_update)
    except (OSError, RuntimeError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc
    if installed:
        click.echo("Installed and verified: " + ", ".join(installed))
    else:
        click.echo("All selected packages are already installed.")
