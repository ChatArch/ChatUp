from __future__ import annotations

import os
import re
import shlex
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

import click

from chatup.utils.custom_logger import setup_logger
from chatup.utils.platforming import is_windows, venv_activate_hint, venv_python_path

DEFAULT_PYTHON_VERSION = "3.12"
DEFAULT_VENV_PATH = Path("~/.chatarch/venv")
UV_INSTALLER_URL = "https://astral.sh/uv/install.sh"
UV_WINDOWS_INSTALLER_URL = "https://astral.sh/uv/install.ps1"

# Share ChatUV's markers so switching bootstrap tools replaces the same block.
SHELL_ACTIVATE_BEGIN = "# >>> chatuv activate >>>"
SHELL_ACTIVATE_END = "# <<< chatuv activate <<<"
SHELL_RC_NAMES = (".zshrc", ".bashrc")

logger = setup_logger("setup_uv")


def _configure_logger(log_level: str = "INFO"):
    global logger
    logger = setup_logger("setup_uv", log_level=str(log_level).upper())
    return logger


def _display_command(command: list[str] | tuple[str, ...]) -> str:
    return " ".join(shlex.quote(str(part)) for part in command)


def _run_command(command: list[str], **kwargs) -> subprocess.CompletedProcess[str]:
    click.echo(f"Running: {_display_command(command)}")
    return subprocess.run(command, capture_output=True, text=True, **kwargs)


def _candidate_uv_paths() -> tuple[Path, ...]:
    names = ("uv.exe", "uv") if is_windows() else ("uv",)
    roots = (Path.home() / ".local" / "bin", Path.home() / ".cargo" / "bin")
    return tuple(root / name for root in roots for name in names)


def find_uv() -> str | None:
    uv = shutil.which("uv")
    if uv:
        return uv
    for candidate in _candidate_uv_paths():
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def _uv_installer_command() -> list[str]:
    if is_windows():
        return [
            "powershell",
            "-NoProfile",
            "-ExecutionPolicy",
            "Bypass",
            "-Command",
            f"irm {UV_WINDOWS_INSTALLER_URL} | iex",
        ]
    return ["sh", "-c", f"curl -LsSf {shlex.quote(UV_INSTALLER_URL)} | sh"]


def install_uv_with_official_script() -> str:
    result = _run_command(_uv_installer_command())
    if result.returncode != 0:
        message = (result.stderr or result.stdout or "uv installer failed").strip()
        raise click.ClickException(f"Failed to install uv: {message}")

    uv = find_uv()
    if not uv:
        raise click.ClickException(
            "uv installer finished, but `uv` was not found on PATH or in ~/.local/bin. "
            "Open a new shell or add the installer bin directory to PATH."
        )
    return uv


def ensure_uv_installed() -> str:
    uv = find_uv()
    if uv:
        click.echo(f"uv found: {uv}")
        return uv

    click.echo("uv not found; installing via the official uv installer script.")
    uv = install_uv_with_official_script()
    click.echo(f"uv installed: {uv}")
    return uv


def _venv_python_path(venv_path: Path) -> Path:
    return venv_python_path(venv_path)


def _python_version(python_bin: Path) -> str | None:
    if not python_bin.exists():
        return None
    result = subprocess.run(
        [str(python_bin), "-c", "import sys; print('.'.join(map(str, sys.version_info[:3])))"],
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def _matches_python(current: str | None, requested: str) -> bool:
    return current is not None and (current == requested or current.startswith(requested + "."))


def _venv_has_pip(python_bin: Path) -> bool:
    if not python_bin.exists():
        return False
    result = subprocess.run(
        [str(python_bin), "-m", "pip", "--version"], capture_output=True, text=True
    )
    return result.returncode == 0


def is_chatarch_python_ready(venv_path: Path, python_version: str) -> bool:
    python_bin = _venv_python_path(venv_path)
    current_version = _python_version(python_bin)
    return _matches_python(current_version, python_version) and _venv_has_pip(python_bin)


def _check_recreation_target(target: Path) -> None:
    """Never clear an unrelated directory, a symlink or an in-use Python environment."""
    if target.is_symlink():
        raise click.ClickException(f"Refusing to recreate a symlink: {target}")
    if not target.exists():
        return
    resolved = target.resolve()
    home = Path.home()
    protected = [Path(sys.prefix), Path(sys.base_prefix), home, home / ".chatarch", Path.cwd()]
    for name in ("VIRTUAL_ENV", "CHATARCH_HOME"):
        if os.environ.get(name):
            protected.append(Path(os.environ[name]).expanduser())
    if any(path.resolve().is_relative_to(resolved) for path in protected):
        raise click.ClickException(f"Refusing to clear an active environment or protected directory: {target}")
    if not (target / "pyvenv.cfg").is_file():
        raise click.ClickException(f"Refusing to clear a non-virtual environment directory: {target}")


def _venv_commands(
    uv_bin: str, venv_path: Path, python_version: str, force: bool
) -> tuple[list[str] | None, list[str]]:
    command = [uv_bin, "venv", "--python", python_version, "--seed"]
    if force:
        # uv's own --force would also allow deleting a non-venv directory.
        command.append("--clear")
    elif venv_path.exists():
        command.append("--allow-existing")
    command.append(str(venv_path))
    # An explicit install always targets uv-managed Python. Let uv venv resolve
    # the requested version itself when Windows is using a system interpreter.
    if is_windows() and (
        os.environ.get("UV_PYTHON_PREFERENCE") in {"system", "only-system"}
        or os.environ.get("UV_PYTHON_DOWNLOADS") == "never"
    ):
        return None, command
    return [uv_bin, "python", "install", python_version], command


def create_chatarch_python_env(
    uv_bin: str, venv_path: Path, python_version: str, *, force: bool = False
) -> None:
    install, command = _venv_commands(uv_bin, venv_path, python_version, force)
    if install is not None:
        install_result = _run_command(install)
        if install_result.returncode != 0:
            message = (install_result.stderr or install_result.stdout).strip()
            raise click.ClickException(f"Failed to install Python {python_version} via uv: {message}")

    if force:
        # Downloading Python may take a while. Check again just before clearing.
        _check_recreation_target(venv_path)
    venv_result = _run_command(command)
    if venv_result.returncode != 0:
        message = (venv_result.stderr or venv_result.stdout).strip()
        raise click.ClickException(f"Failed to create ChatArch Python env at {venv_path}: {message}")


def _upsert_activation_block(text: str, block: str) -> str:
    lines = text.splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == SHELL_ACTIVATE_BEGIN]
    ends = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == SHELL_ACTIVATE_END]
    if starts or ends:
        if len(starts) != 1 or len(ends) != 1 or starts[0] >= ends[0]:
            raise ValueError("Incomplete or duplicate activation block; repair the marked block first")
        return "".join(lines[:starts[0]]) + block + "".join(lines[ends[0] + 1:])
    separator = "" if not text else ("\n" if text.endswith("\n") else "\n\n")
    return text + separator + block


def _atomic_write_rc(rc_path: Path, text: str) -> None:
    # Replace the resolved target, not a dotfiles symlink itself.
    target = rc_path.resolve(strict=True)
    mode = stat.S_IMODE(target.stat().st_mode)
    fd, name = tempfile.mkstemp(prefix=f".{target.name}.chatup-", dir=target.parent)
    temporary = Path(name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="") as rc:
            rc.write(text)
            rc.flush()
            temporary.chmod(mode)
            os.fsync(rc.fileno())
        os.replace(temporary, target)
    finally:
        temporary.unlink(missing_ok=True)


def configure_shell_activation(venv_path: Path, *, home: Path | None = None) -> dict[str, Any]:
    """Update existing Bash/Zsh rc files without creating missing ones.

    Reuse ChatUV's managed markers; preserve all text outside the block and
    leave unchanged files untouched. Paths are absolute and shell-quoted.
    """
    result: dict[str, Any] = {"updated": [], "unchanged": [], "missing": [], "skipped": False}
    if is_windows():
        click.echo("Shell activation update is skipped on Windows.")
        result["skipped"] = True
        return result

    activate = shlex.quote(str(venv_path.expanduser().absolute() / "bin" / "activate"))
    block = "\n".join((
        SHELL_ACTIVATE_BEGIN,
        "# Managed by ChatUV / ChatUp. Remove this block to stop auto-activation.",
        f"if [ -f {activate} ]; then",
        f"  source {activate}",
        "fi",
        SHELL_ACTIVATE_END,
        "",
    ))
    home_path = Path(home).expanduser() if home is not None else Path.home()
    for name in SHELL_RC_NAMES:
        rc_path = home_path / name
        if not rc_path.is_file():
            result["missing"].append(str(rc_path))
            continue
        try:
            with rc_path.open("r", encoding="utf-8", newline="") as rc:
                text = rc.read()
            updated = _upsert_activation_block(text, block)
            if updated == text:
                result["unchanged"].append(str(rc_path))
                continue
            _atomic_write_rc(rc_path, updated)
        except (OSError, ValueError) as exc:
            raise click.ClickException(f"Cannot update shell activation block in {rc_path}: {exc}") from exc
        result["updated"].append(str(rc_path))
        click.echo(f"Updated shell activation: {rc_path}")
    if not result["updated"] and not result["unchanged"]:
        click.echo("No existing shell rc file found; skipped auto-activation update.")
    return result


def _preview_setup(
    uv_bin: str | None, target: Path, python_version: str, force: bool, shell_activate: bool
) -> dict[str, Any]:
    click.echo("Dry run: no commands will run and no files will be changed.")
    if not uv_bin:
        click.echo(f"Would run: {_display_command(_uv_installer_command())}")
        uv_bin = "uv"
    if target.exists() and not force:
        click.echo("Would reuse a matching environment with pip. Repair only if pip is missing.")
    for command in _venv_commands(uv_bin, target, python_version, force):
        if command is not None:
            click.echo(f"Would run: {_display_command(command)}")
    if not shell_activate:
        click.echo("Shell auto-activation disabled.")
    elif is_windows():
        click.echo("Shell activation update is skipped on Windows.")
    else:
        for name in SHELL_RC_NAMES:
            rc = Path.home() / name
            if rc.is_file():
                click.echo(f"Would update shell activation in {rc}")
    return {
        "uv": uv_bin,
        "venv": str(target),
        "python": str(_venv_python_path(target)),
        "python_version": python_version,
        "status": "dry-run",
        "activation": None,
    }


def setup_uv(
    venv: str | None = None,
    python_version: str = DEFAULT_PYTHON_VERSION,
    force: bool = False,
    log_level: str = "INFO",
    *,
    shell_activate: bool = True,
    uv_path: str | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    _configure_logger(log_level)
    home = os.environ.get("CHATARCH_HOME")
    default = Path(home) / "venv" if home else DEFAULT_VENV_PATH
    target = Path(venv or default).expanduser().absolute()
    python_version = str(python_version).strip()
    if not re.fullmatch(r"3\.(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*))?", python_version):
        raise click.ClickException("Use a Python version such as 3.12 or 3.12.13.")

    if force:
        _check_recreation_target(target)
    if uv_path is not None:
        uv_bin = shutil.which(os.path.expanduser(uv_path))
        if not uv_bin:
            raise click.ClickException(f"Requested uv binary was not found or executable: {uv_path}")
    else:
        uv_bin = find_uv() if dry_run else ensure_uv_installed()
    click.echo(f"ChatArch Python env: {target}")
    click.echo(f"Requested Python: {python_version}")
    if dry_run:
        return _preview_setup(uv_bin, target, python_version, force, shell_activate)

    if not force and is_chatarch_python_ready(target, python_version):
        click.echo("ChatArch Python environment already ready.")
        activation = configure_shell_activation(target) if shell_activate else None
        return {
            "uv": uv_bin,
            "venv": str(target),
            "python": str(_venv_python_path(target)),
            "python_version": python_version,
            "status": "ready",
            "activation": activation,
        }

    if target.exists() and not force:
        current_version = _python_version(_venv_python_path(target))
        if current_version is None:
            raise click.ClickException(
                f"Target path exists but is not a Python virtual environment: {target}. "
                "Choose another --venv path."
            )
        if not _matches_python(current_version, python_version):
            raise click.ClickException(
                f"Existing ChatArch Python env at {target} uses Python {current_version}, "
                f"but Python {python_version} was requested. Pass --force to recreate it "
                "or choose another --venv path."
            )
        click.echo("ChatArch Python environment exists but pip is missing; seeding pip with uv.")
    elif target.exists() and force:
        click.echo("Recreating existing ChatArch Python environment with uv.")
    else:
        click.echo("ChatArch Python environment not found; creating it with uv.")

    create_chatarch_python_env(uv_bin, target, python_version, force=force)

    if not is_chatarch_python_ready(target, python_version):
        raise click.ClickException(
            f"ChatArch Python env was created at {target}, but Python {python_version} with pip was not verified."
        )

    activation = configure_shell_activation(target) if shell_activate else None
    python_bin = _venv_python_path(target)
    click.echo(f"ChatArch Python environment ready: {target}")
    click.echo(f"Activate with: {venv_activate_hint(target)}")
    click.echo(f"Verified pip: {python_bin} -m pip --version")
    return {
        "uv": uv_bin,
        "venv": str(target),
        "python": str(python_bin),
        "python_version": python_version,
        "status": "created",
        "activation": activation,
    }
