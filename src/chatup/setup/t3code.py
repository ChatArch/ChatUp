"""Install the standalone t3 launcher with the verified upstream bootstrapper."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import platform
import re
import signal
import subprocess
import tempfile
from typing import Any
import urllib.request


T3CODE_VERSION = "0.1.16"
INSTALLER_URL = f"https://raw.githubusercontent.com/pingdotgg/t3code/v{T3CODE_VERSION}/scripts/install.sh"
INSTALLER_SHA256 = "75c20796ae20c569d5b33c9b28a06b7051db98092ca7d19d665384b04b7f8d33"


def plan_t3code_cli_install() -> dict[str, Any]:
    """Plan without creating files, running a command or using the network."""
    system, machine = platform.system(), platform.machine().lower()
    if system not in {"Darwin", "Linux"}:
        raise RuntimeError(f"T3 Code CLI installer supports macOS and Linux only; current platform: {system}.")
    if machine not in {"arm64", "aarch64", "x86_64", "amd64"}:
        raise RuntimeError(f"Unsupported T3 Code CLI architecture: {machine}.")
    binary = Path.home() / ".local" / "bin" / "t3"
    reuse_only = system == "Darwin" and machine in {"x86_64", "amd64"}
    if reuse_only and not binary.is_file():
        raise RuntimeError("No standalone t3 for Intel Macs. Run chatup t3code desktop and open T3 Code once.")
    return {
        "app": "T3 Code CLI", "platform": system, "binary": str(binary),
        "url": INSTALLER_URL, "sha256": INSTALLER_SHA256,
        "download_version": T3CODE_VERSION, "reuse_only": reuse_only,
        "existing": binary.exists() or binary.is_symlink(),
    }


def _verify(binary: Path) -> str:
    if not binary.is_file() or not os.access(binary, os.X_OK):
        raise RuntimeError(f"Missing or non-executable T3 Code launcher: {binary}.")
    result = subprocess.run(
        [str(binary), "--version"], capture_output=True, text=True,
        encoding="utf-8", errors="replace", timeout=30, check=False,
    )
    version = re.fullmatch(r"t3 v(\d+\.\d+\.\d+(?:[-+][\w.-]+)?)", result.stdout.strip())
    if result.returncode or not version:
        raise RuntimeError(f"Cannot verify T3 Code CLI version at {binary}.")
    return version.group(1)


def _run_installer(script: Path, env: dict[str, str], timeout: int = 600) -> None:
    # Do not expose signed download URLs from the installer's diagnostics.
    with subprocess.Popen(
        ["/bin/sh", str(script)], env=env, start_new_session=True,
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    ) as process:
        try:
            code = process.wait(timeout=timeout)
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            # The POSIX installer starts curl/wget in the background.
            try:
                os.killpg(process.pid, signal.SIGTERM)
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            raise
    if code:
        raise RuntimeError(f"T3 Code installer failed (exit {code}).")


def _install(binary: Path) -> None:
    # The vendor script can replace incomplete version directories. Preserve them
    # and never let ambient mirror or channel settings change the pinned source.
    home = Path.home() / ".t3"
    runtime = home / "runtime" / "versions" / T3CODE_VERSION
    if runtime.exists() or runtime.is_symlink():
        marker = runtime / ".install-complete"
        if (runtime.is_symlink() or not marker.is_file()
                or marker.read_bytes() not in (T3CODE_VERSION.encode(), f"{T3CODE_VERSION}\n".encode())
                or _verify(runtime / "t3") != T3CODE_VERSION):
            raise RuntimeError(f"Refusing to replace the existing T3 Code runtime at {runtime}.")

    request = urllib.request.Request(INSTALLER_URL, headers={"User-Agent": "ChatUp T3 Code installer"})
    with urllib.request.urlopen(request, timeout=60) as response:
        if not response.url.startswith("https://"):
            raise RuntimeError("T3 Code installer requires HTTPS.")
        payload = response.read(1024 * 1024)
    if hashlib.sha256(payload).hexdigest() != INSTALLER_SHA256:
        raise RuntimeError("T3 Code installer SHA-256 verification failed.")

    cache = Path(os.environ.get("CHATARCH_HOME", Path.home() / ".chatarch")).expanduser() / "cache" / "t3code"
    cache.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="install-", dir=cache) as work:
        script = Path(work) / "install.sh"
        script.write_bytes(payload)
        env = {k: v for k, v in os.environ.items() if not k.startswith("T3CODE_")}
        env.update(T3CODE_VERSION=T3CODE_VERSION, T3CODE_HOME=str(home), T3CODE_INSTALL_BIN_DIR=str(binary.parent))
        if binary.exists() or binary.is_symlink():
            raise RuntimeError(f"Refusing to overwrite a newly created launcher at {binary}.")
        # Upstream checks the archive against the pinned release's SHA256SUMS.
        _run_installer(script, env)


def setup_t3code_cli(*, dry_run: bool = False) -> dict[str, Any]:
    """Verify an existing launcher or install the pinned standalone CLI."""
    plan = plan_t3code_cli_install()
    if dry_run:
        return {**plan, "status": "planned", "verified": False}
    binary = Path(plan["binary"])
    try:
        existing = plan["existing"] or plan["reuse_only"]
        if not existing:
            _install(binary)
        version = _verify(binary)
        if not existing and version != T3CODE_VERSION:
            raise RuntimeError(f"Unexpected installed T3 Code CLI version: {version}.")
        status = "already_installed" if existing else "installed"
        return {**plan, "status": status, "verified": True, "version": version}
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise RuntimeError(f"T3 Code CLI installation or verification failed: {exc}") from exc
