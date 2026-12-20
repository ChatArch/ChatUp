"""CLI entry points for native desktop app installation."""
from __future__ import annotations

import shlex

import click


def _install(app: str, **kwargs) -> None:
    from chatup.setup.desktop import setup_desktop_app

    try:
        result = setup_desktop_app(app, **kwargs)
    except RuntimeError as exc:
        raise click.ClickException(str(exc)) from exc
    if result["status"] == "planned":
        click.echo(f"{result['app']} install plan ({result['platform']}):")
        if result.get("method") == "windows_msi":
            if "version" in result:
                click.echo(f"Already installed: {result['app']} {result['version']} at {result['path']}")
                click.echo("Would reuse this installation. The following MSI is only for missing installations.")
            else:
                click.echo(f"Expected executable: {result['path']}")
        if "url" in result:
            click.echo(f"Download: {result['url']}")
        if "sha256" in result:
            click.echo(f"SHA-256: {result['sha256']}")
        if "path" in result and result.get("method") != "windows_msi":
            click.echo(f"Install to: {result['path']} (verify publisher signature)")
        if "command" in result:
            click.echo(shlex.join(result["command"]))
        click.echo("Dry run: no download or installation performed.")
        return
    status = "Already installed" if result["status"] == "already_installed" else "Installed"
    click.echo(f"{status}: {result['app']} {result.get('version', '')}".strip())
    if "path" in result:
        click.echo(result["path"])
    elif "binary" in result:
        click.echo(result["binary"])
    click.echo("Installation verified.")
    if result.get("restart_required"):
        click.echo("Windows Installer requires a restart. No restart was initiated.")


@click.command(name="chrome")
@click.option("--dry-run", is_flag=True, help="Show the installation plan without downloading or installing.")
@click.option("--sudo", is_flag=True, help="Allow sudo for Linux system package installation.")
@click.option("--yes", "-y", is_flag=True, help="Accept Windows agreements or Linux package-manager prompts.")
@click.option("--log-level", type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"], case_sensitive=False), default="INFO")
def chrome_cli(**kwargs) -> None:
    """Install regular Google Chrome for macOS, Windows or Linux."""
    _install("chrome", **kwargs)


@click.command(name="snipaste")
@click.option("--dry-run", is_flag=True, help="Show the installation plan without downloading or installing.")
@click.option("--yes", "-y", is_flag=True, help="Accept Windows agreements.")
@click.option("--log-level", type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"], case_sensitive=False), default="INFO")
def snipaste_cli(**kwargs) -> None:
    """Install Snipaste for macOS or Windows."""
    _install("snipaste", **kwargs)


@click.command(name="iterm")
@click.option("--dry-run", is_flag=True, help="Show the installation plan without downloading or installing.")
@click.option("--log-level", type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"], case_sensitive=False), default="INFO")
def iterm_cli(**kwargs) -> None:
    """Install iTerm2 from the official download (macOS only)."""
    _install("iterm", **kwargs)


@click.command(name="wetype")
@click.option("--dry-run", is_flag=True, help="Show the installation plan without downloading or installing.")
@click.option("--log-level", type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"], case_sensitive=False), default="INFO")
def wetype_cli(**kwargs) -> None:
    """Install WeType (微信输入法) from the official download (macOS only)."""
    _install("wetype", **kwargs)
    if not kwargs["dry_run"]:
        click.echo("Enable WeType in System Settings > Keyboard > Text Input > Edit > +.")
        click.echo("If it is not listed, log out and back in, then add it under Chinese, Simplified.")
        click.echo("Default voice shortcuts: hold Fn to talk; Fn+Space starts continuous input.")
        click.echo("Customize these in WeType Settings > Voice Input; allow microphone access when prompted.")


@click.command(name="doubao")
@click.option("--dry-run", is_flag=True, help="Show the installation plan without downloading or installing.")
@click.option("--log-level", type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"], case_sensitive=False), default="INFO")
def doubao_cli(**kwargs) -> None:
    """Install Doubao (豆包) from the official download (macOS only)."""
    _install("doubao", **kwargs)


@click.command(name="uuremote")
@click.option("--dry-run", is_flag=True, help="Preview the signed vendor pkg install without changes.")
@click.option("--sudo", is_flag=True, help="Allow sudo for the vendor's system installer and services.")
@click.option("--log-level", type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"], case_sensitive=False), default="INFO")
def uuremote_cli(**kwargs) -> None:
    """Install signed UU Remote for macOS (requires root for a new installation)."""
    _install("uuremote", **kwargs)
    if not kwargs["dry_run"]:
        click.echo("Sign in yourself; enable remote control and macOS Screen Recording/Accessibility only if needed.")


@click.command(name="cc-switch")
@click.option("--dry-run", is_flag=True, help="Show the installation plan without downloading or installing.")
@click.option("--log-level", type=click.Choice(["DEBUG", "INFO", "WARNING", "ERROR"], case_sensitive=False), default="INFO")
def cc_switch_cli(**kwargs) -> None:
    """Install CC Switch from the official Windows MSI or macOS DMG."""
    _install("cc-switch", **kwargs)
    if not kwargs["dry_run"]:
        click.echo("Sign in and configure providers yourself; CC Switch uses direct mode (local proxy off) by default.")
