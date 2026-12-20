"""Install selected Windows packages from the WinGet community source."""

from __future__ import annotations

import platform
import shutil
import subprocess


CATALOG: dict[str, str] = {
    "git": "Git.Git",
    "7zip": "7zip.7zip",
    "ripgrep": "BurntSushi.ripgrep.MSVC",
    "vscode": "Microsoft.VisualStudioCode",
    "terminal": "Microsoft.WindowsTerminal",
    "powershell": "Microsoft.PowerShell",
    "everything": "voidtools.Everything",
    "powertoys": "Microsoft.PowerToys",
    "notepad++": "Notepad++.Notepad++",
}
DEFAULT_PACKAGES: tuple[str, ...] = ("git", "7zip", "terminal")
_NO_APPLICATIONS_FOUND = 0x8A150014


def supported(system: str | None = None, machine: str | None = None) -> bool:
    return (system or platform.system()) == "Windows" and (machine or platform.machine()).lower() in {
        "amd64", "x86_64", "x64", "arm64", "aarch64",
    }


def _selector(package: str) -> list[str]:
    if package not in CATALOG:
        raise ValueError(f"Unknown Windows package: {package}")
    return [
        "--id", CATALOG[package], "--exact", "--source", "winget",
        "--disable-interactivity", "--accept-source-agreements",
    ]


def install_command(package: str) -> list[str]:
    """Preview the exact command used after the caller obtains consent."""
    return [
        "winget", "install", *_selector(package),
        "--silent", "--no-upgrade", "--accept-package-agreements",
    ]


def _run(command: list[str], package: str) -> subprocess.CompletedProcess[str]:
    action = command[1]
    try:
        result = subprocess.run(
            command, stdin=subprocess.DEVNULL, capture_output=True,
            encoding="utf-8", errors="replace", timeout=120 if action == "list" else 1800,
        )
    except subprocess.TimeoutExpired as exc:
        raise RuntimeError(f"WinGet {action} timed out for {CATALOG[package]}.") from exc

    # Windows HRESULTs can surface as signed or unsigned exit codes.
    code = result.returncode & 0xFFFFFFFF
    if code and not (action == "list" and code == _NO_APPLICATIONS_FOUND):
        raise RuntimeError(
            f"WinGet {action} failed for {CATALOG[package]} (0x{code:08X}). "
            "Check WinGet and the winget source."
        )
    return result


def _installed(executable: str, package: str) -> bool:
    result = _run([executable, "list", *_selector(package)], package)
    if result.returncode:
        return False
    # Avoid depending on localized column headings or matching a similarly named package.
    if CATALOG[package] not in result.stdout.split():
        raise RuntimeError(f"Cannot confirm WinGet list result for {CATALOG[package]}.")
    return True


def install_packages(packages: list[str]) -> list[str]:
    """Install and verify missing packages after explicit consent from the caller."""
    commands = {name: install_command(name) for name in dict.fromkeys(packages)}
    if not commands:
        return []
    if not supported():
        raise RuntimeError("Windows packages require Windows x64 or ARM64.")
    executable = shutil.which("winget.exe")
    if not executable:
        raise RuntimeError("WinGet is required. Install App Installer from https://aka.ms/getwinget")

    installed = []
    for name, command in commands.items():
        if _installed(executable, name):
            continue
        _run([executable, *command[1:]], name)
        if not _installed(executable, name):
            raise RuntimeError(f"WinGet verification failed for {CATALOG[name]} after installation.")
        installed.append(name)
    return installed
