"""Tests for standalone non-Homebrew CLI tool installers."""
from __future__ import annotations

import hashlib
import importlib
import io
import tarfile
from pathlib import Path
import zipfile

from click.testing import CliRunner
import pytest

from chatup.cli import main
from chatup.setup import cli_tools


def _make_zip(path: Path, files: dict[str, bytes]) -> str:
    with zipfile.ZipFile(path, "w") as bundle:
        for name, data in files.items():
            bundle.writestr(name, data)
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _make_tar(path: Path, files: dict[str, bytes], mode: str = "w:gz") -> str:
    with tarfile.open(path, mode) as tar:
        for name, data in files.items():
            info = tarfile.TarInfo(name=name)
            info.size = len(data)
            info.mode = 0o755
            tar.addfile(info, io.BytesIO(data))
    return hashlib.sha256(path.read_bytes()).hexdigest()


@pytest.mark.parametrize(
    "tool,system,machine,expected_bins",
    [
        ("ffmpeg", "Darwin", "arm64", ("ffmpeg", "ffprobe")),
        ("ffmpeg", "Linux", "x86_64", ("ffmpeg", "ffprobe")),
        ("ffmpeg", "Windows", "AMD64", ("ffmpeg.exe", "ffprobe.exe")),
        ("git-lfs", "Darwin", "arm64", ("git-lfs",)),
        ("git-lfs", "Linux", "aarch64", ("git-lfs",)),
        ("git-lfs", "Windows", "AMD64", ("git-lfs.exe",)),
        ("tmux", "Darwin", "arm64", ("tmux",)),
        ("tmux", "Linux", "x86_64", ("tmux",)),
        ("ripgrep", "Darwin", "arm64", ("rg",)),
        ("ripgrep", "Linux", "x86_64", ("rg",)),
        ("ripgrep", "Windows", "AMD64", ("rg.exe",)),
        ("aria2", "Linux", "x86_64", ("aria2c",)),
        ("aria2", "Linux", "aarch64", ("aria2c",)),
        ("aria2", "Windows", "AMD64", ("aria2c.exe",)),
        ("pwgen", "Darwin", "arm64", ("pwgen",)),
        ("pwgen", "Linux", "x86_64", ("pwgen",)),
    ],
)
def test_plan_cli_tool_install_supported_platforms(tool, system, machine, expected_bins, tmp_path):
    plan = cli_tools.plan_cli_tool_install(
        tool, install_dir=tmp_path, system=system, machine=machine
    )
    assert plan.tool == tool
    assert plan.binaries == expected_bins
    assert plan.paths == tuple(tmp_path / name for name in expected_bins)


@pytest.mark.parametrize(
    "tool,system,machine,match",
    [
        ("tmux", "Windows", "AMD64", "not Windows"),
        ("aria2", "Darwin", "arm64", "no verified unpatched prebuilt macOS binary"),
        ("aria2", "Windows", "ARM64", "x86_64 only"),
        ("pwgen", "Windows", "AMD64", "not Windows"),
        ("pwgen", "Darwin", "arm64", "pinned 2.08 release"),
        ("ffmpeg", "Linux", "x86_64", "latest release"),
        ("git-lfs", "FreeBSD", "amd64", "Unsupported operating system"),
        ("ripgrep", "Linux", "riscv64", "Unsupported architecture"),
    ],
)
def test_plan_cli_tool_install_rejects_unsupported(tool, system, machine, match):
    if tool == "ffmpeg":
        kwargs = {"version": "9.1"}
    elif tool == "pwgen" and system != "Windows":
        kwargs = {"version": "2.07"}
    else:
        kwargs = {}
    with pytest.raises(ValueError, match=match):
        cli_tools.plan_cli_tool_install(tool, system=system, machine=machine, **kwargs)


@pytest.mark.parametrize(
    "system,machine,expected",
    [
        ("Darwin", "arm64", {"ffmpeg", "git-lfs", "tmux", "ripgrep", "pwgen"}),
        ("Linux", "x86_64", {"ffmpeg", "git-lfs", "tmux", "ripgrep", "aria2", "pwgen"}),
        ("Windows", "AMD64", {"ffmpeg", "git-lfs", "ripgrep", "aria2"}),
        ("Windows", "ARM64", {"ffmpeg", "git-lfs", "ripgrep"}),
    ],
)
def test_all_command_filters_cli_tools_by_host(monkeypatch, system, machine, expected):
    batch = importlib.import_module("chatup.commands.all")
    monkeypatch.setattr(batch.platform, "system", lambda: system)
    monkeypatch.setattr(batch.platform, "machine", lambda: machine)
    found = {
        path
        for path in batch.supported_items()
        if path in {"ffmpeg", "git-lfs", "tmux", "ripgrep", "aria2", "pwgen"}
    }
    assert found == expected


def test_dry_run_never_downloads_or_creates_dir(monkeypatch, tmp_path):
    monkeypatch.setattr(cli_tools.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(cli_tools.platform, "machine", lambda: "arm64")
    monkeypatch.setattr(cli_tools, "_fetch_json", lambda *a, **k: pytest.fail("network call"))
    monkeypatch.setattr(cli_tools, "_download_file", lambda *a, **k: pytest.fail("download call"))
    target = tmp_path / "missing-bin"
    for cmd in ("ffmpeg", "git-lfs", "tmux", "ripgrep", "pwgen"):
        res = CliRunner().invoke(main, [cmd, "--dry-run", "--install-dir", str(target), "-I"])
        assert res.exit_code == 0, (cmd, res.output)
        assert "Dry run: no download or installation performed." in res.output
        assert not target.exists()
        if cmd == "pwgen":
            assert "Version: 2.08" in res.output


def test_checksum_manifest_and_digest_consistency():
    sha = "a" * 64
    other = "b" * 64
    assert cli_tools._parse_checksum_manifest(f"{sha} *git-lfs-darwin-arm64-v3.8.1.zip\n", "git-lfs-darwin-arm64-v3.8.1.zip") == sha
    assert cli_tools._parse_checksum_manifest(f"{sha}  ffmpeg.zip\n", "ffmpeg.zip") == sha
    assert cli_tools._require_consistent_sha256(asset_name="x", api_digest=sha, manifest_digest=sha) == sha
    with pytest.raises(ValueError, match="mismatch"):
        cli_tools._require_consistent_sha256(asset_name="x", api_digest=sha, manifest_digest=other)
    with pytest.raises(ValueError, match="No verified SHA-256"):
        cli_tools._require_consistent_sha256(asset_name="x", api_digest=None, manifest_digest=None)


def test_extract_binaries_rejects_traversal_and_extracts_bin_entry(tmp_path):
    archive = tmp_path / "ffmpeg.tar.xz"
    _make_tar(
        archive,
        {
            "ffmpeg-n9.1-linux64-gpl/bin/ffmpeg": b"ff-bin",
            "ffmpeg-n9.1-linux64-gpl/bin/ffprobe": b"fp-bin",
            "../evil": b"bad",
        },
        mode="w:xz",
    )
    out = tmp_path / "out"
    extracted = cli_tools.extract_binaries(archive, "tar.xz", ("ffmpeg", "ffprobe"), out)
    assert extracted["ffmpeg"].read_bytes() == b"ff-bin"
    assert extracted["ffprobe"].read_bytes() == b"fp-bin"
    assert not (tmp_path / "evil").exists()


def test_extract_binaries_zip_skips_symlinks(tmp_path):
    archive = tmp_path / "tool.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        sym = zipfile.ZipInfo("tmux")
        sym.create_system = 3
        sym.external_attr = 0o120777 << 16
        bundle.writestr(sym, "/etc/passwd")
    with pytest.raises(ValueError, match="Could not find executable 'tmux'"):
        cli_tools.extract_binaries(archive, "zip", ("tmux",), tmp_path / "out")


def test_resolve_ffmpeg_darwin_and_btbn_linux(monkeypatch):
    monkeypatch.setattr(
        cli_tools,
        "_resolve_redirect_url",
        lambda url: url.replace("/redirect/latest/", "/download/").replace("/release/", "/1795207104_9.1/"),
    )
    monkeypatch.setattr(
        cli_tools,
        "_fetch_text",
        lambda url: f"{'1' * 64}  ffmpeg.zip\n" if "ffmpeg.zip" in url else f"{'2' * 64}  ffprobe.zip\n",
    )
    mac_plan = cli_tools.plan_cli_tool_install("ffmpeg", system="Darwin", machine="arm64")
    mac_assets = cli_tools.resolve_cli_tool_assets(mac_plan)
    assert [a.name for a in mac_assets] == ["ffmpeg.zip", "ffprobe.zip"]
    assert mac_assets[0].version == "9.1"

    monkeypatch.setattr(
        cli_tools,
        "_github_release",
        lambda repo, version, tag_prefix="": {
            "tag_name": "latest",
            "assets": [
                {
                    "name": "ffmpeg-n8.1-latest-linux64-gpl-8.1.tar.xz",
                    "browser_download_url": "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-n8.1-latest-linux64-gpl-8.1.tar.xz",
                    "digest": f"sha256:{'3' * 64}",
                },
                {
                    "name": "ffmpeg-n9.1-latest-linux64-gpl-9.1.tar.xz",
                    "browser_download_url": "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-n9.1-latest-linux64-gpl-9.1.tar.xz",
                    "digest": f"sha256:{'4' * 64}",
                },
            ],
        },
    )
    linux_plan = cli_tools.plan_cli_tool_install("ffmpeg", system="Linux", machine="x86_64")
    linux_assets = cli_tools.resolve_cli_tool_assets(linux_plan)
    assert len(linux_assets) == 1
    assert linux_assets[0].version == "9.1"
    assert linux_assets[0].sha256 == "4" * 64


def test_setup_cli_tool_installs_verifies_and_reuses(monkeypatch, tmp_path):
    monkeypatch.setattr(cli_tools.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(cli_tools.platform, "machine", lambda: "arm64")
    payload = tmp_path / "src-tmux.tar.gz"
    sha = _make_tar(payload, {"tmux": b"tmux-binary"})
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path / "chatarch"))
    monkeypatch.setattr(
        cli_tools,
        "resolve_cli_tool_assets",
        lambda plan: [
            cli_tools.CliToolAsset(
                name="tmux-3.8a-macos-arm64.tar.gz",
                url="https://github.com/tmux/tmux-builds/releases/download/v3.8a/tmux-3.8a-macos-arm64.tar.gz",
                sha256=sha,
                archive_format="tar.gz",
                version="3.8a",
                binaries=("tmux",),
            )
        ],
    )
    downloads = []

    def fake_download(url, dest):
        downloads.append(url)
        dest.write_bytes(payload.read_bytes())

    class FakeProc:
        returncode = 0
        stdout = "tmux 3.8a\n"
        stderr = ""

    monkeypatch.setattr(cli_tools, "_download_file", fake_download)
    monkeypatch.setattr(cli_tools.subprocess, "run", lambda cmd, **kwargs: FakeProc())
    install_dir = tmp_path / "bin"
    first = cli_tools.setup_cli_tool("tmux", install_dir=install_dir)
    assert first["status"] == "installed"
    assert first["versions"]["tmux"] == "tmux 3.8a"
    assert len(downloads) == 1

    second = cli_tools.setup_cli_tool("tmux", install_dir=install_dir)
    assert second["status"] == "already_installed"
    assert len(downloads) == 1


def test_setup_cli_tool_rejects_bad_sha256_and_preserves_existing(monkeypatch, tmp_path):
    monkeypatch.setattr(cli_tools.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(cli_tools.platform, "machine", lambda: "arm64")
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path / "chatarch"))
    payload = tmp_path / "src-rg.zip"
    _make_zip(payload, {"rg": b"bad"})
    monkeypatch.setattr(
        cli_tools,
        "resolve_cli_tool_assets",
        lambda plan: [
            cli_tools.CliToolAsset(
                name="ripgrep.zip",
                url="https://github.com/BurntSushi/ripgrep/releases/download/16.0.0/ripgrep.zip",
                sha256="f" * 64,
                archive_format="zip",
                version="16.0.0",
                binaries=("rg",),
            )
        ],
    )
    monkeypatch.setattr(cli_tools, "_download_file", lambda url, dest: dest.write_bytes(payload.read_bytes()))
    install_dir = tmp_path / "bin"
    with pytest.raises(ValueError, match="SHA-256 verification failed"):
        cli_tools.setup_cli_tool("ripgrep", install_dir=install_dir)
    assert not (install_dir / "rg").exists()

    install_dir.mkdir(parents=True, exist_ok=True)
    bad = install_dir / "rg"
    bad.write_bytes(b"broken")
    bad.chmod(0o755)

    class BrokenProc:
        returncode = 0
        stdout = "broken\n"
        stderr = ""

    monkeypatch.setattr(cli_tools.subprocess, "run", lambda cmd, **kwargs: BrokenProc())
    with pytest.raises(ValueError, match="failed verification and was not overwritten"):
        cli_tools.setup_cli_tool("ripgrep", install_dir=install_dir)


def test_validate_https_url_rejects_http():
    with pytest.raises(ValueError, match="non-HTTPS"):
        cli_tools._validate_https_url("http://example.com/tool.zip")


def test_extract_source_tarball_validates_entries(tmp_path):
    good = tmp_path / "good.tar.gz"
    _make_tar(good, {"pwgen-2.08/configure": b"#!/bin/sh\n", "pwgen-2.08/pwgen.c": b"int main(){}\n"})
    src_dir = cli_tools._extract_source_tarball(good, tmp_path / "extract-good")
    assert src_dir.name == "pwgen-2.08"
    assert (src_dir / "configure").is_file()

    bad_traversal = tmp_path / "traversal.tar.gz"
    _make_tar(bad_traversal, {"../escape": b"bad"})
    with pytest.raises(ValueError, match="Unsafe path"):
        cli_tools._extract_source_tarball(bad_traversal, tmp_path / "extract-traversal")

    bad_link = tmp_path / "link.tar.gz"
    with tarfile.open(bad_link, "w:gz") as tar:
        info = tarfile.TarInfo(name="pwgen-2.08/evil")
        info.type = tarfile.SYMTYPE
        info.linkname = "/etc/passwd"
        tar.addfile(info)
    with pytest.raises(ValueError, match="Refusing link entry"):
        cli_tools._extract_source_tarball(bad_link, tmp_path / "extract-link")

    bad_multi = tmp_path / "multi.tar.gz"
    _make_tar(bad_multi, {"dir-a/a": b"a", "dir-b/b": b"b"})
    with pytest.raises(ValueError, match="single top-level directory"):
        cli_tools._extract_source_tarball(bad_multi, tmp_path / "extract-multi")


def test_pwgen_smoke_probe_never_echoes_secret(monkeypatch, tmp_path):
    binary = tmp_path / "pwgen"
    binary.write_bytes(b"bin")
    binary.chmod(0o755)
    sample = "A1b2C3d4E5f6G7h8"

    class OkProc:
        returncode = 0
        stdout = f"{sample}\n"
        stderr = ""

    monkeypatch.setattr(cli_tools.subprocess, "run", lambda cmd, **kwargs: OkProc())
    probe = cli_tools._version_probe(binary)
    assert sample not in probe
    assert "verified" in probe

    class BadProc:
        returncode = 0
        stdout = "not-a-valid-token\n"
        stderr = ""

    monkeypatch.setattr(cli_tools.subprocess, "run", lambda cmd, **kwargs: BadProc())
    with pytest.raises(ValueError, match="Unexpected smoke-test output"):
        cli_tools._version_probe(binary)


def test_setup_pwgen_builds_verifies_and_reuses(monkeypatch, tmp_path):
    monkeypatch.setattr(cli_tools.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(cli_tools.platform, "machine", lambda: "arm64")
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path / "chatarch"))
    tarball = tmp_path / "pwgen-2.08.tar.gz"
    sha = _make_tar(tarball, {"pwgen-2.08/configure": b"#!/bin/sh\n"})
    monkeypatch.setattr(cli_tools, "PWGEN_SHA256", sha)
    monkeypatch.setattr(cli_tools, "_download_file", lambda url, dest: dest.write_bytes(tarball.read_bytes()))
    monkeypatch.setattr(cli_tools.shutil, "which", lambda name: f"/usr/bin/{name}")
    calls = []
    sample = "Z9y8X7w6V5u4T3s2"

    class FakeProc:
        def __init__(self, stdout=""):
            self.returncode = 0
            self.stdout = stdout
            self.stderr = ""

    def fake_run(cmd, cwd=None, **kwargs):
        calls.append((cmd, cwd))
        if cmd[0].endswith("make"):
            (Path(cwd) / "pwgen").write_bytes(b"built-pwgen")
            return FakeProc()
        if str(cmd[0]).endswith("pwgen"):
            return FakeProc(f"{sample}\n")
        return FakeProc()

    monkeypatch.setattr(cli_tools.subprocess, "run", fake_run)
    install_dir = tmp_path / "bin"
    first = cli_tools.setup_cli_tool("pwgen", install_dir=install_dir)
    assert first["status"] == "installed"
    assert first["version"] == cli_tools.PWGEN_VERSION
    assert sample not in "\n".join(cli_tools.format_install_result(first))
    assert any("CFLAGS=-O2 -std=gnu17" in cmd for cmd, _ in calls)
    assert (install_dir / "pwgen").read_bytes() == b"built-pwgen"

    second = cli_tools.setup_cli_tool("pwgen", install_dir=install_dir)
    assert second["status"] == "already_installed"
    assert sample not in "\n".join(cli_tools.format_install_result(second))
