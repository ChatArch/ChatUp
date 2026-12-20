"""Do not use real Lark credentials, accounts or Node installations."""

import platform
import subprocess
from unittest.mock import Mock

import pytest
from click.testing import CliRunner

from chatup.cli import main
from chatup.setup import lark_cli as lark
from chatup.utils import platforming


@pytest.fixture
def native(monkeypatch, tmp_path):
    monkeypatch.setattr(platforming, "WINDOWS", True)
    monkeypatch.setattr(platform, "system", lambda: "Windows")
    for key in list(lark.os.environ):
        if key.startswith(("HERMES_", "OPENCLAW_")) or key == "LARK_CHANNEL":
            monkeypatch.delenv(key)
    monkeypatch.setenv("LARKSUITE_CLI_CONFIG_DIR", str(tmp_path / "unused"))
    monkeypatch.setattr(lark, "CHATARCH_ENV_DIR", tmp_path / "envs")
    monkeypatch.setattr(lark, "_load_saved_feishu_values", lambda: {})
    monkeypatch.setattr(lark, "split_config_sources", lambda *_: ({}, {}))
    monkeypatch.setattr(lark, "ensure_nodejs_requirement", lambda **kw: pytest.fail("Node bootstrap"))
    monkeypatch.setattr(lark, "_detect_nodejs_runtime", lambda: pytest.fail("Node probe"))
    launcher = str(tmp_path / "Program Files" / "lark-cli.exe")
    monkeypatch.setattr(lark.shutil, "which", lambda name: launcher if name == "lark-cli.exe" else None)
    runner = Mock(return_value=subprocess.CompletedProcess([], 0, "lark-cli version 1.0.101", ""))
    monkeypatch.setattr(lark.subprocess, "run", runner)
    return launcher, runner


def test_uppercase_and_install_only_are_read_only(native, monkeypatch, tmp_path):
    launcher, runner = native
    monkeypatch.setattr(lark, "_get_lark_cli_config_path", lambda: pytest.fail("read config"))
    for cmd in ("LARK-CLI", "lark-cli"):
        result = CliRunner().invoke(main, [cmd, "--install-only", "-I"])
        assert result.exit_code == 0, result.output
        assert "1.0.101" in result.output
    assert [c.args[0] for c in runner.call_args_list] == [[launcher, "--version"]] * 2
    assert not (tmp_path / "unused").exists()


def test_missing_config_and_preview_do_not_run_installers(native, monkeypatch):
    _, runner = native
    result = CliRunner().invoke(main, ["lark-cli", "-I"])
    assert result.exit_code != 0 and "Missing app_id" in result.output
    monkeypatch.setattr(lark, "_get_lark_cli_config_path", lambda: pytest.fail("read config"))
    monkeypatch.setenv("HERMES_HOME", "test-agent-home")
    result = CliRunner().invoke(main, ["lark-cli", "--dry-run", "-I"])
    assert result.exit_code == 0 and "Agent context" in result.output
    result = CliRunner().invoke(main, ["all", "--only", "LARK-CLI", "--dry-run", "-I"])
    assert result.exit_code == 0 and "chatup lark-cli" in result.output
    runner.assert_not_called()


def test_native_setup_passes_secret_only_on_stdin(native):
    launcher, runner = native
    result = CliRunner().invoke(main, [
        "lark-cli", "--app-id", "cli_test", "--app-secret", "test-only-value", "--brand", "lark", "-I",
    ])
    assert result.exit_code == 0, result.output
    assert runner.call_count == 2
    command = runner.call_args.args[0]
    assert command == [launcher, "config", "init", "--app-id", "cli_test", "--app-secret-stdin", "--brand", "lark"]
    assert runner.call_args.kwargs["input"] == "test-only-value\n"
    assert "test-only-value" not in result.output


@pytest.mark.parametrize("error", [
    subprocess.CompletedProcess([], 1, "", "cannot launch"),
    subprocess.CompletedProcess([], 0, "", ""),
    subprocess.TimeoutExpired("lark-cli", 15), OSError("missing"),
])
def test_broken_launcher_fails_before_configuration(native, error):
    _, runner = native
    runner.side_effect = [error]
    result = CliRunner().invoke(main, ["lark-cli", "--install-only", "-I"])
    assert result.exit_code == 1 and "Error:" in result.output
    assert runner.call_count == 1


def test_npm_install_when_no_native_executable(native, monkeypatch):
    monkeypatch.setattr(lark.shutil, "which", lambda name: None)
    monkeypatch.setattr(lark, "ensure_nodejs_requirement", Mock())
    monkeypatch.setattr(lark, "should_install_global_npm_package", lambda *a, **kw: True)
    npm = Mock(return_value=subprocess.CompletedProcess([], 0, "", ""))
    monkeypatch.setattr(lark, "run_npm_command", npm)
    probe = Mock(return_value=subprocess.CompletedProcess([], 0, "lark-cli version 1", ""))
    monkeypatch.setattr(lark, "_run_lark_cli_command", probe)
    result = CliRunner().invoke(main, ["lark-cli", "--install-only", "-I"])
    assert result.exit_code == 0, result.output
    npm.assert_called_once_with(["install", "-g", "@larksuite/cli@latest"])
    probe.assert_called_once_with(["--version"], native=None)


@pytest.mark.parametrize("context,folder", [
    ({}, ""), ({"HERMES_HOME": "agent"}, "hermes"), ({"LARK_CHANNEL": "1"}, "lark-channel"),
    ({"HERMES_HOME": "agent", "OPENCLAW_STATE_DIR": "state"}, "openclaw"),
])
def test_windows_default_preserves_existing_workspace(native, monkeypatch, tmp_path, context, folder):
    launcher, runner = native
    for key, value in context.items():
        monkeypatch.setenv(key, value)
    config = tmp_path / "unused" / folder / "config.json"
    config.parent.mkdir(parents=True)
    config.write_bytes(b"existing binding")
    for attr in ("_load_existing_lark_cli_config", "_load_saved_feishu_values", "split_config_sources"):
        monkeypatch.setattr(lark, attr, lambda *args: pytest.fail("read credentials"))
    for args in (["lark-cli"], ["LARK-CLI", "-I"]):
        result = CliRunner().invoke(main, args)
        assert result.exit_code == 0 and "configuration preserved" in result.output
    assert [call.args[0] for call in runner.call_args_list] == [[launcher, "--version"]] * 2
    assert config.read_bytes() == b"existing binding"


def test_windows_keychain_error_does_not_write_a_plaintext_fallback(native, tmp_path):
    _, runner = native
    runner.side_effect = [
        subprocess.CompletedProcess([], 0, "lark-cli version 1.0.101", ""),
        subprocess.CompletedProcess([], 1, "", "keychain unavailable: synthetic-credential"),
    ]
    result = CliRunner().invoke(main, [
        "lark-cli", "--app-id", "cli_test", "--app-secret", "synthetic-credential", "-I",
    ])
    assert result.exit_code != 0 and "Keychain unavailable" in result.output
    assert "synthetic-credential" not in result.output and not (tmp_path / "unused").exists()
