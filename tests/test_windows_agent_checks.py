"""Verify setup decisions without installing software or reading account files."""

import subprocess
from unittest.mock import Mock

import pytest
from click.testing import CliRunner

from chatup.cli import main
from chatup.setup import claude, cursor_agent, hermes, nodejs


def test_claude_install_only_without_tty_or_token(monkeypatch, tmp_path):
    home = tmp_path / "claude"
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(home))
    monkeypatch.setattr(claude, "_load_existing_claude_config", lambda *_: pytest.fail("read account"))
    monkeypatch.setattr(nodejs, "ensure_nodejs_requirement", lambda **kwargs: None)
    monkeypatch.setattr(nodejs, "should_install_global_npm_package", lambda *args, **kwargs: True)
    install = Mock(return_value=subprocess.CompletedProcess([], 0))
    monkeypatch.setattr(nodejs, "run_npm_command", install)
    result = CliRunner().invoke(main, ["claude", "--install-only"])
    assert result.exit_code == 0, result.output
    install.assert_called_once_with(["install", "-g", "@anthropic-ai/claude-code"])
    assert not home.exists()


@pytest.fixture
def cursor_version(monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.setattr(cursor_agent, "_install_cursor_agent_if_needed", lambda: False)
    monkeypatch.setattr(cursor_agent, "_resolve_cursor_agent_binary", lambda: "cursor-agent.cmd")
    run = Mock(return_value=subprocess.CompletedProcess([], 17, "private-output", "private-error"))
    monkeypatch.setattr(cursor_agent.subprocess, "run", run)
    return run


@pytest.mark.parametrize("extra", [[], ["--install-only"]])
def test_cursor_reports_failed_version_check(cursor_version, extra):
    result = CliRunner().invoke(main, ["cursor-agent", *extra, "--verify", "-I"])
    assert result.exit_code != 0
    assert "cursor-agent --version failed (exit 17)" in result.output
    assert "private-" not in result.output
    assert cursor_version.call_args.args[0] == ["cursor-agent.cmd", "--version"]


def test_cursor_install_only_honors_no_verify(cursor_version):
    result = CliRunner().invoke(main, ["cursor-agent", "--install-only", "--no-verify", "-I"])
    assert result.exit_code == 0, result.output
    cursor_version.assert_not_called()


def test_cursor_install_only_verifies_without_writing_config(cursor_version, tmp_path):
    cursor_version.return_value = subprocess.CompletedProcess([], 0, "1.0", "")
    result = cursor_agent.setup_cursor_agent(install_only=True, interactive=False)
    assert result["verification"]["returncode"] == 0
    assert not (tmp_path / ".cursor").exists()


def test_cursor_install_only_bypasses_auth_wrapper(cursor_version, monkeypatch, tmp_path):
    target = tmp_path / "official.exe"
    wrapper = tmp_path / "cursor-agent.cmd"
    wrapper.write_text(f'rem {cursor_agent.WRAPPER_MARKER}\nset "CHATUP_CURSOR_AGENT_OFFICIAL={target}"\n')
    monkeypatch.setattr(cursor_agent, "_resolve_cursor_agent_binary", lambda: str(wrapper))
    cursor_version.return_value = subprocess.CompletedProcess([], 0, "1.0", "")
    cursor_agent.setup_cursor_agent(install_only=True, interactive=False)
    assert cursor_version.call_args.args[0] == [str(target), "--version"]


def test_cursor_rejects_empty_version_output(cursor_version):
    cursor_version.return_value = subprocess.CompletedProcess([], 0, "", "")
    result = CliRunner().invoke(main, ["cursor-agent", "--install-only", "-I"])
    assert result.exit_code == 1 and "no output" in result.output


@pytest.fixture
def windows_hermes(monkeypatch, tmp_path):
    monkeypatch.setattr(hermes, "is_windows", lambda: True)
    monkeypatch.setattr(hermes.shutil, "which", lambda _: None)
    monkeypatch.setattr(hermes, "_download_installer", lambda: pytest.fail("unexpected download"))
    home = tmp_path / "hermes"
    home.mkdir()
    return home


def test_hermes_reuses_existing_windows_install_offline(windows_hermes, monkeypatch):
    home = windows_hermes
    (home / "bin").mkdir()
    (home / "bin" / "hermes.exe").touch()
    monkeypatch.setattr(hermes, "_resolve_installer", lambda *args: pytest.fail("resolved installer"))
    result = CliRunner().invoke(main, ["hermes", "--hermes-home", str(home), "--install-only", "-I"])
    assert result.exit_code == 0, result.output
    assert "skipping installer" in result.output


@pytest.mark.parametrize("creates_launcher", [True, False])
def test_hermes_empty_home_is_not_installed(windows_hermes, monkeypatch, creates_launcher):
    home = windows_hermes
    script = home.parent / "install.ps1"
    script.touch()

    def install(path, target):
        assert path == script and target == home
        if creates_launcher:
            (home / "bin").mkdir()
            (home / "bin" / "hermes.cmd").touch()

    installer = Mock(side_effect=install)
    monkeypatch.setattr(hermes, "_run_installer", installer)
    args = ["hermes", "--hermes-home", str(home), "--installer", str(script), "--install-only", "-I"]
    result = CliRunner().invoke(main, args)
    installer.assert_called_once_with(script, home)
    if creates_launcher:
        assert result.exit_code == 0, result.output
    else:
        assert result.exit_code != 0 and "no launcher" in result.output
