"""Linux package selection, privilege boundaries, and APT verification."""

import importlib
import subprocess

import pytest
from click.testing import CliRunner

from chatup.cli import main
from chatup.commands import linux as cli
from chatup.setup import linux

batch = importlib.import_module("chatup.commands.all")


@pytest.fixture
def ubuntu(monkeypatch):
    monkeypatch.setattr(linux.platform, "system", lambda: "Linux")
    monkeypatch.setattr(linux.platform, "freedesktop_os_release", lambda: {"ID": "ubuntu"})
    monkeypatch.setattr(linux.os, "geteuid", lambda: 1000, raising=False)
    monkeypatch.setattr(linux.shutil, "which", lambda name: "/usr/bin/" + name)
    monkeypatch.setattr(linux.subprocess, "run", lambda *a, **k: pytest.fail("unexpected subprocess"))


def invoke(*args):
    return CliRunner().invoke(main, ["linux", *args])


def test_catalog_matches_quicksetup_without_installing_services_by_default(ubuntu):
    assert len(set(linux.PACKAGES)) == 30
    assert linux.SERVICE_PACKAGES == {"nginx", "openssh-server", "network-manager"}
    listing = invoke("--list")
    assert listing.exit_code == 0, listing.output
    assert listing.output.count("[x]") == 27
    assert listing.output.count("[ ]") == 3
    common = invoke("--dry-run")
    assert common.exit_code == 0
    assert "apt-get update" in common.output
    assert "openjdk-11-jdk" in common.output
    assert all(name not in common.output for name in linux.SERVICE_PACKAGES)
    full = invoke("--profile", "quicksetup", "--sudo", "--dry-run", "-I")
    assert full.exit_code == 0
    assert "sudo apt-get install" in full.output
    assert " ".join(linux.PACKAGES) in full.output
    assert "change networking" in full.output


def test_explicit_selection_replaces_profile_and_is_deduplicated(ubuntu):
    result = invoke("--app", "git", "--app", "git", "--package", "jq",
                    "--profile", "quicksetup", "--no-update", "--dry-run")
    assert result.exit_code == 0
    assert "Selected packages: git, jq\n" in result.output
    assert "apt-get update" not in result.output
    assert "nginx" not in result.output
    for invalid in ["--allow-unauthenticated", "bad;command", "git-"]:
        assert invoke("--app", invalid, "--sudo", "--yes").exit_code != 0
        with pytest.raises(ValueError):
            linux.install_packages([invalid], sudo=True, update=True)


def test_host_filter_and_portable_previews(ubuntu, monkeypatch):
    assert "linux" in batch.supported_items()
    monkeypatch.setattr(linux.platform, "freedesktop_os_release", lambda: {"ID": "debian"})
    listing = invoke("--list")
    assert "default-jdk" in listing.output and "openjdk-11-jdk" not in listing.output
    monkeypatch.setattr(linux.platform, "freedesktop_os_release", lambda: {"ID": "fedora"})
    assert "linux" not in batch.supported_items()
    assert invoke("--yes", "--sudo").exit_code != 0
    monkeypatch.setattr(linux.platform, "system", lambda: "Darwin")
    assert invoke("--yes").exit_code != 0
    assert "Previewing the Ubuntu catalog" in invoke("--dry-run", "-I").output
    assert invoke("--list").exit_code == 0


def test_interactive_selection_and_confirmations(ubuntu, monkeypatch):
    denied = invoke("--app", "git", "--sudo", "-I")
    assert denied.exit_code != 0 and "--yes" in denied.output
    monkeypatch.setattr(cli, "resolve_interactive_mode", lambda *a, **k: (True, True, True, False, True))
    defaults = []
    def checkbox(*args, **kw):
        defaults.extend(kw["default_values"])
        return []
    monkeypatch.setattr(cli, "ask_checkbox", checkbox)
    result = invoke("-i")
    assert result.exit_code == 0 and len(defaults) == 27
    assert not linux.SERVICE_PACKAGES.intersection(defaults)
    monkeypatch.setattr(cli, "ask_checkbox", lambda *a, **k: ["git"])
    monkeypatch.setattr(cli.click, "confirm", lambda *a, **k: False)
    declined = invoke("-i")
    assert declined.exit_code != 0 and "Aborted" in declined.output
    result = CliRunner().invoke(main, ["all", "--only", "linux", "--only", "doctor"])
    assert result.exit_code != 0 and "Running: chatup doctor" not in result.output


@pytest.mark.parametrize("root", [True, False])
def test_install_missing_only_with_post_verification(ubuntu, monkeypatch, root):
    monkeypatch.setattr(linux.os, "geteuid", lambda: 0 if root else 1000)
    calls = []
    def run(args, **kw):
        calls.append(args)
        assert not kw.get("shell")
        if args[0] == "dpkg-query":
            before = len(calls) == 1
            output = "git\tinstalled\njq\t" + ("config-files" if before else "installed") + "\n"
            return subprocess.CompletedProcess(args, int(before), output, "")
        return subprocess.CompletedProcess(args, 0)
    monkeypatch.setattr(linux.subprocess, "run", run)
    result = invoke("--package", "git", "--app", "jq", "--sudo", "--yes", "-I")
    assert result.exit_code == 0, result.output
    prefix = [] if root else ["sudo"]
    assert calls[0][0] == "dpkg-query" and calls[0] == calls[-1]
    assert calls[1:-1] == [prefix + ["apt-get", "update"],
                           prefix + ["apt-get", "install", "--no-remove", "--no-upgrade", "-y", "jq"]]
    assert "Installed and verified: jq" in result.output


def test_reuse_no_elevation_and_error_propagation(ubuntu, monkeypatch):
    monkeypatch.setattr(linux, "_missing", lambda packages: [])
    assert "already installed" in invoke("--app", "git", "--yes").output
    monkeypatch.setattr(linux, "_missing", lambda packages: list(packages))
    denied = invoke("--app", "git", "-y")
    assert denied.exit_code != 0 and "--sudo" in denied.output
    calls = []
    def run(args):
        calls.append(args)
        return subprocess.CompletedProcess(args, 100 if "update" in args else 0)
    monkeypatch.setattr(linux.subprocess, "run", run)
    result = invoke("--app", "git", "--sudo", "--yes")
    assert result.exit_code != 0 and "exit code 100" in result.output
    assert calls == [["sudo", "apt-get", "update"]]
    result = invoke("--app", "git", "--no-update", "--sudo", "--yes")
    assert result.exit_code != 0 and "could not be verified: git" in result.output
    assert len(calls) == 2


def test_all_forwards_flags_and_runs_bootstrap_once(ubuntu, monkeypatch):
    calls = []
    monkeypatch.setattr(linux, "install_packages", lambda names, **kw: calls.append((names, kw)) or [])
    result = CliRunner().invoke(main, ["all", "--only", "linux", "--sudo", "--yes", "-I"])
    assert result.exit_code == 0, result.output
    assert len(calls) == 1 and len(calls[0][0]) == 27 and calls[0][1]["sudo"]
    preview = CliRunner().invoke(main, ["all", "--only", "uv", "--only", "setup", "--dry-run", "-I"])
    assert preview.exit_code == 0
    assert preview.output.count("Would run:") == 1
    assert "Would run: chatup setup" in preview.output


def test_linux_dpkg_readback_on_debian_family():
    if not linux.distribution() or not linux.shutil.which("dpkg-query"):
        pytest.skip("Needs a Debian-family dpkg database")
    assert linux._missing(["dpkg", "chatup-nonexistent-fixture-98237"]) == ["chatup-nonexistent-fixture-98237"]
