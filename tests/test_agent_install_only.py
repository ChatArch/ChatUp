"""Exercise CLI installation without a real Node runtime or account."""

import json
import subprocess
from unittest.mock import Mock

import pytest
from click.testing import CliRunner

from chatup.cli import main
from chatup.setup import claude, codex, nodejs, opencode


@pytest.fixture
def npm(monkeypatch, tmp_path):
    def unexpected_read(*args, **kwargs):
        pytest.fail("install-only must not resolve account credentials")

    install = Mock(return_value=subprocess.CompletedProcess([], 0))
    monkeypatch.setattr(nodejs.shutil, "which", lambda *_: None)
    for name, setup in (("codex", codex), ("opencode", opencode)):
        monkeypatch.setenv(f"{name.upper()}_HOME", str(tmp_path / name))
        monkeypatch.setattr(setup, f"_load_existing_{name}_config", unexpected_read)
        monkeypatch.setattr(setup, "split_config_sources", unexpected_read)
        monkeypatch.setattr(setup, "_load_openai_values_from_env_ref", unexpected_read)
        monkeypatch.setattr(setup, "ensure_nodejs_requirement", lambda **kwargs: None)
        monkeypatch.setattr(setup, "should_install_global_npm_package", lambda *args, **kwargs: True)
        monkeypatch.setattr(setup, "run_npm_command", install)
    return install


@pytest.mark.parametrize("name,package", [("codex", "@openai/codex@latest"), ("opencode", "opencode-ai")])
@pytest.mark.parametrize("extra", [[], ["-I", "-e", "unused"]])
def test_install_only_without_credentials_or_tty(npm, monkeypatch, tmp_path, name, package, extra):
    monkeypatch.setattr(opencode, "_read_opencode_payload", lambda *_: pytest.fail("read config"))
    result = CliRunner().invoke(main, [name, "--install-only", *extra])
    assert result.exit_code == 0, result.output
    npm.assert_called_once_with(["install", "-g", package])
    assert not (tmp_path / name).exists()


def test_opencode_install_only_merges_explicit_plugin_without_provider_setup(npm, tmp_path):
    path = tmp_path / "opencode" / "opencode.json"
    path.parent.mkdir()
    existing = {"model": "custom/model", "plugin": ["existing"], "theme": "dark", "$schema": "local.json"}
    path.write_text(json.dumps(existing), encoding="utf-8")
    for _ in range(2):
        result = CliRunner().invoke(main, ["opencode", "--install-only", "--plugin", "auto-loop"])
        assert result.exit_code == 0, result.output
    assert json.loads(path.read_text(encoding="utf-8")) == {
        **existing, "plugin": ["existing", "opencode-auto-loop"],
    }


def test_opencode_plugin_preserves_unreadable_config(npm, tmp_path):
    path = tmp_path / "opencode" / "opencode.json"
    path.parent.mkdir()
    path.write_text("{invalid-json", encoding="utf-8")
    result = CliRunner().invoke(main, ["opencode", "--install-only", "--plugin", "auto-loop"])
    assert result.exit_code == 1 and "opencode.json" in result.output
    npm.assert_not_called()
    assert path.read_text(encoding="utf-8") == "{invalid-json"


@pytest.mark.parametrize("name,output", [
    ("codex", "codex-cli 0.179.0"), ("claude", "2.1.4 (Claude Code)"), ("opencode", "opencode v2.5.1"),
])
def test_windows_noninteractive_reuses_launcher(npm, monkeypatch, tmp_path, name, output):
    binary = str(tmp_path / "Program Files" / (name + (".cmd" if name == "codex" else ".exe")))
    monkeypatch.setattr(nodejs, "is_windows", lambda: True)
    monkeypatch.setattr(nodejs.shutil, "which", lambda tool: binary if tool == name else None)
    monkeypatch.setattr(claude, "_load_existing_claude_config", lambda *_: pytest.fail("read account"))
    for module in (nodejs, codex, opencode):
        monkeypatch.setattr(module, "ensure_nodejs_requirement", lambda **kwargs: pytest.fail("Node setup"))
    probe = Mock(return_value=subprocess.CompletedProcess([], 0, output, ""))
    monkeypatch.setattr(nodejs.subprocess, "run", probe)
    result = CliRunner().invoke(main, [name, "--install-only", "-I"])
    assert result.exit_code == 0 and "already installed" in result.output
    assert probe.call_args.args[0] == [binary, "--version"]
    probe.return_value = subprocess.CompletedProcess([], 1, "", "private error")
    result = CliRunner().invoke(main, [name, "--install-only", "-I"])
    assert result.exit_code == 1 and "private error" not in result.output
    npm.assert_not_called()
