"""Native desktop installers for Windows, macOS and Linux."""
from __future__ import annotations

import logging
import hashlib
import base64
import json
import os
from pathlib import Path
import platform
import plistlib
import re
import shutil
import subprocess
import tempfile
from typing import Any
import urllib.request

from chatup.runtime._managed_artifact import safe_extract_zip, sha256_file
from chatup.setup import windows_cc_switch
from chatup.setup.t3code import T3CODE_VERSION
from chatup.utils.custom_logger import setup_logger

logger = logging.getLogger(__name__)
_T3_DMG = f"https://github.com/pingdotgg/t3code/releases/download/v{T3CODE_VERSION}/T3-Code-{T3CODE_VERSION}"
_OBS_VERSION = "33.1.0"
_OBS_RELEASE = f"https://github.com/obsproject/obs-studio/releases/download/{_OBS_VERSION}"

MAC_APPS = {
    "t3code": {
        "app": "T3 Code",
        "winget_id": "T3Tools.T3Code",
        "bundle": "T3 Code (Beta).app",
        "bundle_id": "com.t3tools.t3code",
        "team_id": "ARK85ZXQ4Z",
        "url": f"{_T3_DMG}-arm64.dmg",
        "architecture_urls": {
            "arm64": f"{_T3_DMG}-arm64.dmg",
            "x86_64": f"{_T3_DMG}-x64.dmg",
        },
        "architecture_sha256": {
            "arm64": "d4225bddd776ae8bb5fa1bde427b5289a15313f2bda5cba86378a24942c3a9e6",
            "x86_64": "b57c5daeef1161302fd9de5c6b1c44ad06640fa2154c51073429292456728480",
        },
        "format": "dmg",
        "download_version": T3CODE_VERSION,
        "minimum_macos": "13.0",
        "notarized": True,
    },
    "obs": {
        "app": "OBS Studio",
        "bundle": "OBS.app",
        "bundle_id": "com.obsproject.obs-studio",
        "team_id": "2MMRE5MTB8",
        "url": f"{_OBS_RELEASE}/OBS-Studio-{_OBS_VERSION}-macOS-Apple.dmg",
        "architecture_urls": {
            "arm64": f"{_OBS_RELEASE}/OBS-Studio-{_OBS_VERSION}-macOS-Apple.dmg",
            "x86_64": f"{_OBS_RELEASE}/OBS-Studio-{_OBS_VERSION}-macOS-Intel.dmg",
        },
        "architecture_sha256": {
            "arm64": "c881f919b9f5e44f5021828828f519ee7d08f4a1b3bf86a42c5495f306aa33a2",
            "x86_64": "44f0ffbff2dab3c8f77360498943d6fcb7c608a9f501298dc10e55727794dfa3",
        },
        "format": "dmg",
        "download_version": _OBS_VERSION,
        "minimum_macos": "13.0",
        "notarized": True,
    },
    "gemini": {
        "app": "Gemini",
        "bundle": "Gemini.app",
        "bundle_id": "com.google.GeminiMacOS",
        "team_id": "EQHXZ8M8AV",
        # Official native Gemini app, separate from Antigravity App and agy.
        "url": "https://gemini.google/download/mac/",
        "format": "dmg",
        "architectures": ("arm64", "aarch64"),
        "minimum_macos": "15.0",
        "notarized": True,
    },
    "antigravity": {
        "app": "Antigravity App",
        "bundle": "Antigravity.app",
        "bundle_id": "com.google.antigravity",
        "team_id": "EQHXZ8M8AV",
        # Antigravity App from https://antigravity.google/download, not the IDE.
        "url": "https://storage.googleapis.com/antigravity-public/antigravity-hub/2.36.0-5596661662220288/darwin-arm/Antigravity.dmg",
        "architecture_urls": {
            "arm64": "https://storage.googleapis.com/antigravity-public/antigravity-hub/2.36.0-5596661662220288/darwin-arm/Antigravity.dmg",
            "x86_64": "https://storage.googleapis.com/antigravity-public/antigravity-hub/2.36.0-5596661662220288/darwin-x64/Antigravity.dmg",
        },
        "format": "dmg",
        "download_version": "2.36.0",
        "minimum_macos": "13.0",
        "notarized": True,
    },
    "chrome": {
        "app": "Google Chrome",
        "winget_id": "Google.Chrome.EXE",
        "winget_scope": "user",
        "bundle": "Google Chrome.app",
        "bundle_id": "com.google.Chrome",
        "team_id": "EQHXZ8M8AV",
        "url": "https://dl.google.com/chrome/mac/universal/stable/GGRO/googlechrome.dmg",
        "format": "dmg",
    },
    "chatgpt": {
        "app": "ChatGPT (includes Codex)",
        "bundle": "ChatGPT.app",
        "bundle_id": "com.openai.codex",
        "team_id": "2DC432GLL2",
        # Official native installer sources used by `codex app`.
        "url": "https://persistent.oaistatic.com/codex-app-prod/Codex.dmg",
        "architecture_urls": {
            "arm64": "https://persistent.oaistatic.com/codex-app-prod/Codex.dmg",
            "x86_64": "https://persistent.oaistatic.com/codex-app-prod/Codex-latest-x64.dmg",
        },
        "format": "dmg",
        "minimum_macos": "13.0",
        "notarized": True,
    },
    "iterm": {
        "app": "iTerm2",
        "bundle": "iTerm.app",
        "bundle_id": "com.googlecode.iterm2",
        "team_id": "H7V7XYVQ7D",
        "url": "https://iterm2.com/downloads/stable/latest",
        "format": "zip",
    },
    "snipaste": {
        "app": "Snipaste",
        "winget_id": "liule.Snipaste",
        "bundle": "Snipaste.app",
        "bundle_id": "com.Snipaste",
        "team_id": "NGTL73P583",
        "url": "https://dl.snipaste.com/mac",
        "format": "dmg",
    },
    "blender": {
        "app": "Blender",
        "bundle": "Blender.app",
        "bundle_id": "org.blenderfoundation.blender",
        "team_id": "68UA947AUU",
        "url": "https://download.blender.org/release/Blender5.2/blender-5.2.2-macos-arm64.dmg",
        "format": "dmg",
        "architectures": ("arm64", "aarch64"),
        "download_version": "5.2.2",
        "sha256": "dc4125399b8bfefe283cc1624d6cfc7809d1cac20ace51072127eb371f31f210",
        "notarized": True,
    },
    "wetype": {
        "app": "WeType (微信输入法)",
        "bundle": "WeType.app",
        "bundle_id": "com.tencent.inputmethod.wetype",
        "team_id": "88L2Q4487U",
        # Payload advertised by https://z.weixin.qq.com/ via its InstallInfo.
        "url": "https://download.weread.qq.com/app/wxkb/mac/3.0.0/WeType_3.0.0_670.zip",
        "format": "zip",
        "download_version": "3.0.0",
        "notarized": True,
    },
    "doubao": {
        "app": "Doubao (豆包)",
        "bundle": "Doubao.app",
        "bundle_id": "com.bot.pc.doubao",
        "team_id": "96L78H6LMH",
        # Pinned release advertised by the official site's saman_update_address:
        # https://www.doubao.com/service/settings/v3/?device_platform=web&brand=doubao&aid=582465
        "url": "https://lf-flow-web-cdn.doubao.com/obj/flow-doubao/doubao_pc/2.34.6/Doubao_universal_2.34.6.dmg",
        "architecture_urls": {
            "arm64": "https://lf-flow-web-cdn.doubao.com/obj/flow-doubao/doubao_pc/2.34.6/Doubao_Arm64_2.34.6.dmg",
            "x86_64": "https://lf-flow-web-cdn.doubao.com/obj/flow-doubao/doubao_pc/2.34.6/Doubao_X64_2.34.6.dmg",
        },
        "format": "dmg",
        "download_version": "2.34.6",
        "minimum_macos": "12.0",
        "notarized": True,
    },
    "uuremote": {
        "app": "UU Remote (网易UU远程)",
        "bundle": "UURemote.app",
        "bundle_id": "com.netease.uuremote",
        "team_id": "PU9BNSBJW7",
        # The official download endpoint supplies a short-lived signed CDN URL.
        "url": "https://api.nrd.nie.163.com/api/v1/release/dl/4?channel=gwqd",
        "format": "pkg",
        "download_version": "4.46.0",
        "sha256": "e347e1dfd57566934ae881f58f09fdd6ab1afae7f521cbfff3aa27a46a6c9560",
        "minimum_macos": "11.0",
        "notarized": True,
    },
    "cc-switch": {
        "app": "CC Switch",
        "bundle": "CC Switch.app",
        "bundle_id": "com.ccswitch.desktop",
        "team_id": "R8UR22V2F9",
        # Official universal DMG from https://github.com/farion1231/cc-switch/releases
        "url": "https://github.com/farion1231/cc-switch/releases/download/v4.0.58/CC-Switch-v4.0.58-macOS.dmg",
        "format": "dmg",
        "download_version": "4.0.58",
        "sha256": "7675b661c2d4d519ae762e3b070e3dedb71b367172eb8d2b571365ff42b4b536",
        "minimum_macos": "12.0",
        "notarized": True,
    },
}
LINUX_PACKAGES = {
    "apt-get": ("deb", ["install"]),
    "dnf": ("rpm", ["install"]),
    "yum": ("rpm", ["install"]),
    "zypper": ("rpm", ["install"]),
}


def _mac_app_dirs() -> tuple[Path, Path]:
    return Path("/Applications"), Path.home() / "Applications"


def _mac_input_method_dirs() -> tuple[Path, Path]:
    return Path("/Library/Input Methods"), Path.home() / "Library" / "Input Methods"


def _is_root() -> bool:
    return hasattr(os, "geteuid") and os.geteuid() == 0


def _mac_version(value: str) -> tuple[int, ...]:
    parts = tuple(int(part) for part in value.split("."))
    return parts + (0,) * max(0, 3 - len(parts))


def plan_desktop_install(app: str, *, sudo: bool = False, yes: bool = False) -> dict[str, Any]:
    """Describe the current platform's installation without writes or processes."""
    spec = MAC_APPS[app]
    system = platform.system()
    plan = {"app": spec["app"], "platform": system}
    if system != "Darwin" and app in {"gemini", "antigravity", "chatgpt", "iterm", "blender", "wetype", "doubao", "uuremote", "obs"}:
        raise RuntimeError(f"{spec['app']} is supported on macOS only; current platform: {system}.")
    if system not in {"Darwin", "Windows"} and app in {"snipaste", "cc-switch", "t3code"}:
        raise RuntimeError(f"{spec['app']} is supported on macOS and Windows only; current platform: {system}.")
    if system == "Darwin":
        if platform.machine().lower() not in {"arm64", "aarch64", "x86_64", "amd64"}:
            raise RuntimeError(f"Unsupported macOS architecture: {platform.machine()}.")
        if spec.get("architectures") and platform.machine().lower() not in spec["architectures"]:
            raise RuntimeError(f"{spec['app']} installation supports Apple Silicon macOS only; current architecture: {platform.machine()}.")
        minimum = spec.get("minimum_macos")
        current = platform.mac_ver()[0]
        if minimum and current and _mac_version(current) < _mac_version(minimum):
            raise RuntimeError(f"{spec['app']} requires macOS {minimum} or later; current: {current}.")
        if spec.get("architecture_urls"):
            machine = platform.machine().lower()
            architecture = "arm64" if machine in {"arm64", "aarch64"} else "x86_64"
            spec = {**spec, "url": spec["architecture_urls"][architecture]}
            if spec.get("architecture_sha256"):
                spec["sha256"] = spec["architecture_sha256"][architecture]
        directories = _mac_input_method_dirs() if app == "wetype" else _mac_app_dirs()
        existing = next((d / spec["bundle"] for d in directories
                         if (d / spec["bundle"]).exists() or (d / spec["bundle"]).is_symlink()), None)
        directory = directories[0] if app == "uuremote" or os.access(directories[0], os.W_OK) else directories[1]
        return {**plan, **spec, "method": "macos_pkg" if app == "uuremote" else "macos",
                "path": str(existing or directory / spec["bundle"]), "sudo": sudo}
    if system == "Windows":
        if app == "cc-switch":
            return {**plan, **windows_cc_switch.plan_msi(platform.machine())}
        if app == "t3code" and platform.machine().lower() not in {"x86_64", "amd64", "x64", "arm64", "aarch64"}:
            raise RuntimeError(f"Unsupported T3 Code Windows architecture: {platform.machine()}.")
        package_id = spec.get("winget_id")
        if not package_id:
            raise RuntimeError(f"{spec['app']} is supported on macOS only; current platform: {system}.")
        selector = ["--id", package_id, "--exact", "--source", "winget", "--disable-interactivity"]
        command = ["winget", "install", *selector, "--silent", "--no-upgrade"]
        if spec.get("winget_scope"):
            command += ["--scope", spec["winget_scope"]]
        verify = ["winget", "list", *selector]
        if yes:
            command += ["--accept-package-agreements", "--accept-source-agreements"]
            verify += ["--accept-source-agreements"]
        return {
            **plan,
            "method": "winget",
            "winget_id": package_id,
            "command": command,
            "verify_command": verify,
        }
    if system == "Linux":
        if platform.machine().lower() not in {"x86_64", "amd64"}:
            raise RuntimeError("Google Chrome for Linux requires x86_64; Google does not provide a Linux ARM package.")
        manager = next((name for name in LINUX_PACKAGES if shutil.which(name)), None)
        if not manager:
            raise RuntimeError("Google Chrome requires apt-get, dnf, yum or zypper on Linux. See https://www.google.com/chrome/.")
        extension, action = LINUX_PACKAGES[manager]
        filename = f"google-chrome-stable_current_{'amd64' if extension == 'deb' else 'x86_64'}.{extension}"
        command = [manager]
        if manager == "zypper" and yes:
            command += ["--non-interactive"]
        command += action
        if manager != "zypper" and yes:
            command += ["-y"]
        command += ["{package}"]
        if sudo and not _is_root():
            command.insert(0, "sudo")
        return {**plan, "method": "linux", "manager": manager, "command": command,
                "url": f"https://dl.google.com/linux/direct/{filename}", "filename": filename}
    raise RuntimeError(f"Google Chrome installation is not supported on {system}.")


def _run(command: list[str], *, capture: bool = True, timeout: int = 1800, check: bool = True):
    logger.debug("Running: %s", command)
    result = subprocess.run(
        command, capture_output=capture, text=True, encoding="utf-8", errors="replace",
        timeout=timeout, check=False,
    )
    if check and result.returncode:
        detail = (result.stderr or result.stdout or "See installer output.").strip()
        raise RuntimeError(f"{Path(command[0]).name} failed (exit {result.returncode}): {detail[-2000:]}")
    return result


def _download(url: str, destination: Path) -> None:
    logger.info("Downloading %s", url)
    request = urllib.request.Request(url, headers={"User-Agent": "ChatUp desktop installer"})
    with urllib.request.urlopen(request, timeout=120) as response, destination.open("wb") as output:
        if not response.url.startswith("https://"):
            raise RuntimeError("Refusing a download redirected away from HTTPS.")
        total = 0
        expected = int(response.headers.get("Content-Length", "0"))
        limit = 1024 * 1024 * 1024
        if expected > limit:
            raise RuntimeError("Desktop installer exceeds the 1 GiB download limit.")
        for chunk in iter(lambda: response.read(1024 * 1024), b""):
            total += len(chunk)
            if total > limit:
                raise RuntimeError("Desktop installer exceeds the 1 GiB download limit.")
            output.write(chunk)
        if not total or (expected and total != expected):
            raise RuntimeError("Desktop installer download is incomplete; retry the command.")


def _cache_dir() -> Path:
    home = Path(os.environ.get("CHATARCH_HOME", str(Path.home() / ".chatarch"))).expanduser()
    cache = home / "cache" / "desktop"
    cache.mkdir(parents=True, exist_ok=True)
    return cache


def _mac_bundle_info(plan: dict[str, Any], path: Path) -> dict[str, str]:
    try:
        with (path / "Contents" / "Info.plist").open("rb") as stream:
            info = plistlib.load(stream)
        executable_name = info.get("CFBundleExecutable", "")
        binary = path / "Contents" / "MacOS" / executable_name
        version = info.get("CFBundleShortVersionString", "")
        if (info.get("CFBundleIdentifier") != plan["bundle_id"] or not version
                or not executable_name or Path(executable_name).name != executable_name
                or not binary.is_file() or not os.access(binary, os.X_OK)):
            raise ValueError("bundle identity, version or executable is invalid")
        minimum = info.get("LSMinimumSystemVersion", "")
        current = platform.mac_ver()[0]
        if minimum and current:
            if _mac_version(current) < _mac_version(minimum):
                raise ValueError(f"requires macOS {minimum} or later; current: {current}")
    except (OSError, ValueError, plistlib.InvalidFileException) as exc:
        raise RuntimeError(f"Cannot verify {plan['app']} at {path}: {exc}. Existing apps are never overwritten.") from exc
    return {"path": str(path), "binary": str(binary), "version": str(version)}


def _mac_bundle(plan: dict[str, Any], path: Path) -> dict[str, str]:
    details = _mac_bundle_info(plan, path)
    requirement = f'=anchor apple generic and certificate leaf[subject.OU] = "{plan["team_id"]}"'
    _run(["/usr/bin/codesign", "--verify", "--deep", "--strict", "-R", requirement, str(path)], timeout=120)
    if plan.get("notarized"):
        _run(["/usr/sbin/spctl", "--assess", "--type", "execute", str(path)], timeout=120)
    return details


def _install_macos(plan: dict[str, Any]) -> dict[str, Any]:
    target = Path(plan["path"])
    if target.exists() or target.is_symlink():
        logger.info("Checking existing %s", target)
        return {**plan, **_mac_bundle(plan, target), "status": "already_installed", "verified": True}
    work = Path(tempfile.mkdtemp(prefix="install-", dir=_cache_dir()))
    mount = work / "volume"
    mounted = False
    try:
        archive = work / f"download.{plan['format']}"
        _download(plan["url"], archive)
        if plan.get("sha256"):
            digest = hashlib.sha256()
            with archive.open("rb") as source_file:
                for block in iter(lambda: source_file.read(1024 * 1024), b""):
                    digest.update(block)
            if digest.hexdigest() != plan["sha256"]:
                raise RuntimeError(f"{plan['app']} download SHA-256 verification failed.")
            logger.info("Verified official SHA-256 for %s", plan["app"])
        if plan["format"] == "dmg":
            mount.mkdir()
            _run(["/usr/bin/hdiutil", "attach", str(archive), "-mountpoint", str(mount),
                  "-nobrowse", "-readonly", "-noautoopen"], timeout=120)
            mounted = True
            source = mount / plan["bundle"]
        else:
            source = work / "unpacked" / plan["bundle"]
            safe_extract_zip(archive, source.parent, label=plan["app"])
        _mac_bundle_info(plan, source)
        target.parent.mkdir(parents=True, exist_ok=True)
        # Stage on the target filesystem so the final app appears in one rename.
        with tempfile.TemporaryDirectory(prefix=".chatup-", dir=target.parent) as staging:
            staged = Path(staging) / plan["bundle"]
            logger.info("Installing %s", target)
            # Read-only DMGs may carry Finder metadata rejected by strict codesign.
            # Exclude it from the copy while retaining quarantine information.
            _run(["/usr/bin/ditto", "--norsrc", "--noextattr", "--qtn", str(source), str(staged)])
            logger.info("Verifying %s publisher signature and app bundle", plan["app"])
            staged_details = _mac_bundle(plan, staged)
            if plan.get("download_version") and staged_details["version"] != plan["download_version"]:
                raise RuntimeError(f"Unexpected downloaded {plan['app']} version: {staged_details['version']}.")
            if target.exists() or target.is_symlink():
                raise RuntimeError(f"App appeared during installation; refusing to overwrite {target}.")
            staged.rename(target)
        details = _mac_bundle(plan, target)
        return {**plan, **details, "status": "installed", "verified": True}
    finally:
        if mounted:
            detached = _run(["/usr/bin/hdiutil", "detach", str(mount)], timeout=120, check=False)
            if detached.returncode:
                _run(["/usr/bin/hdiutil", "detach", "-force", str(mount)], timeout=120, check=False)
        # Never recursively clean up a still-mounted disk image.
        if not os.path.ismount(mount):
            shutil.rmtree(work)
        else:
            logger.warning("Disk image still mounted at %s; installer cache retained at %s", mount, work)


def _uuremote_conflicts() -> list[Path]:
    # The vendor pkg's scripts replace old apps/services/CLI and start the app.
    return [
        Path("/Applications/nrd-mac-client.app"),
        Path("/Library/LaunchAgents/com.netease.uuremote.agent.plist"),
        Path("/Library/LaunchDaemons/com.netease.uuremote.daemon.plist"),
        Path.home() / "Library/LaunchAgents/com.netease.uuremote.plist",
        Path("/usr/local/bin/uuyc-cli"), Path("/usr/local/bin/uuremote"),
    ]


def _install_macos_pkg(plan: dict[str, Any], *, sudo: bool) -> dict[str, Any]:
    target = Path(plan["path"])
    if target.exists() or target.is_symlink():
        return {**plan, **_mac_bundle(plan, target), "status": "already_installed", "verified": True}
    if not _is_root() and not sudo:
        raise RuntimeError("Installing UU Remote requires root; re-run with --sudo.")
    if not _is_root() and not shutil.which("sudo"):
        raise RuntimeError("sudo is unavailable; run chatup uuremote as root.")
    if any(path.exists() or path.is_symlink() for path in _uuremote_conflicts()):
        raise RuntimeError("Existing UU Remote components found without an app; refusing to overwrite them.")
    receipt = _run(["/usr/sbin/pkgutil", "--pkg-info", "com.netease.uuremote"], check=False)
    if receipt.returncode == 0:
        raise RuntimeError("UU Remote package receipt exists without an app; refusing to overwrite it.")
    with tempfile.TemporaryDirectory(prefix="uuremote-", dir=_cache_dir()) as staging:
        package = Path(staging) / "uuyc_4.46.0_nochannel.pkg"
        _download(plan["url"], package)
        checksum = hashlib.sha256()
        with package.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                checksum.update(block)
        digest = checksum.hexdigest()
        if digest != plan["sha256"]:
            raise RuntimeError("UU Remote download SHA-256 verification failed.")
        signature = _run(["/usr/sbin/pkgutil", "--check-signature", str(package)], timeout=120)
        if ("Developer ID Installer:" not in signature.stdout
                or f"({plan['team_id']})" not in signature.stdout
                or "Notarization: trusted by the Apple notary service" not in signature.stdout):
            raise RuntimeError("UU Remote installer publisher or notarization could not be verified.")
        _run(["/usr/sbin/spctl", "--assess", "--type", "install", str(package)], timeout=120)
        if target.exists() or target.is_symlink() or any(path.exists() or path.is_symlink() for path in _uuremote_conflicts()):
            raise RuntimeError("UU Remote components appeared during download; refusing to overwrite them.")
        command = ["/usr/sbin/installer", "-pkg", str(package), "-target", "/"]
        if not _is_root():
            command.insert(0, "sudo")
        _run(command, timeout=1800)
    details = _mac_bundle(plan, target)
    if details["version"] != plan["download_version"]:
        raise RuntimeError(f"Unexpected installed UU Remote version: {details['version']}.")
    return {**plan, **details, "status": "installed", "verified": True}


def _linux_chrome() -> dict[str, str] | None:
    binary = shutil.which("google-chrome-stable") or shutil.which("google-chrome")
    if not binary:
        return None
    result = _run([binary, "--version"], timeout=30, check=False)
    match = re.match(r"Google Chrome (\d+(?:\.\d+)+)", result.stdout.strip())
    if result.returncode or not match:
        raise RuntimeError(f"Cannot verify regular Google Chrome at {binary}.")
    return {"binary": binary, "version": match.group(1)}


def _install_linux(plan: dict[str, Any], *, sudo: bool) -> dict[str, Any]:
    existing = _linux_chrome()
    if existing:
        return {**plan, **existing, "status": "already_installed", "verified": True}
    if not _is_root() and not sudo:
        raise RuntimeError("Installing Google Chrome on Linux requires root. Re-run: chatup chrome --sudo (optionally --yes).")
    if not _is_root() and not shutil.which("sudo"):
        raise RuntimeError("sudo is unavailable; run chatup chrome as root.")
    with tempfile.TemporaryDirectory(prefix="chrome-", dir=_cache_dir()) as staging:
        package = Path(staging) / plan["filename"]
        _download(plan["url"], package)
        command = [str(package) if arg == "{package}" else arg for arg in plan["command"]]
        logger.info("Installing Google Chrome with %s", plan["manager"])
        _run(command, capture=False)
    installed = _linux_chrome()
    if not installed:
        raise RuntimeError("Google Chrome installation verification failed: browser executable not found.")
    return {**plan, **installed, "status": "installed", "verified": True}


def _google_signed_file(path: Path) -> dict[str, str]:
    powershell = shutil.which("powershell.exe") or shutil.which("pwsh.exe")
    if not powershell:
        raise RuntimeError("PowerShell is required to verify Google's Authenticode signature.")
    # Encode the script and quote its sole path literal, including apostrophes.
    literal = str(path).replace("'", "''")
    script = (
        "$ErrorActionPreference = 'Stop'; "
        "$ProgressPreference = 'SilentlyContinue'; "
        "$env:PSModulePath = Join-Path $PSHOME 'Modules'; "
        "[Console]::OutputEncoding = [System.Text.UTF8Encoding]::new(); "
        f"$file = Get-Item -LiteralPath '{literal}'; "
        "$sig = Get-AuthenticodeSignature -LiteralPath $file.FullName; "
        "$publisher = if ($sig.SignerCertificate) { "
        "$sig.SignerCertificate.GetNameInfo([System.Security.Cryptography.X509Certificates.X509NameType]::SimpleName, $false) "
        "} else { '' }; "
        "@{status=[string]$sig.Status; publisher=$publisher; "
        "product=$file.VersionInfo.ProductName; version=$file.VersionInfo.ProductVersion; "
        "original=$file.VersionInfo.OriginalFilename} | ConvertTo-Json -Compress"
    )
    encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    result = _run([powershell, "-NoProfile", "-NonInteractive", "-OutputFormat", "Text",
                   "-EncodedCommand", encoded], timeout=120)
    details = json.loads(result.stdout.lstrip("\ufeff"))
    if not isinstance(details, dict) or details.get("status") != "Valid" or details.get("publisher") != "Google LLC":
        raise RuntimeError(f"Google Authenticode signature verification failed: {path}.")
    version = details.get("version", "")
    if (details.get("product") != "Google Chrome"
            or str(details.get("original", "")).lower() != "chrome.exe"
            or not isinstance(version, str) or not re.fullmatch(r"\d+(?:\.\d+){3}", version)):
        raise RuntimeError(f"Cannot verify installed Google Chrome identity/version: {path}.")
    return {"binary": str(path), "path": str(path), "version": version}


def _windows_chrome() -> dict[str, str] | None:
    for variable in ("LOCALAPPDATA", "PROGRAMW6432", "PROGRAMFILES", "PROGRAMFILES(X86)"):
        root = os.environ.get(variable)
        if root:
            binary = Path(root) / "Google/Chrome/Application/chrome.exe"
            if binary.exists():
                return _google_signed_file(binary)
    return None


def _install_cc_switch_msi(plan: dict[str, Any], *, dry_run: bool) -> dict[str, Any]:
    target = Path(plan["path"])
    existing = windows_cc_switch.detect(target)
    if dry_run:
        return {**plan, **(existing or {}), "status": "planned", "verified": False}
    if existing:
        return {**plan, **existing, "status": "already_installed", "verified": True}

    executable = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32/msiexec.exe"
    if not executable.is_file():
        raise RuntimeError("Windows Installer (msiexec.exe) was not found.")
    with tempfile.TemporaryDirectory(prefix="cc-switch-", dir=_cache_dir()) as staging:
        package = Path(staging).resolve() / plan["filename"]
        _download(plan["url"], package)
        if sha256_file(package) != plan["sha256"]:
            raise RuntimeError("CC Switch MSI SHA-256 verification failed.")
        # A separate installer may have finished while the download was running.
        existing = windows_cc_switch.detect(target)
        if existing:
            return {**plan, **existing, "status": "already_installed", "verified": True}
        args = [str(package) if arg == plan["filename"] else arg for arg in plan["command"][1:]]
        result = _run([str(executable), *args], check=False)
        if result.returncode not in (0, 3010):
            raise RuntimeError(f"msiexec.exe failed (exit {result.returncode}).")
    installed = windows_cc_switch.detect(target)
    if not installed or installed["version"] != plan["download_version"]:
        raise RuntimeError(f"Cannot verify the installed CC Switch {plan['download_version']} executable.")
    return {**plan, **installed, "status": "installed", "verified": True,
            "restart_required": result.returncode == 3010}


def _install_windows(plan: dict[str, Any]) -> dict[str, Any]:
    is_chrome = plan["winget_id"] == "Google.Chrome.EXE"
    existing = _windows_chrome() if is_chrome else None
    if existing:
        return {**plan, **existing, "status": "already_installed", "verified": True}
    executable = shutil.which("winget")
    if not executable:
        raise RuntimeError(f"WinGet is required to install {plan['app']}: https://aka.ms/getwinget")

    def installed():
        result = _run([executable, *plan["verify_command"][1:]], timeout=120, check=False)
        return result.returncode == 0 and re.search(
            rf"(?<![\w.-]){re.escape(plan['winget_id'])}(?![\w.-])", result.stdout,
        ) is not None

    if installed():
        if is_chrome:
            raise RuntimeError("Google Chrome package record exists, but signed chrome.exe was not found.")
        return {**plan, "status": "already_installed", "verified": True}
    logger.info("Installing %s with WinGet; use --yes to accept source/package agreements", plan["app"])
    _run([executable, *plan["command"][1:]], capture=False)
    if not installed():
        raise RuntimeError(f"{plan['app']} installation verification failed: no matching WinGet package record.")
    details = _windows_chrome() if is_chrome else {}
    if is_chrome and not details:
        raise RuntimeError("Google Chrome installation verification failed: signed chrome.exe not found.")
    return {**plan, **details, "status": "installed", "verified": True}


def setup_desktop_app(
    app: str, *, dry_run: bool = False, sudo: bool = False, yes: bool = False,
    log_level: str = "INFO",
) -> dict[str, Any]:
    """Install a native app if absent and verify it; never launch or upgrade it."""
    global logger
    logger = setup_logger(__name__, log_level=log_level)
    try:
        plan = plan_desktop_install(app, sudo=sudo, yes=yes)
        if plan["method"] == "windows_msi":
            return _install_cc_switch_msi(plan, dry_run=dry_run)
        if dry_run:
            return {**plan, "status": "planned", "verified": False}
        logger.info("Checking %s installation on %s", plan["app"], plan["platform"])
        if plan["method"] == "macos":
            return _install_macos(plan)
        if plan["method"] == "macos_pkg":
            return _install_macos_pkg(plan, sudo=sudo)
        if plan["method"] == "linux":
            return _install_linux(plan, sudo=sudo)
        return _install_windows(plan)
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        logger.error("%s installation failed: %s", MAC_APPS[app]["app"], exc)
        raise RuntimeError(f"{MAC_APPS[app]['app']} installation failed: {exc}") from exc
