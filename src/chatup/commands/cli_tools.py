"""Standalone non-Homebrew CLI tool installation commands."""
from __future__ import annotations

from pathlib import Path

import click

from chatup.interaction import add_interactive_option


def _run_tool(
    tool: str,
    *,
    version: str | None = None,
    install_dir: Path | None = None,
    dry_run: bool = False,
    force: bool = False,
) -> None:
    from chatup.setup.cli_tools import format_install_result, setup_cli_tool

    try:
        result = setup_cli_tool(
            tool,
            version=version,
            install_dir=install_dir,
            dry_run=dry_run,
            force=force,
        )
    except (OSError, ValueError) as exc:
        raise click.ClickException(str(exc)) from exc
    for line in format_install_result(result):
        click.echo(line)


@click.command(name="ffmpeg")
@click.option("--dry-run", is_flag=True, help="Show the plan without downloading or installing.")
@click.option(
    "--install-dir",
    type=click.Path(path_type=Path, file_okay=False),
    help="Target directory for ffmpeg and ffprobe (default: ~/.local/bin on POSIX).",
)
@click.option("-f", "--force", is_flag=True, help="Replace existing binaries even if already installed.")
@add_interactive_option
def ffmpeg_cli(dry_run: bool, install_dir: Path | None, force: bool, interactive) -> None:
    """Install standalone ffmpeg and ffprobe without Homebrew."""
    del interactive
    _run_tool("ffmpeg", install_dir=install_dir, dry_run=dry_run, force=force)


@click.command(name="git-lfs")
@click.option("--version", default="latest", show_default=True, help="Git LFS release version or 'latest'.")
@click.option("--dry-run", is_flag=True, help="Show the plan without downloading or installing.")
@click.option(
    "--install-dir",
    type=click.Path(path_type=Path, file_okay=False),
    help="Target directory for git-lfs (default: ~/.local/bin on POSIX).",
)
@click.option("-f", "--force", is_flag=True, help="Replace existing binary even if already installed.")
@add_interactive_option
def git_lfs_cli(version: str, dry_run: bool, install_dir: Path | None, force: bool, interactive) -> None:
    """Install official git-lfs binary without Homebrew."""
    del interactive
    _run_tool("git-lfs", version=version, install_dir=install_dir, dry_run=dry_run, force=force)


@click.command(name="tmux")
@click.option("--version", default="latest", show_default=True, help="tmux release version or 'latest'.")
@click.option("--dry-run", is_flag=True, help="Show the plan without downloading or installing.")
@click.option(
    "--install-dir",
    type=click.Path(path_type=Path, file_okay=False),
    help="Target directory for tmux (default: ~/.local/bin on POSIX).",
)
@click.option("-f", "--force", is_flag=True, help="Replace existing binary even if already installed.")
@add_interactive_option
def tmux_cli(version: str, dry_run: bool, install_dir: Path | None, force: bool, interactive) -> None:
    """Install standalone tmux binary (macOS/Linux, no Homebrew)."""
    del interactive
    _run_tool("tmux", version=version, install_dir=install_dir, dry_run=dry_run, force=force)


@click.command(name="ripgrep")
@click.option("--version", default="latest", show_default=True, help="ripgrep release version or 'latest'.")
@click.option("--dry-run", is_flag=True, help="Show the plan without downloading or installing.")
@click.option(
    "--install-dir",
    type=click.Path(path_type=Path, file_okay=False),
    help="Target directory for rg (default: ~/.local/bin on POSIX).",
)
@click.option("-f", "--force", is_flag=True, help="Replace existing binary even if already installed.")
@add_interactive_option
def ripgrep_cli(version: str, dry_run: bool, install_dir: Path | None, force: bool, interactive) -> None:
    """Install official ripgrep (rg) binary without Homebrew."""
    del interactive
    _run_tool("ripgrep", version=version, install_dir=install_dir, dry_run=dry_run, force=force)


@click.command(name="aria2")
@click.option("--version", default="latest", show_default=True, help="aria2 static release tag or 'latest'.")
@click.option("--dry-run", is_flag=True, help="Show the plan without downloading or installing.")
@click.option(
    "--install-dir",
    type=click.Path(path_type=Path, file_okay=False),
    help="Target directory for aria2c (default: ~/.local/bin on Linux).",
)
@click.option("-f", "--force", is_flag=True, help="Replace existing binary even if already installed.")
@add_interactive_option
def aria2_cli(version: str, dry_run: bool, install_dir: Path | None, force: bool, interactive) -> None:
    """Install standalone aria2c binary (Linux/Windows x64, no Homebrew)."""
    del interactive
    _run_tool("aria2", version=version, install_dir=install_dir, dry_run=dry_run, force=force)


@click.command(name="pwgen")
@click.option("--dry-run", is_flag=True, help="Show the plan without downloading or installing.")
@click.option(
    "--install-dir",
    type=click.Path(path_type=Path, file_okay=False),
    help="Target directory for pwgen (default: ~/.local/bin on POSIX).",
)
@click.option("-f", "--force", is_flag=True, help="Replace existing binary even if already installed.")
@add_interactive_option
def pwgen_cli(dry_run: bool, install_dir: Path | None, force: bool, interactive) -> None:
    """Build and install pwgen from official source (macOS/Linux, no Homebrew)."""
    del interactive
    _run_tool("pwgen", install_dir=install_dir, dry_run=dry_run, force=force)
