import sys

import pytest
from click.testing import CliRunner

from chatup.cli import main
from chatup.setup import uv
from chatup.utils import platforming


@pytest.fixture(autouse=True)
def isolate_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.setenv("CHATARCH_HOME", str(tmp_path / "custom home"))
    monkeypatch.delenv("VIRTUAL_ENV", raising=False)
    monkeypatch.delenv("UV_PYTHON_PREFERENCE", raising=False)
    monkeypatch.delenv("UV_PYTHON_DOWNLOADS", raising=False)
    monkeypatch.setattr(platforming, "WINDOWS", False)
    monkeypatch.setattr(uv.subprocess, "run", lambda *a, **kw: pytest.fail("unexpected subprocess"))


def test_setup_registered_tree_and_aliases():
    runner = CliRunner()
    full = runner.invoke(main, ["--tree"])
    brief = runner.invoke(main, ["--tree-brief"])
    help_text = runner.invoke(main, ["setup", "--help"])
    assert full.exit_code == brief.exit_code == help_text.exit_code == 0
    assert (
        "setup [--venv VENV] [--python PYTHON-VERSION] [--uv-path UV-PATH] "
        "[--force] [--no-activate] [--dry-run]"
    ) in full.output
    assert "setup  # Install uv" in brief.output
    for option in ("--venv-path", "--python-version", "-f, --force", "--no-shell-activate"):
        assert option in help_text.output


@pytest.mark.parametrize("windows", [True, False])
def test_setup_dry_run_without_uv_is_read_only(monkeypatch, tmp_path, windows):
    monkeypatch.setattr(platforming, "WINDOWS", windows)
    monkeypatch.setattr(uv, "find_uv", lambda: None)
    rc = tmp_path / ".bashrc"
    rc.write_text("# preserved\n")
    result = CliRunner().invoke(main, ["setup", "--dry-run"])
    assert result.exit_code == 0, result.output
    installer = uv.UV_WINDOWS_INSTALLER_URL if windows else uv.UV_INSTALLER_URL
    assert installer in result.output
    assert "Would run: uv python install 3.12" in result.output
    assert "uv venv --python 3.12 --seed" in result.output
    assert str(tmp_path / "custom home" / "venv") in result.output
    assert (str(rc) in result.output) is not windows
    assert rc.read_text() == "# preserved\n"
    assert list(tmp_path.iterdir()) == [rc]


def test_setup_custom_uv_and_legacy_aliases_in_dry_run(monkeypatch, tmp_path):
    target = tmp_path / "requested"
    target.mkdir()
    (target / "pyvenv.cfg").touch()
    monkeypatch.setattr(uv, "find_uv", lambda: pytest.fail("should use --uv-path"))
    result = CliRunner().invoke(main, [
        "setup", "--venv-path", str(target), "--python-version", "3.11",
        "--uv-path", sys.executable, "-f", "--no-shell-activate", "--dry-run",
    ])
    assert result.exit_code == 0, result.output
    assert sys.executable in result.output and str(target) in result.output
    assert "venv --python 3.11 --seed --clear" in result.output
    assert "auto-activation disabled" in result.output
    assert "--force" not in result.output
    assert (target / "pyvenv.cfg").exists()


def test_setup_default_and_custom_home_protection(monkeypatch, tmp_path):
    monkeypatch.delenv("CHATARCH_HOME")
    monkeypatch.setattr(uv, "find_uv", lambda: "uv")
    home = tmp_path / ".chatarch"
    result = CliRunner().invoke(main, ["setup", "--dry-run"])
    assert result.exit_code == 0, result.output
    assert str(home / "venv") in result.output
    assert not home.exists()
    home.mkdir()
    (home / "pyvenv.cfg").touch()
    result = CliRunner().invoke(main, ["setup", "--force", "--venv", str(home)])
    assert result.exit_code != 0
    assert "Refusing to clear" in result.output


@pytest.mark.parametrize("args", [[], ["--dry-run"]])
def test_invalid_explicit_uv_never_falls_back_or_installs(tmp_path, args):
    result = CliRunner().invoke(main, ["setup", "--uv-path", str(tmp_path / "absent"), *args])
    assert result.exit_code != 0
    assert "Requested uv binary" in result.output


@pytest.mark.parametrize("command", ["setup", "uv"])
def test_setup_and_uv_use_chatarch_home_at_invocation(monkeypatch, tmp_path, command):
    paths = []
    monkeypatch.setattr(uv, "ensure_uv_installed", lambda: "uv")
    monkeypatch.setattr(uv, "is_chatarch_python_ready", lambda path, version: paths.append(path) or True)
    rc = tmp_path / ".zshrc"
    rc.touch()
    result = CliRunner().invoke(main, [command])
    assert result.exit_code == 0, result.output
    assert paths == [tmp_path / "custom home" / "venv"]
    assert uv.SHELL_ACTIVATE_BEGIN in rc.read_text()


def test_setup_installs_with_explicit_uv_and_no_activation(monkeypatch, tmp_path):
    target = tmp_path / "custom venv"
    rc = tmp_path / ".bashrc"
    rc.touch()
    created = []
    monkeypatch.setattr(uv, "ensure_uv_installed", lambda: pytest.fail("should use --uv-path"))
    monkeypatch.setattr(uv, "is_chatarch_python_ready", lambda *args: bool(created))
    monkeypatch.setattr(uv, "create_chatarch_python_env",
                        lambda binary, path, version, force: created.append((binary, path, version, force)))
    result = CliRunner().invoke(main, [
        "setup", "--venv", str(target), "--python", "3.11", "--uv-path", sys.executable, "--no-activate",
    ])
    assert result.exit_code == 0, result.output
    assert created == [(sys.executable, target, "3.11", False)]
    assert rc.read_text() == ""


@pytest.mark.parametrize("kind", ["non-venv", "running", "activated", "home", "chatarch-home"])
def test_force_refuses_unsafe_target_before_any_command(monkeypatch, tmp_path, kind):
    target = tmp_path / "example"
    if kind == "home":
        target = tmp_path
    elif kind == "chatarch-home":
        target = tmp_path / "custom home"
    target.mkdir(exist_ok=True)
    (target / "keep").write_text("data")
    if kind != "non-venv":
        (target / "pyvenv.cfg").touch()
    if kind == "running":
        monkeypatch.setattr(sys, "prefix", str(target))
    elif kind == "activated":
        monkeypatch.setenv("VIRTUAL_ENV", str(target))
    result = CliRunner().invoke(main, ["setup", "--venv", str(target), "--force"])
    assert result.exit_code != 0
    assert "Refusing to clear" in result.output
    assert (target / "keep").read_text() == "data"


def test_force_refuses_symlink(tmp_path, require_symlink_privilege):
    target = tmp_path / "real"
    target.mkdir()
    (target / "pyvenv.cfg").touch()
    link = tmp_path / "alias"
    link.symlink_to(target, target_is_directory=True)
    result = CliRunner().invoke(main, ["setup", "--venv", str(link), "--force"])
    assert result.exit_code != 0
    assert "Refusing to recreate a symlink" in result.output
    assert link.is_symlink()


def test_force_rechecks_before_clearing(monkeypatch, tmp_path):
    target = tmp_path / "unexpected"
    calls = []

    def fake_install(command):
        calls.append(command)
        target.mkdir()
        return uv.subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(uv, "ensure_uv_installed", lambda: "uv")
    monkeypatch.setattr(uv, "_run_command", fake_install)
    result = CliRunner().invoke(main, ["setup", "--force", "--venv", str(target)])
    assert result.exit_code != 0
    assert "Refusing to clear" in result.output
    assert calls == [["uv", "python", "install", "3.12"]]


@pytest.mark.parametrize("version", ["--help", "3", "3.12.x", "3.12.1.0", "3.12-rc", "3.012"])
def test_invalid_python_version_fails_before_bootstrap(monkeypatch, version):
    monkeypatch.setattr(uv, "ensure_uv_installed", lambda: pytest.fail("unexpected installation"))
    result = CliRunner().invoke(main, ["setup", "--python", version])
    assert result.exit_code != 0 and "3.12" in result.output


@pytest.mark.parametrize("requested,expected", [("3.12", True), ("3.12.13", True), ("3.12.1", False), ("3.1", False)])
def test_setup_version_matching_includes_requested_patch(monkeypatch, tmp_path, requested, expected):
    monkeypatch.setattr(uv, "_python_version", lambda path: "3.12.13")
    monkeypatch.setattr(uv, "_venv_has_pip", lambda path: True)
    assert uv.is_chatarch_python_ready(tmp_path, requested) is expected
