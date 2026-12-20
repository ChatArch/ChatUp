"""Windows MSI contract, entirely offline on all test hosts."""
import hashlib
from pathlib import Path
import subprocess
import sys
from unittest.mock import MagicMock, Mock

import pytest
from click.testing import CliRunner

from chatup.cli import main
from chatup.setup import desktop, windows_cc_switch as cc
from chatup.utils import platforming


def invoke(*args):
    return CliRunner().invoke(main, list(args))


@pytest.fixture
def windows(monkeypatch, tmp_path):
    monkeypatch.setattr(desktop.platform, "system", lambda: "Windows")
    monkeypatch.setattr(desktop.platform, "machine", lambda: "AMD64")
    monkeypatch.setattr(platforming, "WINDOWS", True)
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "Local AppData"))
    for name in ("ProgramFiles", "ProgramW6432", "ProgramFiles(x86)"):
        monkeypatch.setenv(name, str(tmp_path / "Program Files"))
    monkeypatch.setattr(cc, "_registered_directory", lambda: None)
    monkeypatch.setattr(cc, "_product_info", lambda path: ("CC Switch", "CC Switch", "4.0.59"))
    monkeypatch.setattr(desktop, "_download", lambda *a: pytest.fail("download"))
    monkeypatch.setattr(desktop, "_cache_dir", lambda: pytest.fail("cache"))
    monkeypatch.setattr(desktop, "_run", lambda *a, **kw: pytest.fail("subprocess"))
    return tmp_path / "Local AppData/Programs/CC Switch/cc-switch.exe"


@pytest.mark.parametrize("machine", ["AMD64", "x86_64", "x64", "arm64", "aarch64"])
def test_offline_windows_plan_and_batch(windows, monkeypatch, machine):
    monkeypatch.setattr(desktop.platform, "machine", lambda: machine)
    arm = machine in {"arm64", "aarch64"}
    filename = "CC-Switch-v4.0.59-Windows" + ("-arm64" if arm else "") + ".msi"
    digest = ("6cccd9d550c606a131c43685ff2af0a1b2600ae0e77e8609780c4c1eab01439c" if arm else
              "e02dcbd7bdc820192f054edbd049ef1facf28a4549e18eda3cd0623d4680b193")
    listing = invoke("all", "--list")
    assert listing.exit_code == 0 and "cc-switch - " in listing.output
    for result in (invoke("cc-switch", "--dry-run"),
                   invoke("all", "--only", "CC-SWITCH", "--dry-run", "-I")):
        assert result.exit_code == 0, result.output
        assert f"https://github.com/farion1231/cc-switch/releases/download/v4.0.59/{filename}" in result.output
        assert digest in result.output and str(windows) in result.output
        assert f"msiexec.exe /i {filename} /qn /norestart" in result.output
        assert "publisher signature" not in result.output and "Installation verified" not in result.output
        assert "Dry run" in result.output and not windows.parent.exists()


@pytest.mark.parametrize("location", ["default", "custom", "system"])
def test_windows_reuses_newer_without_running_it(windows, monkeypatch, tmp_path, location):
    binary = windows
    if location == "custom":
        binary = tmp_path / "My app/cc-switch.exe"
        monkeypatch.setattr(cc, "_registered_directory", lambda: binary.parent)
    elif location == "system":
        # Stale per-user remnants must not hide a valid system installation.
        monkeypatch.setattr(cc, "_registered_directory", lambda: tmp_path / "removed")
        windows.parent.mkdir(parents=True)
        binary = tmp_path / "Program Files/CC Switch/cc-switch.exe"
    binary.parent.mkdir(parents=True)
    binary.write_bytes(b"existing")
    monkeypatch.setattr(cc, "_product_info", lambda path: ("CC Switch", "CC Switch", "4.1.0"))
    for result in (invoke("cc-switch", "--dry-run"), invoke("cc-switch"),
                   invoke("all", "--only", "CC-SWITCH", "-I")):
        assert result.exit_code == 0, result.output
        assert "Already installed: CC Switch 4.1.0" in result.output
        assert str(binary) in result.output
    assert binary.read_bytes() == b"existing"


@pytest.mark.parametrize("problem", ["stale", "portable", "wrong_name", "wrong_company", "bad_version"])
def test_windows_protects_invalid_existing_install(windows, monkeypatch, problem):
    if problem == "stale":
        monkeypatch.setattr(cc, "_registered_directory", lambda: windows.parent)
    else:
        windows.parent.mkdir(parents=True)
        marker = windows.with_name("portable.ini")
        marker.write_text("preserve")
        if problem != "portable":
            windows.touch()
            info = ["CC Switch", "CC Switch", "4.0.59"]
            info[["wrong_name", "wrong_company", "bad_version"].index(problem)] = "unknown"
            monkeypatch.setattr(cc, "_product_info", lambda path: tuple(info))
    result = invoke("cc-switch")
    assert result.exit_code == 1 and "Error:" in result.output
    if problem != "stale":
        assert marker.read_text() == "preserve"


@pytest.fixture
def msi(windows, tmp_path, monkeypatch):
    executable = tmp_path / "Win Dir/System32/msiexec.exe"
    executable.parent.mkdir(parents=True)
    executable.touch()
    monkeypatch.setenv("SystemRoot", str(executable.parent.parent))
    cache = tmp_path / "cache"
    cache.mkdir()
    monkeypatch.setattr(desktop, "_cache_dir", lambda: cache)
    payload = b"test MSI"
    monkeypatch.setitem(cc.MSI_SHA256, "x64", hashlib.sha256(payload).hexdigest())
    download = Mock(side_effect=lambda url, path: path.write_bytes(payload))
    monkeypatch.setattr(desktop, "_download", download)
    return executable, cache, download


@pytest.mark.parametrize("exit_code", [0, 3010])
def test_windows_install_and_repeat(windows, msi, monkeypatch, exit_code):
    executable, cache, download = msi

    def install(command, *, check):
        path = Path(command[2])
        assert path.parent.parent == cache.resolve() and path.read_bytes() == b"test MSI"
        assert command == [str(executable), "/i", str(path), "/qn", "/norestart"]
        assert check is False
        windows.parent.mkdir(parents=True)
        windows.touch()
        return subprocess.CompletedProcess(command, exit_code)

    run = Mock(side_effect=install)
    monkeypatch.setattr(desktop, "_run", run)
    result = invoke("cc-switch")
    assert result.exit_code == 0 and "Installed: CC Switch 4.0.59" in result.output
    assert ("requires a restart" in result.output) == (exit_code == 3010)
    assert "Already installed:" in invoke("cc-switch").output
    download.assert_called_once()
    run.assert_called_once()
    assert not list(cache.iterdir())


@pytest.mark.parametrize("problem,expected", [
    ("checksum", "SHA-256"), ("missing", "Cannot verify"), ("version", "Cannot verify"),
    ("installer", "exit 1603"), ("during_download", "Already installed"),
])
def test_windows_install_checks_and_cleanup(windows, msi, monkeypatch, problem, expected):
    _, cache, download = msi
    if problem == "checksum":
        monkeypatch.setitem(cc.MSI_SHA256, "x64", "0" * 64)
    elif problem == "during_download":
        def race(url, path):
            path.write_bytes(b"test MSI")
            windows.parent.mkdir(parents=True)
            windows.touch()
        download.side_effect = race
    else:
        def failed(command, **kwargs):
            if problem == "version":
                windows.parent.mkdir(parents=True)
                windows.touch()
            return subprocess.CompletedProcess(command, 1603 if problem == "installer" else 0)
        monkeypatch.setattr(cc, "_product_info", lambda path: ("CC Switch", "CC Switch", "4.0.58"))
        monkeypatch.setattr(desktop, "_run", failed)
    result = invoke("cc-switch")
    assert result.exit_code == (0 if problem == "during_download" else 1), result.output
    assert expected in result.output and not list(cache.iterdir())


@pytest.mark.parametrize("name", ["InstallDir", ""])
def test_windows_registry_uses_only_install_location(tmp_path, monkeypatch, name):
    registry = MagicMock()
    def read(key, field):
        if field != name:
            raise FileNotFoundError
        return str(tmp_path), registry.REG_SZ
    registry.QueryValueEx.side_effect = read
    monkeypatch.setitem(sys.modules, "winreg", registry)
    assert cc._registered_directory() == tmp_path
    registry.OpenKey.assert_called_once_with(registry.HKEY_CURRENT_USER, r"Software\ccswitch\CC Switch")
