import subprocess

import pytest
from click.testing import CliRunner

from chatup.cli import main
from chatup.setup import uv
from chatup.utils import platforming


@pytest.mark.parametrize("preference,downloads", [
    ("only-system", "automatic"),
    ("system", "automatic"),
    ("managed", "never"),
])
def test_windows_respects_python_selection_in_preview_and_creation(
    monkeypatch, tmp_path, preference, downloads
):
    monkeypatch.setattr(platforming, "WINDOWS", True)
    monkeypatch.setenv("UV_PYTHON_PREFERENCE", preference)
    monkeypatch.setenv("UV_PYTHON_DOWNLOADS", downloads)
    monkeypatch.setattr(uv, "find_uv", lambda: "uv")
    commands = []

    def run(command, **kwargs):
        commands.append(command)
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(uv.subprocess, "run", run)
    monkeypatch.setattr(uv, "is_chatarch_python_ready", lambda *args: bool(commands))
    target = tmp_path / "new venv"
    args = ["setup", "--venv", str(target), "--python", "3.12.10", "--no-activate"]
    expected = ["uv", "venv", "--python", "3.12.10", "--seed", str(target)]
    preview = CliRunner().invoke(main, [*args, "--dry-run"])
    assert preview.exit_code == 0, preview.output
    assert "python install" not in preview.output
    assert f"Would run: {uv._display_command(expected)}" in preview.output
    assert not commands and not target.exists()

    result = CliRunner().invoke(main, args)
    assert result.exit_code == 0, result.output
    assert commands == [expected]


def test_windows_system_python_still_checks_target_before_clearing(monkeypatch, tmp_path):
    monkeypatch.setattr(platforming, "WINDOWS", True)
    monkeypatch.setenv("UV_PYTHON_PREFERENCE", "only-system")
    monkeypatch.setattr(uv, "_run_command", lambda *a: pytest.fail("unsafe target"))
    target = tmp_path / "unrelated"
    target.mkdir()
    with pytest.raises(uv.click.ClickException, match="non-virtual environment"):
        uv.create_chatarch_python_env("uv", target, "3.12", force=True)
