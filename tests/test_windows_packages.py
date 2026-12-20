"""Exercise WinGet discovery and verification without running an installer."""

import subprocess
from unittest.mock import Mock

import pytest

from chatup.setup import windows


@pytest.fixture
def winget(monkeypatch):
    monkeypatch.setattr(windows.platform, "system", lambda: "Windows")
    monkeypatch.setattr(windows.platform, "machine", lambda: "AMD64")
    monkeypatch.setattr(windows.shutil, "which", lambda name: "C:/Apps/winget.exe")
    run = Mock()
    monkeypatch.setattr(windows.subprocess, "run", run)
    return run


def result(code=0, output=""):
    return subprocess.CompletedProcess([], code, output, "")


@pytest.mark.parametrize("system,machine,expected", [
    ("Windows", "AMD64", True), ("Windows", "arm64", True),
    ("Windows", "x86", False), ("Linux", "amd64", False), ("Darwin", "arm64", False),
])
def test_supported_is_offline(monkeypatch, system, machine, expected):
    monkeypatch.setattr(windows.platform, "system", lambda: system)
    monkeypatch.setattr(windows.platform, "machine", lambda: machine)
    monkeypatch.setattr(windows.shutil, "which", lambda _: pytest.fail("must not inspect WinGet"))
    assert windows.supported() is expected


def test_offline_plan_uses_only_exact_source_and_catalog(winget):
    assert windows.DEFAULT_PACKAGES == ("git", "7zip", "terminal")
    assert windows.CATALOG["notepad++"] == "Notepad++.Notepad++"
    for name, package_id in windows.CATALOG.items():
        assert windows.install_command(name) == [
            "winget", "install", "--id", package_id, "--exact", "--source", "winget",
            "--disable-interactivity", "--accept-source-agreements", "--silent",
            "--no-upgrade", "--accept-package-agreements",
        ]
    with pytest.raises(ValueError, match="Unknown"):
        windows.install_packages(["git", "--force"])
    assert windows.install_packages([]) == []
    winget.assert_not_called()


@pytest.mark.parametrize("missing", [0x8A150014, 0x8A150014 - 2**32])
def test_install_only_missing_packages_once_and_verify(winget, missing):
    winget.side_effect = [
        result(0, "Git  Git.Git  2.56.0.2  2.56.1.2"),
        result(missing), result(), result(0, "7-Zip  7zip.7zip  25.01"),
    ]
    assert windows.install_packages(["git", "7zip", "git", "7zip"]) == ["7zip"]
    commands = [call.args[0] for call in winget.call_args_list]
    assert [cmd[1] for cmd in commands] == ["list", "list", "install", "list"]
    assert commands[2] == ["C:/Apps/winget.exe", *windows.install_command("7zip")[1:]]
    assert commands[1] == commands[3] == [
        "C:/Apps/winget.exe", "list", "--id", "7zip.7zip", "--exact",
        "--source", "winget", "--disable-interactivity", "--accept-source-agreements",
    ]


def test_unsupported_or_missing_winget_fails_before_query(winget, monkeypatch):
    monkeypatch.setattr(windows.shutil, "which", lambda _: None)
    with pytest.raises(RuntimeError, match="getwinget"):
        windows.install_packages(["git"])
    monkeypatch.setattr(windows.platform, "system", lambda: "Linux")
    with pytest.raises(RuntimeError, match="Windows"):
        windows.install_packages(["git"])
    winget.assert_not_called()


@pytest.mark.parametrize("probe,message", [
    (result(0, "Git.Git.GUI 2.0"), "Cannot confirm"),
    (result(0x8A15000F, "source unavailable"), "0x8A15000F"),
    (subprocess.TimeoutExpired(["winget", "list"], 120), "timed out"),
])
def test_unreliable_list_never_attempts_install(winget, probe, message):
    winget.side_effect = [probe]
    with pytest.raises(RuntimeError, match=message):
        windows.install_packages(["git"])
    assert winget.call_count == 1


@pytest.mark.parametrize("after_probe,message", [
    ([result(0x8A150014)], "install failed"),
    ([result(), result(0x8A150014)], "verification failed"),
    ([result(), result(0, "Git.Git.GUI 2.0")], "Cannot confirm"),
])
def test_install_or_verification_failure_stops_batch(winget, after_probe, message):
    winget.side_effect = [result(0x8A150014), *after_probe]
    with pytest.raises(RuntimeError, match=message):
        windows.install_packages(["git", "7zip"])
    assert winget.call_count == len(after_probe) + 1
