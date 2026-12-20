"""Mocked native installation and contract checks for CC Switch (no Homebrew)."""
import hashlib
from pathlib import Path
import plistlib
import shutil
import subprocess

import pytest
from click.testing import CliRunner

from chatup.cli import main
from chatup.commands import all as batch
from chatup.setup import desktop


@pytest.fixture
def mac(monkeypatch, tmp_path):
    monkeypatch.setattr(desktop.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(desktop.platform, "machine", lambda: "arm64")
    monkeypatch.setattr(desktop.platform, "mac_ver", lambda: ("15.0", (), ""))
    root = tmp_path / "cc-switch.noindex"
    apps, user_apps, cache = root / "Applications", root / "user/Applications", root / "cache"
    apps.mkdir(parents=True)
    cache.mkdir()
    monkeypatch.setattr(desktop, "_mac_app_dirs", lambda: (apps, user_apps))
    monkeypatch.setattr(desktop, "_cache_dir", lambda: cache)
    return apps, user_apps, cache


def bundle(path, *, version="4.0.58", identifier="com.ccswitch.desktop"):
    contents = path / "Contents"
    binary = contents / "MacOS/cc-switch"
    binary.parent.mkdir(parents=True)
    binary.write_text("fixture", encoding="utf-8")
    binary.chmod(0o755)
    (contents / "Info.plist").write_bytes(plistlib.dumps({
        "CFBundleIdentifier": identifier,
        "CFBundleExecutable": "cc-switch",
        "CFBundleShortVersionString": version,
        "LSMinimumSystemVersion": "12.0",
    }))


@pytest.mark.parametrize("machine", ["arm64", "aarch64", "x86_64", "amd64"])
def test_cc_switch_preview_is_offline_and_brew_free(mac, monkeypatch, machine):
    monkeypatch.setattr(desktop.platform, "machine", lambda: machine)
    monkeypatch.setattr(desktop, "_run", lambda *a, **k: pytest.fail("must not run processes"))
    monkeypatch.setattr(desktop, "_download", lambda *a: pytest.fail("must not download"))
    monkeypatch.setattr(desktop, "_cache_dir", lambda: pytest.fail("must not create cache"))
    monkeypatch.setattr(desktop.shutil, "which", lambda _: pytest.fail("must not require Homebrew"))
    result = CliRunner().invoke(main, ["cc-switch", "--dry-run"])
    assert result.exit_code == 0, result.output
    assert "CC-Switch-v4.0.58-macOS.dmg" in result.output
    assert desktop.MAC_APPS["cc-switch"]["sha256"] in result.output
    assert str(mac[0] / "CC Switch.app") in result.output
    assert "Dry run" in result.output and "Installation verified" not in result.output


@pytest.mark.parametrize("system,machine,version", [
    ("Windows", "x86", ""), ("Linux", "x86_64", ""),
    ("Darwin", "ppc", "15.0"), ("Darwin", "arm64", "11.7"),
])
def test_cc_switch_rejects_unsupported_platforms_before_side_effects(mac, monkeypatch, system, machine, version):
    monkeypatch.setattr(desktop.platform, "system", lambda: system)
    monkeypatch.setattr(desktop.platform, "machine", lambda: machine)
    monkeypatch.setattr(desktop.platform, "mac_ver", lambda: (version, (), ""))
    monkeypatch.setattr(desktop, "_download", lambda *a: pytest.fail("must not download"))
    monkeypatch.setattr(desktop, "_run", lambda *a, **k: pytest.fail("must not execute"))
    monkeypatch.setattr(desktop, "_cache_dir", lambda: pytest.fail("must not create cache"))
    result = CliRunner().invoke(main, ["cc-switch"])
    assert result.exit_code != 0 and "Error:" in result.output


@pytest.fixture
def installer(mac, monkeypatch):
    apps, _, cache = mac
    payload = b"cc-switch dmg fixture"
    monkeypatch.setitem(desktop.MAC_APPS, "cc-switch", {
        **desktop.MAC_APPS["cc-switch"],
        "sha256": hashlib.sha256(payload).hexdigest(),
    })
    calls = []

    def download(url, path):
        calls.append(["download", url])
        path.write_bytes(payload)

    def run(command, **kwargs):
        calls.append(command)
        if command[0].endswith("hdiutil") and command[1] == "attach":
            bundle(Path(command[command.index("-mountpoint") + 1]) / "CC Switch.app")
        elif command[0].endswith("ditto"):
            assert {"--norsrc", "--noextattr", "--qtn"} <= set(command)
            shutil.copytree(command[-2], command[-1])
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(desktop, "_download", download)
    monkeypatch.setattr(desktop, "_run", run)
    return apps, cache, calls, run


def test_cc_switch_install_verifies_then_reuses_newer_app(installer, monkeypatch):
    apps, cache, calls, run = installer

    def verify(command, **kwargs):
        if command[0].endswith("codesign"):
            assert {"--verify", "--deep", "--strict", "-R"} <= set(command)
            assert 'certificate leaf[subject.OU] = "R8UR22V2F9"' in command[-2]
            if Path(command[-1]).parent != apps:
                assert not (apps / "CC Switch.app").exists()
        return run(command, **kwargs)

    monkeypatch.setattr(desktop, "_run", verify)
    result = CliRunner().invoke(main, ["cc-switch"])
    assert result.exit_code == 0, result.output
    assert "Installed: CC Switch 4.0.58" in result.output
    assert "direct mode" in result.output
    assert sum(c[0].endswith("spctl") for c in calls) == 2
    assert calls[-1][1] == "detach"
    assert not list(cache.iterdir())
    info_path = apps / "CC Switch.app/Contents/Info.plist"
    info = plistlib.loads(info_path.read_bytes())
    info["CFBundleShortVersionString"] = "4.0.59"
    info_path.write_bytes(plistlib.dumps(info))
    calls.clear()
    repeated = CliRunner().invoke(main, ["cc-switch"])
    assert repeated.exit_code == 0, repeated.output
    assert "Already installed: CC Switch 4.0.59" in repeated.output
    assert all(c[0].endswith(("codesign", "spctl")) for c in calls)


def test_cc_switch_checksum_failure_precedes_mount(installer, monkeypatch):
    apps, cache, calls, _ = installer
    monkeypatch.setitem(desktop.MAC_APPS, "cc-switch", {
        **desktop.MAC_APPS["cc-switch"],
        "sha256": "0" * 64,
    })
    result = CliRunner().invoke(main, ["cc-switch"])
    assert result.exit_code != 0 and "SHA-256" in result.output
    assert not list(apps.iterdir()) and not list(cache.iterdir())
    assert not any(c[0].endswith("hdiutil") for c in calls)


@pytest.mark.parametrize("failure", ["codesign", "spctl", "ditto"])
def test_cc_switch_failed_staging_cleans_cache_without_placing_app(installer, monkeypatch, failure):
    apps, cache, calls, run = installer

    def reject(command, **kwargs):
        if command[0].endswith(failure):
            raise RuntimeError(f"fixture {failure} rejected")
        return run(command, **kwargs)

    monkeypatch.setattr(desktop, "_run", reject)
    result = CliRunner().invoke(main, ["cc-switch"])
    assert result.exit_code != 0 and f"{failure} rejected" in result.output
    assert not list(apps.iterdir()) and not list(cache.iterdir())
    assert calls[-1][1] == "detach"


def test_cc_switch_invalid_existing_bundle_is_preserved(mac, monkeypatch):
    apps, _, cache = mac
    target = apps / "CC Switch.app"
    bundle(target, identifier="com.example.other")
    monkeypatch.setattr(desktop, "_download", lambda *a: pytest.fail("must not download"))
    monkeypatch.setattr(desktop, "_run", lambda *a, **k: pytest.fail("must not execute invalid bundle"))
    result = CliRunner().invoke(main, ["cc-switch"])
    assert result.exit_code != 0 and "bundle identity" in result.output
    assert target.is_dir() and not list(cache.iterdir())


def test_cc_switch_all_exposure_and_macos_defaults(monkeypatch):
    from chatup.commands.macos import MACOS_APPS

    assert "cc-switch" not in MACOS_APPS
    monkeypatch.setattr(desktop.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(desktop.platform, "machine", lambda: "arm64")
    monkeypatch.setattr(desktop.platform, "mac_ver", lambda: ("15.0", (), ""))
    assert batch._supported("cc-switch", "Darwin", "arm64") is True
    monkeypatch.setattr(desktop.platform, "system", lambda: "Linux")
    assert batch._supported("cc-switch", "Linux", "x86_64") is False
    monkeypatch.setattr(desktop.platform, "system", lambda: "Windows")
    assert batch._supported("cc-switch", "Windows", "amd64") is True
    assert batch._supported("cc-switch", "Windows", "arm64") is True
    assert batch._supported("cc-switch", "Windows", "x86") is False
