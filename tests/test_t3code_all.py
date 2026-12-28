"""T3 Code defaults, offline previews and host-filtered batch selection."""
import platform
from pathlib import Path

import pytest
from click.testing import CliRunner

from chatup.cli import main
from chatup.commands import all as batch
from chatup.setup import desktop, t3code


@pytest.mark.parametrize("system,machine,expected", [
    ("Darwin", "arm64", {"t3code desktop", "t3code cli"}),
    ("Darwin", "x86_64", {"t3code desktop"}),
    ("Windows", "AMD64", {"t3code desktop"}),
    ("Linux", "x86_64", {"t3code cli"}),
    ("Linux", "arm64", {"t3code cli"}),
    ("Linux", "i686", set()),
])
def test_supported_t3code_actions(monkeypatch, tmp_path, system, machine, expected):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr(platform, "system", lambda: system)
    monkeypatch.setattr(platform, "machine", lambda: machine)
    monkeypatch.setattr(platform, "mac_ver", lambda: ("13.0", (), ""))
    assert {p for p in batch.supported_items() if p.startswith("t3code")} == expected


def test_linux_default_and_parent_preview(monkeypatch):
    monkeypatch.setattr(platform, "system", lambda: "Linux")
    calls = []

    def install(*, dry_run):
        calls.append(dry_run)
        return {"status": "planned", "binary": "/user/bin/t3", "platform": "Linux",
                "url": "https://example.org/install.sh", "sha256": "1234"}

    monkeypatch.setattr(t3code, "setup_t3code_cli", install)
    for args in (["--dry-run"], ["--dry-run", "cli"], ["cli", "--dry-run"]):
        result = CliRunner().invoke(main, ["t3code", *args])
        assert result.exit_code == 0, result.output
        assert "Dry run" in result.output and "/user/bin/t3" in result.output
    assert calls == [True, True, True]


def test_windows_parent_preview_and_batch_agreements(monkeypatch):
    monkeypatch.setattr(platform, "system", lambda: "Windows")
    monkeypatch.setattr(platform, "machine", lambda: "AMD64")
    calls = []

    def install(app, **kwargs):
        calls.append((app, kwargs["dry_run"], kwargs["yes"]))
        return {"app": "T3 Code", "platform": "Windows",
                "status": "planned" if kwargs["dry_run"] else "installed"}

    monkeypatch.setattr(desktop, "setup_desktop_app", install)
    preview = CliRunner().invoke(main, ["t3code", "--dry-run", "desktop"])
    assert preview.exit_code == 0 and calls == [("t3code", True, False)]
    args = ["all", "--only", "t3code desktop", "-I", "--yes"]
    plan = CliRunner().invoke(main, [*args, "--dry-run"])
    assert plan.exit_code == 0 and len(calls) == 1
    assert "Would run: chatup t3code desktop" in plan.output
    applied = CliRunner().invoke(main, args)
    assert applied.exit_code == 0, applied.output
    assert calls[1:] == [("t3code", False, True)]
    assert "--yes" not in batch._selected_args("t3code cli", sudo=False, yes=True, interactive=None)


def test_linux_shortcut_reports_launcher_outside_path(monkeypatch, tmp_path):
    monkeypatch.setattr(platform, "system", lambda: "Linux")
    monkeypatch.setenv("PATH", "")
    binary = tmp_path / "bin" / "t3"
    monkeypatch.setattr(t3code, "setup_t3code_cli", lambda **kwargs: {
        "status": "installed", "version": "0.1.16", "binary": str(binary),
    })
    result = CliRunner().invoke(main, ["t3code"])
    assert result.exit_code == 0, result.output
    assert str(binary) in result.output and "PATH" in result.output


def test_existing_launcher_preview_avoids_installer_and_verification(monkeypatch, tmp_path):
    monkeypatch.setattr(platform, "system", lambda: "Linux")
    monkeypatch.setattr(platform, "machine", lambda: "x86_64")
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    launcher = tmp_path / ".local/bin/t3"
    launcher.parent.mkdir(parents=True)
    launcher.touch()
    monkeypatch.setattr(t3code, "_install", lambda *a: pytest.fail("installer ran"))
    monkeypatch.setattr(t3code, "_verify", lambda *a: pytest.fail("launcher ran"))
    result = CliRunner().invoke(main, ["t3code", "cli", "--dry-run"])
    assert result.exit_code == 0, result.output
    assert f"Verify existing launcher: {launcher}" in result.output
    assert "Installer:" not in result.output
