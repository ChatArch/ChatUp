"""Exercise both the Windows selector and its dispatch from the shared CLI."""
import importlib
from unittest.mock import Mock

import pytest
from click.testing import CliRunner

from chatup.cli import main
from chatup.commands import windows as cli
from chatup.setup import windows

batch = importlib.import_module("chatup.commands.all")


def invoke(*args):
    return CliRunner().invoke(main, args)


@pytest.fixture
def installer(monkeypatch):
    monkeypatch.setattr(windows.platform, "system", lambda: "Windows")
    monkeypatch.setattr(windows.platform, "machine", lambda: "AMD64")
    install = Mock(return_value=[])
    monkeypatch.setattr(windows, "install_packages", install)
    return install


def test_portable_windows_catalog_and_preview(installer, monkeypatch):
    monkeypatch.setattr(windows.platform, "system", lambda: "Linux")
    listing = invoke("windows", "--list")
    assert listing.exit_code == 0
    assert listing.output.count("[x]") == 3
    assert "[ ] vscode (Microsoft.VisualStudioCode)" in listing.output
    result = invoke("windows", "--dry-run", "--app", "Git", "--app", "git", "--package", "vscode", "-I")
    assert result.exit_code == 0, result.output
    assert result.output.count("winget install") == 2
    assert result.output.count("Git.Git") == 1
    assert "Microsoft.VisualStudioCode" in result.output and "7zip.7zip" not in result.output
    assert invoke("windows", "--yes").exit_code != 0
    assert invoke("windows", "--app", "unknown", "--yes").exit_code != 0
    installer.assert_not_called()


def test_windows_confirmation_and_verification(installer):
    denied = invoke("windows", "--app", "git", "-I")
    assert denied.exit_code != 0 and "--yes" in denied.output
    installer.assert_not_called()
    installer.return_value = ["git"]
    result = invoke("windows", "--app", "git", "--yes", "-I")
    assert result.exit_code == 0 and "Installed and verified: git" in result.output
    installer.assert_called_once_with(["git"])


def test_windows_checkbox_and_cancellation(installer, monkeypatch):
    monkeypatch.setattr(cli, "resolve_interactive_mode", lambda *a, **k: (True, True, True, False, True))
    picker = Mock(return_value=[])
    monkeypatch.setattr(cli, "ask_checkbox", picker)
    assert "Nothing changed" in invoke("windows", "-i").output
    assert picker.call_args.kwargs["default_values"] == list(windows.DEFAULT_PACKAGES)
    picker.return_value = ["terminal"]
    monkeypatch.setattr(cli.click, "confirm", lambda *a, **k: False)
    result = invoke("all", "--only", "windows", "--only", "doctor")
    assert result.exit_code != 0 and "Running: chatup doctor" not in result.output
    installer.assert_not_called()
    monkeypatch.setattr(cli.click, "confirm", lambda *a, **k: True)
    assert invoke("windows", "-i").exit_code == 0
    installer.assert_called_once_with(["terminal"])


def test_all_windows_preview_and_host_filter(installer):
    assert batch._supported("windows", "Windows", "ARM64")
    assert not batch._supported("windows", "Windows", "x86")
    assert not batch._supported("windows", "Darwin", "arm64")
    assert not batch._supported("windows", "Linux", "amd64")
    items = batch.supported_items()
    assert "windows" in items and not {"linux", "macos"}.intersection(items)
    result = invoke("all", "--only", "windows", "--dry-run", "--yes", "-I")
    assert result.exit_code == 0 and "Would run: chatup windows" in result.output
    assert result.output.count("winget install") == 3
    assert invoke("all", "--only", "windows", "-I").exit_code != 0
    installer.assert_not_called()


def test_all_windows_run_once_and_report_failures(installer):
    args = ("all", "--only", "windows", "--only", "windows", "--only", "doctor", "--yes", "--sudo", "-I")
    result = invoke(*args)
    assert result.exit_code == 0, result.output
    assert "already installed" in result.output
    installer.assert_called_once_with(list(windows.DEFAULT_PACKAGES))
    installer.side_effect = RuntimeError("WinGet offline")
    result = invoke(*args)
    assert result.exit_code != 0 and "WinGet offline" in result.output
    assert "Running: chatup doctor" in result.output
    assert "Actions failed: windows" in result.output
