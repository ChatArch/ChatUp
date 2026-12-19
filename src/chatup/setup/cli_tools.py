"""Install standalone CLI tools from verified non-Homebrew binary releases."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import platform
import re
import shutil
import subprocess
import tarfile
import tempfile
from typing import Any
import urllib.error
import urllib.parse
import urllib.request
import zipfile

from chatup.utils.platforming import chmod_executable

USER_AGENT = "ChatUp CLI installer"
SHA256_PATTERN = re.compile(r"^[0-9a-f]{64}$")
VERSION_TAG_PATTERN = re.compile(r"^v?[0-9A-Za-z][0-9A-Za-z._+-]*$")

MARTIN_RIEDL_BASE = "https://ffmpeg.martin-riedl.de"
BTBN_FFMPEG_REPO = "BtbN/FFmpeg-Builds"
GIT_LFS_REPO = "git-lfs/git-lfs"
TMUX_BUILDS_REPO = "tmux/tmux-builds"
RIPGREP_REPO = "BurntSushi/ripgrep"
ARIA2_STATIC_REPO = "abcfy2/aria2-static-build"

SUPPORTED_TOOLS = ("ffmpeg", "git-lfs", "tmux", "ripgrep", "aria2")


@dataclass(frozen=True)
class CliToolAsset:
    """One verified downloadable archive containing one or more executables."""

    name: str
    url: str
    sha256: str
    archive_format: str
    version: str
    binaries: tuple[str, ...]


@dataclass(frozen=True)
class CliToolPlan:
    """Offline-resolvable installation plan for one CLI tool."""

    tool: str
    platform: str
    arch: str
    version: str
    source: str
    install_dir: Path
    binaries: tuple[str, ...]
    notes: tuple[str, ...] = ()

    @property
    def paths(self) -> tuple[Path, ...]:
        return tuple(self.install_dir / name for name in self.binaries)


def _normalize_platform(system: str | None = None, machine: str | None = None) -> tuple[str, str]:
    raw_system = (system if system is not None else platform.system()).strip().lower()
    raw_machine = (machine if machine is not None else platform.machine()).strip().lower()
    if raw_system == "darwin":
        os_key = "darwin"
    elif raw_system == "linux":
        os_key = "linux"
    elif raw_system == "windows":
        os_key = "windows"
    else:
        raise ValueError(f"Unsupported operating system: {raw_system or 'unknown'}")

    if raw_machine in {"x86_64", "amd64", "x64"}:
        arch_key = "amd64"
    elif raw_machine in {"aarch64", "arm64"}:
        arch_key = "arm64"
    else:
        raise ValueError(f"Unsupported architecture: {raw_machine or 'unknown'}")
    return os_key, arch_key


def _default_install_dir(os_key: str) -> Path:
    if os_key == "windows":
        local_appdata = os.environ.get("LOCALAPPDATA") or str(Path.home() / "AppData" / "Local")
        return Path(local_appdata) / "chatup" / "bin"
    return Path.home() / ".local" / "bin"


def _staging_root() -> Path:
    home = Path(os.environ.get("CHATARCH_HOME", str(Path.home() / ".chatarch"))).expanduser()
    staging = home / "chatup" / "staging"
    staging.mkdir(parents=True, mode=0o700, exist_ok=True)
    if staging.is_symlink() or not staging.is_dir():
        raise ValueError(f"Unsafe staging directory: {staging}")
    try:
        staging.chmod(0o700)
    except PermissionError:
        pass
    return staging


def _normalize_version(version: str | None) -> str:
    value = str(version or "latest").strip()
    if not value or value.lower() == "latest":
        return "latest"
    if not VERSION_TAG_PATTERN.fullmatch(value):
        raise ValueError(f"Invalid version selector: {value!r}")
    return value


def _binary_names(tool: str, os_key: str) -> tuple[str, ...]:
    ext = ".exe" if os_key == "windows" else ""
    if tool == "ffmpeg":
        return (f"ffmpeg{ext}", f"ffprobe{ext}")
    if tool == "git-lfs":
        return (f"git-lfs{ext}",)
    if tool == "tmux":
        return ("tmux",)
    if tool == "ripgrep":
        return (f"rg{ext}",)
    if tool == "aria2":
        return (f"aria2c{ext}",)
    raise ValueError(f"Unknown CLI tool: {tool}")


def _validate_https_url(url: str) -> str:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.netloc:
        raise ValueError(f"Refusing non-HTTPS URL: {url}")
    return url


def _fetch_json(url: str, *, timeout: int = 30) -> dict[str, Any]:
    _validate_https_url(url)
    req = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, "Accept": "application/vnd.github+json"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        _validate_https_url(resp.geturl())
        return json.loads(resp.read().decode("utf-8"))


def _fetch_text(url: str, *, timeout: int = 30) -> str:
    _validate_https_url(url)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        _validate_https_url(resp.geturl())
        return resp.read().decode("utf-8", errors="replace")


class _NoRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _resolve_redirect_url(url: str, *, timeout: int = 30) -> str:
    _validate_https_url(url)
    opener = urllib.request.build_opener(_NoRedirectHandler)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with opener.open(req, timeout=timeout) as resp:
            return _validate_https_url(resp.geturl())
    except urllib.error.HTTPError as exc:
        if exc.code in {301, 302, 303, 307, 308}:
            location = exc.headers.get("Location")
            if not location:
                raise ValueError(f"Redirect response missing Location header: {url}") from exc
            return _validate_https_url(urllib.parse.urljoin(url, location))
        raise


def _download_file(url: str, destination: Path, *, timeout: int = 300) -> None:
    _validate_https_url(url)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp, destination.open("wb") as out:
        _validate_https_url(resp.geturl())
        status = getattr(resp, "status", 200)
        if status != 200:
            raise ValueError(f"Download failed with HTTP {status}: {url}")
        while chunk := resp.read(1024 * 1024):
            out.write(chunk)


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _parse_asset_digest(asset: dict[str, Any]) -> str | None:
    raw = asset.get("digest")
    if isinstance(raw, str) and raw.startswith("sha256:"):
        value = raw.removeprefix("sha256:").strip().lower()
        if SHA256_PATTERN.fullmatch(value):
            return value
    return None


def _parse_checksum_manifest(text: str, filename: str) -> str:
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        match = re.fullmatch(r"([0-9a-fA-F]{64})\s+\*?(.+)", stripped)
        if not match:
            continue
        if match.group(2).strip() == filename:
            return match.group(1).lower()
    raise ValueError(f"SHA-256 entry for {filename} not found in checksum manifest")


def _github_release(repo: str, version: str, *, tag_prefix: str = "") -> dict[str, Any]:
    if version == "latest":
        url = f"https://api.github.com/repos/{repo}/releases/latest"
    else:
        raw = version.removeprefix("v")
        tag = f"{tag_prefix}{raw}" if tag_prefix else version
        url = f"https://api.github.com/repos/{repo}/releases/tags/{urllib.parse.quote(tag)}"
    payload = _fetch_json(url)
    if not isinstance(payload.get("tag_name"), str) or not isinstance(payload.get("assets"), list):
        raise ValueError(f"Unexpected GitHub release payload from {repo}")
    return payload


def _find_asset(release: dict[str, Any], name: str) -> dict[str, Any]:
    for asset in release["assets"]:
        if isinstance(asset, dict) and asset.get("name") == name:
            return asset
    raise ValueError(f"Expected release asset {name!r} not found in release {release.get('tag_name')}")


def _require_consistent_sha256(
    *, asset_name: str, api_digest: str | None, manifest_digest: str | None
) -> str:
    if api_digest and manifest_digest and api_digest != manifest_digest:
        raise ValueError(
            f"SHA-256 mismatch between GitHub digest and checksum manifest for {asset_name}"
        )
    digest = manifest_digest or api_digest
    if not digest or not SHA256_PATTERN.fullmatch(digest):
        raise ValueError(f"No verified SHA-256 checksum available for {asset_name}")
    return digest


def plan_cli_tool_install(
    tool: str,
    *,
    version: str | None = None,
    install_dir: str | Path | None = None,
    system: str | None = None,
    machine: str | None = None,
) -> CliToolPlan:
    """Build an offline installation plan without network requests or writes."""
    if tool not in SUPPORTED_TOOLS:
        raise ValueError(f"Unsupported CLI tool: {tool}")
    os_key, arch_key = _normalize_platform(system, machine)
    requested = _normalize_version(version)
    notes: list[str] = []

    if tool == "ffmpeg":
        if requested != "latest":
            raise ValueError("ffmpeg currently supports only the latest release build.")
        if os_key == "darwin":
            source = f"{MARTIN_RIEDL_BASE} (signed/notarized static macOS builds)"
        else:
            source = f"https://github.com/{BTBN_FFMPEG_REPO} (official static builds)"
    elif tool == "git-lfs":
        source = f"https://github.com/{GIT_LFS_REPO}"
        notes.append("Run `git lfs install` separately if you want global git filter hooks.")
    elif tool == "tmux":
        if os_key == "windows":
            raise ValueError("tmux prebuilt releases support macOS and Linux only (not Windows).")
        source = f"https://github.com/{TMUX_BUILDS_REPO}"
    elif tool == "ripgrep":
        source = f"https://github.com/{RIPGREP_REPO}"
    elif tool == "aria2":
        if os_key == "darwin":
            raise ValueError(
                "aria2 has no verified unpatched prebuilt macOS binary "
                "(upstream aria2/aria2 publishes Windows/Android/source only; "
                "abcfy2/aria2-static-build covers Linux and Windows x64)."
            )
        if os_key == "windows" and arch_key != "amd64":
            raise ValueError("aria2 static Windows builds currently support x86_64 only.")
        source = f"https://github.com/{ARIA2_STATIC_REPO} (community static build of upstream aria2)"
        notes.append("Upstream aria2/aria2 does not publish prebuilt Linux binaries.")
    else:
        raise ValueError(f"Unsupported CLI tool: {tool}")

    target_dir = (
        Path(install_dir).expanduser().absolute()
        if install_dir is not None
        else _default_install_dir(os_key)
    )
    return CliToolPlan(
        tool=tool,
        platform=os_key,
        arch=arch_key,
        version=requested,
        source=source,
        install_dir=target_dir,
        binaries=_binary_names(tool, os_key),
        notes=tuple(notes),
    )


def _resolve_ffmpeg_assets(plan: CliToolPlan) -> list[CliToolAsset]:
    if plan.platform == "darwin":
        assets: list[CliToolAsset] = []
        for binary in plan.binaries:
            redirect_url = (
                f"{MARTIN_RIEDL_BASE}/redirect/latest/macos/{plan.arch}/release/{binary}.zip"
            )
            resolved_url = _resolve_redirect_url(redirect_url)
            parts = PurePosixPath(urllib.parse.urlparse(resolved_url).path).parts
            if len(parts) < 2:
                raise ValueError(f"Unexpected Martin Riedl download URL: {resolved_url}")
            folder = parts[-2]
            version = folder.split("_", 1)[1] if "_" in folder else folder
            checksum_text = _fetch_text(f"{resolved_url}.sha256")
            sha256 = _parse_checksum_manifest(checksum_text, f"{binary}.zip")
            assets.append(
                CliToolAsset(
                    name=f"{binary}.zip",
                    url=resolved_url,
                    sha256=sha256,
                    archive_format="zip",
                    version=version,
                    binaries=(binary,),
                )
            )
        return assets

    release = _github_release(BTBN_FFMPEG_REPO, "latest")
    plat = {
        ("linux", "amd64"): "linux64",
        ("linux", "arm64"): "linuxarm64",
        ("windows", "amd64"): "win64",
        ("windows", "arm64"): "winarm64",
    }[(plan.platform, plan.arch)]
    ext = "zip" if plan.platform == "windows" else "tar.xz"
    archive_format = "zip" if plan.platform == "windows" else "tar.xz"

    stable_re = re.compile(rf"^ffmpeg-n(\d+)\.(\d+)-latest-{re.escape(plat)}-gpl-\1\.\2\.{re.escape(ext)}$")
    stable_candidates: list[tuple[tuple[int, int], dict[str, Any], str]] = []
    master_candidate: dict[str, Any] | None = None
    for asset in release["assets"]:
        if not isinstance(asset, dict):
            continue
        name = str(asset.get("name", ""))
        match = stable_re.fullmatch(name)
        if match:
            ver = (int(match.group(1)), int(match.group(2)))
            stable_candidates.append((ver, asset, f"{match.group(1)}.{match.group(2)}"))
        elif name == f"ffmpeg-master-latest-{plat}-gpl.{ext}":
            master_candidate = asset

    if stable_candidates:
        _, chosen, version = max(stable_candidates, key=lambda item: item[0])
    elif master_candidate is not None:
        chosen, version = master_candidate, "master-latest"
    else:
        raise ValueError(f"No matching FFmpeg build found in {BTBN_FFMPEG_REPO} for {plat}")

    asset_name = str(chosen["name"])
    api_digest = _parse_asset_digest(chosen)
    manifest_digest: str | None = None
    try:
        checksum_asset = _find_asset(release, "checksums.sha256")
        manifest_text = _fetch_text(str(checksum_asset["browser_download_url"]))
        manifest_digest = _parse_checksum_manifest(manifest_text, asset_name)
    except ValueError:
        pass
    sha256 = _require_consistent_sha256(
        asset_name=asset_name, api_digest=api_digest, manifest_digest=manifest_digest
    )
    return [
        CliToolAsset(
            name=asset_name,
            url=str(chosen["browser_download_url"]),
            sha256=sha256,
            archive_format=archive_format,
            version=version,
            binaries=plan.binaries,
        )
    ]


def _resolve_git_lfs_assets(plan: CliToolPlan) -> list[CliToolAsset]:
    release = _github_release(GIT_LFS_REPO, plan.version, tag_prefix="v")
    tag = str(release["tag_name"])
    ext = "zip" if plan.platform in {"darwin", "windows"} else "tar.gz"
    asset_name = f"git-lfs-{plan.platform}-{plan.arch}-{tag}.{ext}"
    asset = _find_asset(release, asset_name)
    api_digest = _parse_asset_digest(asset)
    manifest_digest: str | None = None
    try:
        sums_asset = _find_asset(release, "sha256sums.asc")
        sums_text = _fetch_text(str(sums_asset["browser_download_url"]))
        manifest_digest = _parse_checksum_manifest(sums_text, asset_name)
    except ValueError:
        pass
    sha256 = _require_consistent_sha256(
        asset_name=asset_name, api_digest=api_digest, manifest_digest=manifest_digest
    )
    return [
        CliToolAsset(
            name=asset_name,
            url=str(asset["browser_download_url"]),
            sha256=sha256,
            archive_format=ext,
            version=tag.removeprefix("v"),
            binaries=plan.binaries,
        )
    ]


def _resolve_tmux_assets(plan: CliToolPlan) -> list[CliToolAsset]:
    release = _github_release(TMUX_BUILDS_REPO, plan.version, tag_prefix="v")
    tag = str(release["tag_name"])
    ver = tag.removeprefix("v")
    os_label = "macos" if plan.platform == "darwin" else "linux"
    arch_label = "x86_64" if plan.arch == "amd64" else "arm64"
    asset_name = f"tmux-{ver}-{os_label}-{arch_label}.tar.gz"
    asset = _find_asset(release, asset_name)
    sha256 = _require_consistent_sha256(
        asset_name=asset_name, api_digest=_parse_asset_digest(asset), manifest_digest=None
    )
    return [
        CliToolAsset(
            name=asset_name,
            url=str(asset["browser_download_url"]),
            sha256=sha256,
            archive_format="tar.gz",
            version=ver,
            binaries=plan.binaries,
        )
    ]


def _resolve_ripgrep_assets(plan: CliToolPlan) -> list[CliToolAsset]:
    version = plan.version.removeprefix("v") if plan.version != "latest" else "latest"
    release = _github_release(RIPGREP_REPO, version)
    tag = str(release["tag_name"])
    target = {
        ("darwin", "arm64"): "aarch64-apple-darwin",
        ("darwin", "amd64"): "x86_64-apple-darwin",
        ("linux", "amd64"): "x86_64-unknown-linux-musl",
        ("linux", "arm64"): "aarch64-unknown-linux-musl",
        ("windows", "amd64"): "x86_64-pc-windows-msvc",
        ("windows", "arm64"): "aarch64-pc-windows-msvc",
    }[(plan.platform, plan.arch)]
    ext = "zip" if plan.platform == "windows" else "tar.gz"
    asset_name = f"ripgrep-{tag}-{target}.{ext}"
    asset = _find_asset(release, asset_name)
    api_digest = _parse_asset_digest(asset)
    manifest_digest: str | None = None
    try:
        sidecar = _find_asset(release, f"{asset_name}.sha256")
        manifest_digest = _parse_checksum_manifest(
            _fetch_text(str(sidecar["browser_download_url"])), asset_name
        )
    except ValueError:
        pass
    sha256 = _require_consistent_sha256(
        asset_name=asset_name, api_digest=api_digest, manifest_digest=manifest_digest
    )
    return [
        CliToolAsset(
            name=asset_name,
            url=str(asset["browser_download_url"]),
            sha256=sha256,
            archive_format=ext,
            version=tag,
            binaries=plan.binaries,
        )
    ]


def _resolve_aria2_assets(plan: CliToolPlan) -> list[CliToolAsset]:
    version = plan.version.removeprefix("v") if plan.version != "latest" else "latest"
    release = _github_release(ARIA2_STATIC_REPO, version)
    tag = str(release["tag_name"])
    asset_name = {
        ("linux", "amd64"): "aria2-x86_64-linux-musl_static.zip",
        ("linux", "arm64"): "aria2-aarch64-linux-musl_static.zip",
        ("windows", "amd64"): "aria2-x86_64-w64-mingw32_static.zip",
    }[(plan.platform, plan.arch)]
    asset = _find_asset(release, asset_name)
    sha256 = _require_consistent_sha256(
        asset_name=asset_name, api_digest=_parse_asset_digest(asset), manifest_digest=None
    )
    return [
        CliToolAsset(
            name=asset_name,
            url=str(asset["browser_download_url"]),
            sha256=sha256,
            archive_format="zip",
            version=tag,
            binaries=plan.binaries,
        )
    ]


def resolve_cli_tool_assets(plan: CliToolPlan) -> list[CliToolAsset]:
    """Resolve exact downloadable assets and SHA-256 checksums for a plan."""
    resolvers = {
        "ffmpeg": _resolve_ffmpeg_assets,
        "git-lfs": _resolve_git_lfs_assets,
        "tmux": _resolve_tmux_assets,
        "ripgrep": _resolve_ripgrep_assets,
        "aria2": _resolve_aria2_assets,
    }
    return resolvers[plan.tool](plan)


def _is_safe_member_path(name: str) -> bool:
    normalized = name.replace("\\", "/")
    if not normalized or normalized.startswith("/") or re.match(r"^[A-Za-z]:", normalized):
        return False
    parts = PurePosixPath(normalized).parts
    return ".." not in parts


def _select_member_name(candidates: list[str], binary_name: str) -> str:
    exact = []
    bin_dir = []
    for name in candidates:
        if not _is_safe_member_path(name):
            continue
        posix = PurePosixPath(name.replace("\\", "/"))
        if posix.name != binary_name:
            continue
        if posix.parts == (binary_name,):
            exact.append(name)
        elif len(posix.parts) >= 2 and posix.parts[-2] == "bin":
            bin_dir.append(name)
        else:
            exact.append(name)
    if bin_dir:
        return sorted(bin_dir, key=len)[0]
    if exact:
        return sorted(exact, key=len)[0]
    raise ValueError(f"Could not find executable {binary_name!r} inside archive")


def extract_binaries(
    archive_path: Path,
    archive_format: str,
    binaries: tuple[str, ...],
    destination_dir: Path,
) -> dict[str, Path]:
    """Safely extract only the expected regular executable files."""
    destination_dir.mkdir(parents=True, exist_ok=True)
    extracted: dict[str, Path] = {}
    if archive_format == "zip":
        with zipfile.ZipFile(archive_path) as bundle:
            members = [
                info.filename
                for info in bundle.infolist()
                if not info.is_dir() and ((info.external_attr >> 16) & 0o170000) != 0o120000
            ]
            for binary in binaries:
                selected = _select_member_name(members, binary)
                target = destination_dir / binary
                with bundle.open(selected) as src, target.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
                chmod_executable(target)
                extracted[binary] = target
        return extracted

    mode = "r:xz" if archive_format == "tar.xz" else "r:gz"
    with tarfile.open(archive_path, mode) as tar:
        member_map: dict[str, tarfile.TarInfo] = {}
        for info in tar.getmembers():
            if not info.isreg():
                continue
            member_map[info.name] = info
        for binary in binaries:
            selected = _select_member_name(list(member_map), binary)
            src = tar.extractfile(member_map[selected])
            if src is None:
                raise ValueError(f"Could not read {selected!r} from archive")
            target = destination_dir / binary
            with src, target.open("wb") as dst:
                shutil.copyfileobj(src, dst)
            chmod_executable(target)
            extracted[binary] = target
    return extracted


def _version_probe(binary: Path) -> str:
    name = binary.stem.lower()
    flag = "-version" if name in {"ffmpeg", "ffprobe"} else ("-V" if name == "tmux" else "--version")
    try:
        result = subprocess.run(
            [str(binary), flag],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise ValueError(f"Version check failed for {binary}: {exc}") from exc
    if result.returncode != 0:
        raise ValueError(f"Version check returned exit {result.returncode} for {binary}")
    output = (result.stdout or result.stderr or "").strip()
    first = output.splitlines()[0] if output else ""
    expected_prefixes = {
        "ffmpeg": "ffmpeg version ",
        "ffprobe": "ffprobe version ",
        "git-lfs": "git-lfs/",
        "tmux": "tmux ",
        "rg": "ripgrep ",
        "aria2c": "aria2 version ",
    }
    prefix = expected_prefixes.get(name, "")
    if not first or (prefix and not first.startswith(prefix)):
        raise ValueError(f"Unexpected version output from {binary}: {first!r}")
    return first


def _atomic_install(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{destination.name}.", dir=destination.parent)
    os.close(fd)
    tmp_path = Path(tmp_name)
    try:
        shutil.copyfile(source, tmp_path)
        chmod_executable(tmp_path)
        os.replace(tmp_path, destination)
    except Exception:
        tmp_path.unlink(missing_ok=True)
        raise


def setup_cli_tool(
    tool: str,
    *,
    version: str | None = None,
    install_dir: str | Path | None = None,
    dry_run: bool = False,
    force: bool = False,
) -> dict[str, Any]:
    """Install and verify one standalone CLI tool without Homebrew."""
    plan = plan_cli_tool_install(tool, version=version, install_dir=install_dir)
    if dry_run:
        return {
            "tool": plan.tool,
            "status": "planned",
            "platform": f"{plan.platform}/{plan.arch}",
            "version": plan.version,
            "source": plan.source,
            "install_dir": str(plan.install_dir),
            "binaries": [str(path) for path in plan.paths],
            "notes": list(plan.notes),
        }

    if not force:
        existing_states = [path.exists() or path.is_symlink() for path in plan.paths]
        if all(existing_states):
            versions = {}
            for path in plan.paths:
                try:
                    versions[path.name] = _version_probe(path)
                except ValueError as exc:
                    raise ValueError(
                        f"Existing {path} failed verification and was not overwritten "
                        f"(use --force to replace): {exc}"
                    ) from exc
            return {
                "tool": plan.tool,
                "status": "already_installed",
                "platform": f"{plan.platform}/{plan.arch}",
                "version": versions.get(plan.binaries[0], ""),
                "versions": versions,
                "source": plan.source,
                "install_dir": str(plan.install_dir),
                "binaries": [str(path) for path in plan.paths],
                "notes": list(plan.notes),
            }

    assets = resolve_cli_tool_assets(plan)
    staging_parent = _staging_root()
    installed_paths: dict[str, Path] = {}
    resolved_version = assets[0].version
    with tempfile.TemporaryDirectory(prefix=f"{tool}-", dir=staging_parent) as work:
        work_dir = Path(work)
        extracted_all: dict[str, Path] = {}
        for asset in assets:
            archive_path = work_dir / asset.name
            _download_file(asset.url, archive_path)
            actual = _sha256_file(archive_path)
            if actual != asset.sha256:
                raise ValueError(
                    f"SHA-256 verification failed for {asset.name}: "
                    f"expected {asset.sha256}, got {actual}"
                )
            extracted = extract_binaries(
                archive_path, asset.archive_format, asset.binaries, work_dir / f"extract-{asset.name}"
            )
            extracted_all.update(extracted)

        for binary in plan.binaries:
            if binary not in extracted_all:
                raise ValueError(f"Expected extracted binary {binary} is missing")
            destination = plan.install_dir / binary
            if (destination.exists() or destination.is_symlink()) and not force:
                try:
                    _version_probe(destination)
                    installed_paths[binary] = destination
                    continue
                except ValueError as exc:
                    raise ValueError(
                        f"Existing {destination} failed verification and was not overwritten "
                        f"(use --force to replace): {exc}"
                    ) from exc
            _atomic_install(extracted_all[binary], destination)
            installed_paths[binary] = destination

    versions = {binary: _version_probe(path) for binary, path in installed_paths.items()}
    return {
        "tool": plan.tool,
        "status": "installed",
        "platform": f"{plan.platform}/{plan.arch}",
        "version": resolved_version,
        "versions": versions,
        "source": plan.source,
        "install_dir": str(plan.install_dir),
        "binaries": [str(installed_paths[b]) for b in plan.binaries],
        "notes": list(plan.notes),
    }


def _path_contains(directory: Path) -> bool:
    raw = os.environ.get("PATH", "")
    target = str(directory.resolve()) if directory.exists() else str(directory)
    for item in raw.split(os.pathsep):
        if not item:
            continue
        try:
            if str(Path(item).expanduser().resolve()) == target:
                return True
        except OSError:
            continue
    return False


def format_install_result(result: dict[str, Any]) -> list[str]:
    """Format CLI output lines for planned, reused, or installed tool states."""
    lines: list[str] = []
    if result["status"] == "planned":
        lines.append(f"{result['tool']} install plan ({result['platform']}):")
        lines.append(f"Source: {result['source']}")
        lines.append(f"Version: {result['version']}")
        for path in result["binaries"]:
            lines.append(f"Install to: {path}")
        for note in result.get("notes", []):
            lines.append(f"Note: {note}")
        lines.append("Dry run: no download or installation performed.")
        return lines

    label = "Already installed" if result["status"] == "already_installed" else "Installed"
    lines.append(f"{label}: {result['tool']} ({result['platform']})")
    lines.append(f"Source: {result['source']}")
    for path in result["binaries"]:
        name = Path(path).name
        ver = result.get("versions", {}).get(name, "")
        lines.append(f"- {path}" + (f" -> {ver}" if ver else ""))
    for note in result.get("notes", []):
        lines.append(f"Note: {note}")
    install_dir = Path(result["install_dir"])
    if not _path_contains(install_dir):
        lines.append(f"Add {install_dir} to PATH to invoke commands directly.")
    return lines
