"""Install T3 Code from its official desktop and CLI distributions."""
from __future__ import annotations

import platform
import shutil
from pathlib import Path

import click


@click.group(name="t3code", invoke_without_command=True)
@click.option("--dry-run", is_flag=True, help="Preview without downloading or installing.")
@click.option("--yes", "-y", is_flag=True, help="Accept Windows package and source agreements.")
@click.pass_context
def t3code_cli(ctx, dry_run, yes) -> None:
    """Install T3 Code. Defaults to Desktop on macOS/Windows and CLI on Linux."""
    ctx.obj = {"dry_run": dry_run, "yes": yes}
    if ctx.invoked_subcommand is None:
        ctx.invoke(cli_install if platform.system() == "Linux" else desktop_install)


@t3code_cli.command(name="desktop")
@click.option("--dry-run", is_flag=True, help="Preview without downloading or installing.")
@click.option("--yes", "-y", is_flag=True, help="Accept Windows package and source agreements.")
@click.option("--log-level", type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"], case_sensitive=False), default="INFO")
@click.pass_obj
def desktop_install(options, dry_run, yes, log_level) -> None:
    """Install T3 Code Desktop on macOS or Windows."""
    from chatup.commands.desktop import _install

    dry_run = dry_run or options["dry_run"]
    yes = yes or options["yes"]
    _install("t3code", dry_run=dry_run, yes=yes, log_level=log_level)
    if not dry_run:
        click.echo("Open T3 Code once to set up the bundled t3 command. Then run t3 app . in a project.")


@t3code_cli.command(name="cli")
@click.option("--dry-run", is_flag=True, help="Preview without downloading or installing.")
@click.pass_obj
def cli_install(options, dry_run) -> None:
    """Install or verify the standalone t3 command on macOS or Linux."""
    from chatup.setup.t3code import setup_t3code_cli

    dry_run = dry_run or options["dry_run"]
    if not dry_run:
        click.echo("Checking the t3 launcher and installing it if missing...")
    try:
        result = setup_t3code_cli(dry_run=dry_run)
    except RuntimeError as exc:
        raise click.ClickException(str(exc)) from exc
    if result["status"] == "planned":
        click.echo(f"T3 Code CLI install plan ({result['platform']}):")
        if result.get("reuse_only") or result.get("existing"):
            click.echo(f"Verify existing launcher: {result['binary']}")
        else:
            click.echo(f"Installer: {result['url']}")
            click.echo(f"SHA-256: {result['sha256']}")
            click.echo(f"Install to: {result['binary']}")
        click.echo("Dry run: no download or installation performed.")
        return
    status = "Already installed" if result["status"] == "already_installed" else "Installed"
    click.echo(f"{status}: T3 Code CLI {result['version']}")
    click.echo(result["binary"])
    if shutil.which("t3") == result["binary"]:
        click.echo("Installation verified. Run t3 --help for usage.")
    else:
        click.echo(f"Installation verified. Use the path above or add {Path(result['binary']).parent} to PATH.")
