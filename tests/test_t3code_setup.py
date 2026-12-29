"""Offline coverage for the T3 Code standalone CLI and desktop launcher."""
import hashlib
import os
import signal
from unittest.mock import MagicMock
from io import BytesIO
from pathlib import Path
import subprocess
import urllib.error

import pytest

from chatup.setup import t3code


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path / "chatarch"))
    monkeypatch.setattr(t3code.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(t3code.platform, "machine", lambda: "arm64")
    monkeypatch.setattr(t3code.urllib.request, "urlopen", lambda *a, **k: pytest.fail("unexpected download"))
    monkeypatch.setattr(t3code.subprocess, "run", lambda *a, **k: pytest.fail("unexpected process"))
    return tmp_path


def make_binary(binary):
    binary.parent.mkdir(parents=True, exist_ok=True)
    binary.write_bytes(b"launcher")
    binary.chmod(0o755)


@pytest.mark.parametrize("system,arch", [
    ("Darwin", "arm64"), ("Darwin", "aarch64"),
    ("Linux", "x86_64"), ("Linux", "AMD64"), ("Linux", "arm64"), ("Linux", "aarch64"),
])
def test_plan_is_offline_and_pins_official_installer(home, monkeypatch, system, arch):
    monkeypatch.setattr(t3code.platform, "system", lambda: system)
    monkeypatch.setattr(t3code.platform, "machine", lambda: arch)
    plan = t3code.setup_t3code_cli(dry_run=True)
    assert plan["url"] == "https://raw.githubusercontent.com/pingdotgg/t3code/v0.1.16/scripts/install.sh"
    assert plan["sha256"] == "75c20796ae20c569d5b33c9b28a06b7051db98092ca7d19d665384b04b7f8d33"
    assert plan["binary"] == str(home / ".local/bin/t3")
    assert plan["status"] == "planned" and not plan["verified"] and not plan["reuse_only"]
    assert not list(home.iterdir())


@pytest.mark.parametrize("system,arch,error", [
    ("Windows", "AMD64", "Windows"), ("Linux", "i686", "architecture"),
    ("Darwin", "x86_64", "chatup t3code desktop"),
])
def test_unsupported_platform_never_installs(home, monkeypatch, system, arch, error):
    monkeypatch.setattr(t3code.platform, "system", lambda: system)
    monkeypatch.setattr(t3code.platform, "machine", lambda: arch)
    with pytest.raises(RuntimeError, match=error):
        t3code.setup_t3code_cli()
    assert not list(home.iterdir())


@pytest.mark.parametrize("arch", ["x86_64", "arm64"])
def test_existing_launcher_including_intel_mac_is_verified_and_preserved(home, monkeypatch, arch):
    binary = home / ".local/bin/t3"
    make_binary(binary)
    monkeypatch.setattr(t3code.platform, "machine", lambda: arch)

    def run(command, **kwargs):
        assert command == [str(binary), "--version"]
        return subprocess.CompletedProcess(command, 0, "t3 v0.2.0\n", "")

    monkeypatch.setattr(t3code.subprocess, "run", run)
    assert t3code.setup_t3code_cli(dry_run=True)["reuse_only"] == (arch == "x86_64")
    result = t3code.setup_t3code_cli()
    assert result["status"] == "already_installed" and result["version"] == "0.2.0"
    assert binary.read_bytes() == b"launcher"
    assert not (home / "chatarch").exists()


@pytest.mark.parametrize("code,output", [(0, "other v1.2.3"), (0, "1.2.3"), (2, "t3 v1.2.3")])
def test_invalid_existing_launcher_never_replaced(home, monkeypatch, code, output):
    binary = home / ".local/bin/t3"
    make_binary(binary)
    monkeypatch.setattr(t3code.subprocess, "run", lambda cmd, **k: subprocess.CompletedProcess(cmd, code, output, ""))
    with pytest.raises(RuntimeError, match="Cannot verify"):
        t3code.setup_t3code_cli()
    assert binary.read_bytes() == b"launcher"


def test_existing_partial_runtime_preserved(home):
    runtime = home / ".t3/runtime/versions" / t3code.T3CODE_VERSION
    make_binary(runtime / "t3")
    with pytest.raises(RuntimeError, match="Refusing to replace"):
        t3code.setup_t3code_cli()
    assert (runtime / "t3").read_bytes() == b"launcher"


@pytest.fixture
def installer(home, monkeypatch):
    payload = b"official shell installer fixture"
    response = BytesIO(payload)
    response.url = t3code.INSTALLER_URL

    def download(request, **kwargs):
        assert request.full_url == t3code.INSTALLER_URL
        return response

    monkeypatch.setattr(t3code, "INSTALLER_SHA256", hashlib.sha256(payload).hexdigest())
    monkeypatch.setattr(t3code.urllib.request, "urlopen", download)
    return response


@pytest.mark.parametrize("failure", ["checksum", "redirect", "network"])
def test_download_failure_never_executes(home, installer, monkeypatch, failure):
    if failure == "checksum":
        monkeypatch.setattr(t3code, "INSTALLER_SHA256", "0" * 64)
    elif failure == "redirect":
        installer.url = "http://example.invalid/install.sh"
    else:
        def offline(*args, **kwargs):
            raise urllib.error.URLError("offline")
        monkeypatch.setattr(t3code.urllib.request, "urlopen", offline)
    with pytest.raises(RuntimeError, match="SHA-256|HTTPS|offline"):
        t3code.setup_t3code_cli()
    assert not list(home.iterdir())


@pytest.mark.parametrize("outcome", ["ok", "failed", "missing", "wrong-version", "timeout"])
def test_installer_pins_environment_and_verifies_target(home, installer, monkeypatch, outcome):
    binary = home / ".local/bin/t3"
    cache = home / "chatarch/cache/t3code"
    monkeypatch.setenv("T3CODE_RELEASE_BASE_URL", "https://example.invalid")
    monkeypatch.setenv("T3CODE_VERSION", "other")
    monkeypatch.setenv("T3CODE_HOME", "other")
    monkeypatch.setenv("T3CODE_INSTALL_BIN_DIR", "other")

    def run(command, **kwargs):
        if command[-1] == "--version":
            assert command == [str(binary), "--version"]
            version = "0.0.1" if outcome == "wrong-version" else t3code.T3CODE_VERSION
            return subprocess.CompletedProcess(command, 0, f"t3 v{version}\n", "")
    def install(script, env):
        assert cache in script.parents
        assert script.read_bytes() == b"official shell installer fixture"
        assert "T3CODE_RELEASE_BASE_URL" not in env
        assert env["T3CODE_VERSION"] == "0.1.16"
        assert env["T3CODE_HOME"] == str(home / ".t3")
        assert env["T3CODE_INSTALL_BIN_DIR"] == str(binary.parent)
        if outcome == "timeout":
            raise subprocess.TimeoutExpired(["/bin/sh"], 600)
        if outcome == "failed":
            raise RuntimeError("installer failed")
        if outcome != "missing":
            make_binary(binary)

    monkeypatch.setattr(t3code, "_run_installer", install)
    monkeypatch.setattr(t3code.subprocess, "run", run)
    if outcome == "ok":
        result = t3code.setup_t3code_cli()
        assert result["status"] == "installed" and result["verified"] and result["version"] == "0.1.16"
    else:
        with pytest.raises(RuntimeError, match="installer failed|Missing|Unexpected installed|timed out"):
            t3code.setup_t3code_cli()
    assert not list(cache.iterdir())


def test_cli_failure_does_not_expose_download_diagnostics(home, installer, monkeypatch):
    process = MagicMock()
    process.__enter__.return_value = process
    process.wait.return_value = 7
    popen = MagicMock(return_value=process)
    monkeypatch.setattr(subprocess, "Popen", popen)
    with pytest.raises(RuntimeError, match=r"exit 7"):
        t3code.setup_t3code_cli()
    assert popen.call_args.kwargs["stderr"] == subprocess.DEVNULL
    assert not (home / ".local/bin/t3").exists()


def test_installer_timeout_stops_download_group(home, installer, monkeypatch):
    process = MagicMock(pid=987)
    process.__enter__.return_value = process
    process.wait.side_effect = [subprocess.TimeoutExpired(["/bin/sh"], 600), 1]
    popen = MagicMock(return_value=process)
    monkeypatch.setattr(subprocess, "Popen", popen)
    stop = MagicMock()
    monkeypatch.setattr(os, "killpg", stop, raising=False)
    with pytest.raises(RuntimeError, match="timed out"):
        t3code.setup_t3code_cli()
    assert popen.call_args.args[0][0] == "/bin/sh"
    assert popen.call_args.kwargs["start_new_session"] is True
    stop.assert_called_once_with(987, signal.SIGTERM)
