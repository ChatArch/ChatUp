"""Select and install the supported macOS desktop applications."""
from __future__ import annotations

import platform

import click

from chatup.interaction import (
    abort_if_force_without_tty,
    add_interactive_option,
    ask_checkbox,
    create_choice,
    resolve_interactive_mode,
)

from .desktop import _install

DEFAULT_APPS = {"snipaste": "Snipaste", "iterm": "iTerm2", "chrome": "Google Chrome", "blender": "Blender"}
OPTIONAL_APPS = ("obs",)
MACOS_APPS = {**DEFAULT_APPS, "obs": "OBS Studio"}


@click.command(name="macos")
@click.option("--app", "apps", type=click.Choice(list(MACOS_APPS)), multiple=True,
              help="Repeat to select several apps. OBS Studio is opt-in.")
@click.option("--dry-run", is_flag=True, help="Preview selected apps without downloading or installing.")
@click.option("--log-level", type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"], case_sensitive=False), default="INFO")
@add_interactive_option
def macos_cli(apps, dry_run, log_level, interactive) -> None:
    """Install macOS apps. OBS Studio is optional; Blender requires Apple Silicon."""
    if platform.system() != "Darwin":
        raise click.ClickException("chatup macos is supported on macOS only.")
    available = dict(DEFAULT_APPS)
    if platform.machine().lower() not in {"arm64", "aarch64"}:
        available.pop("blender")
    if "blender" in apps and "blender" not in available:
        raise click.ClickException("Blender installation supports Apple Silicon macOS only.")
    selected = list(dict.fromkeys(apps)) if apps else list(available)
    _, can_prompt, force, _, need_prompt = resolve_interactive_mode(
        interactive, auto_prompt_condition=not apps and not dry_run,
    )
    if any(name in apps for name in OPTIONAL_APPS) or need_prompt:
        from chatup.setup.desktop import plan_desktop_install

        for optional in OPTIONAL_APPS:
            if optional not in apps and not need_prompt:
                continue
            try:
                plan_desktop_install(optional)
            except RuntimeError as exc:
                if optional in apps:
                    raise click.ClickException(str(exc)) from exc
            else:
                available[optional] = MACOS_APPS[optional]
    abort_if_force_without_tty(force, can_prompt, "Usage: chatup macos [--app NAME] [-i|-I]")
    if need_prompt:
        selected = ask_checkbox(
            "Select macOS apps to install",
            choices=[create_choice(label, name) for name, label in available.items()],
            default_values=selected,
            instruction="(Space: toggle, Enter: install selected, Ctrl-C: cancel)",
        )
    if not selected:
        click.echo("No apps selected; nothing installed.")
        return
    click.echo("Selected apps: " + ", ".join(MACOS_APPS[name] for name in selected))
    for app in selected:
        _install(app, dry_run=dry_run, log_level=log_level)
