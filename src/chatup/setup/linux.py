"""Install a fixed selection of common Ubuntu and Debian packages with APT."""

from __future__ import annotations

import os
import platform
import shlex
import shutil
import subprocess
from collections.abc import Sequence

# RexWzh/QuickSetup-Ubuntu, f8273600, scripts/apts/basic.sh, in source order.
PACKAGES = (
    "vim", "git", "nginx", "curl", "tmux", "zsh", "tree", "pwgen", "ncdu", "smem",
    "make", "gcc", "flex", "bison", "jq", "apache2-utils", "net-tools", "gdebi",
    "openjdk-11-jdk", "antiword", "poppler-utils", "openssh-server", "xclip", "ffmpeg",
    "testdisk", "network-manager", "gddrescue", "lvm2", "sshfs", "smartmontools",
)
SERVICE_PACKAGES = frozenset({"nginx", "openssh-server", "network-manager"})


def distribution() -> str | None:
    if platform.system() != "Linux":
        return None
    try:
        name = platform.freedesktop_os_release().get("ID", "").lower()
    except OSError:
        return None
    return name if name in {"ubuntu", "debian"} else None


def catalog(distro: str) -> tuple[str, ...]:
    if distro == "debian":
        return tuple("default-jdk" if name == "openjdk-11-jdk" else name for name in PACKAGES)
    return PACKAGES


def _missing(packages: Sequence[str]) -> list[str]:
    # dpkg-query returns 1 when some of the requested packages are unknown.
    result = subprocess.run(
        ["dpkg-query", "-W", "-f=${Package}\\t${db:Status-Status}\\n", *packages],
        capture_output=True, text=True,
    )
    if result.returncode not in (0, 1):
        raise RuntimeError(f"dpkg-query failed: {result.stderr.strip()}")
    installed = {line.split("\t")[0] for line in result.stdout.splitlines() if line.endswith("\tinstalled")}
    return [name for name in packages if name not in installed]


def apt_commands(packages: Sequence[str], *, sudo: bool, update: bool) -> list[list[str]]:
    prefix = ["sudo", "apt-get"] if sudo else ["apt-get"]
    commands = [[*prefix, "update"]] if update else []
    commands.append([*prefix, "install", "--no-remove", "--no-upgrade", "-y", *packages])
    return commands


def install_packages(packages: Sequence[str], *, sudo: bool, update: bool) -> list[str]:
    """Install missing catalog packages after CLI confirmation, then verify them."""
    distro = distribution()
    if not distro:
        raise RuntimeError("Package installation requires Ubuntu or Debian.")
    if not packages or set(packages).difference(catalog(distro)):
        raise ValueError("Select one or more packages from the Linux catalog.")
    if not shutil.which("dpkg-query"):
        raise RuntimeError("dpkg-query is required to verify installed packages.")
    missing = _missing(packages)
    if not missing:
        return []
    elevate = os.geteuid() != 0
    if elevate and not sudo:
        raise RuntimeError("Run as root or pass --sudo to install missing packages.")
    if elevate and not shutil.which("sudo"):
        raise RuntimeError("sudo was not found. Run as root to install packages.")
    if not shutil.which("apt-get"):
        raise RuntimeError("apt-get was not found.")
    for command in apt_commands(missing, sudo=elevate, update=update):
        result = subprocess.run(command)
        if result.returncode:
            raise RuntimeError(f"{shlex.join(command)} failed with exit code {result.returncode}.")
    unverified = _missing(packages)
    if unverified:
        raise RuntimeError("Installation could not be verified: " + ", ".join(unverified))
    return missing
