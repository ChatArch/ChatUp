import importlib
import hashlib
from pathlib import Path
import plistlib
import shutil
import stat
import subprocess
import zipfile

import pytest
from click.testing import CliRunner

from chatup.cli import main


@pytest.fixture
def desktop(monkeypatch):
    module = importlib.import_module("chatup.setup.desktop")
    monkeypatch.setattr(module.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(module.platform, "machine", lambda: "arm64")
    monkeypatch.setattr(module.platform, "mac_ver", lambda: ("15.0", (), ""))
    return module


@pytest.mark.parametrize("app", ["chrome", "chatgpt", "iterm", "wetype", "doubao"])
def test_mac_dry_run_does_not_need_brew_or_touch_disk(desktop, monkeypatch, app):
    monkeypatch.setattr(desktop, "_run", lambda *a, **k: pytest.fail("must not run a process"))
    monkeypatch.setattr(desktop, "_download", lambda *a: pytest.fail("must not download"))
    monkeypatch.setattr(desktop, "_cache_dir", lambda: pytest.fail("must not create cache"))
    monkeypatch.setattr(desktop.shutil, "which", lambda _: pytest.fail("must not need Homebrew"))
    result = CliRunner().invoke(main, [app, "--dry-run"])
    assert result.exit_code == 0, result.output
    assert desktop.plan_desktop_install(app)["url"] in result.output
    assert ("预览安装" if app == "chatgpt" else "Dry run") in result.output
    assert "Installation verified" not in result.output


@pytest.mark.parametrize("system", ["Linux", "Windows", "FreeBSD"])
@pytest.mark.parametrize("app", ["iterm", "wetype", "doubao"])
def test_macos_apps_reject_other_platforms_before_any_side_effect(desktop, monkeypatch, system, app):
    monkeypatch.setattr(desktop.platform, "system", lambda: system)
    monkeypatch.setattr(desktop, "_download", lambda *a: pytest.fail("must not download"))
    monkeypatch.setattr(desktop, "_run", lambda *a, **k: pytest.fail("must not execute"))
    monkeypatch.setattr(desktop, "_cache_dir", lambda: pytest.fail("must not create cache"))
    result = CliRunner().invoke(main, [app])
    assert result.exit_code != 0
    assert "macOS only" in result.output


@pytest.mark.parametrize("manager,extension", [("apt-get", "deb"), ("dnf", "rpm"), ("yum", "rpm"), ("zypper", "rpm")])
def test_linux_plan_selects_native_manager_and_explicit_sudo(desktop, monkeypatch, manager, extension):
    monkeypatch.setattr(desktop.platform, "system", lambda: "Linux")
    monkeypatch.setattr(desktop.platform, "machine", lambda: "x86_64")
    monkeypatch.setattr(desktop, "_is_root", lambda: False)
    monkeypatch.setattr(desktop.shutil, "which", lambda name: f"/usr/bin/{name}" if name == manager else None)
    plan = desktop.plan_desktop_install("chrome", sudo=True, yes=True)
    assert plan["url"].startswith("https://dl.google.com/linux/direct/")
    assert plan["url"].endswith("." + extension)
    assert plan["command"][:2] == ["sudo", manager]
    assert ("--non-interactive" if manager == "zypper" else "-y") in plan["command"]
    assert "sudo" not in desktop.plan_desktop_install("chrome")["command"]


@pytest.mark.parametrize("system,machine,expected", [("Linux", "aarch64", "x86_64"), ("FreeBSD", "amd64", "not supported"), ("Darwin", "ppc", "architecture")])
def test_chrome_rejects_unsupported_platforms(desktop, monkeypatch, system, machine, expected):
    monkeypatch.setattr(desktop.platform, "system", lambda: system)
    monkeypatch.setattr(desktop.platform, "machine", lambda: machine)
    result = CliRunner().invoke(main, ["chrome", "--dry-run"])
    assert result.exit_code != 0
    assert expected in result.output


def make_bundle(path, spec):
    contents = path / "Contents"
    binary = contents / "MacOS" / spec["app"]
    binary.parent.mkdir(parents=True)
    binary.write_text("executable fixture", encoding="utf-8")
    binary.chmod(0o755)
    (contents / "Info.plist").write_bytes(plistlib.dumps({
        "CFBundleIdentifier": spec["bundle_id"], "CFBundleExecutable": spec["app"],
        "CFBundleShortVersionString": spec.get("download_version", "123.4.5"), "LSMinimumSystemVersion": "14.0",
    }))


@pytest.fixture
def mac_install(desktop, monkeypatch, tmp_path):
    # Keep simulated app bundles out of macOS application search results.
    tmp_path = tmp_path / "desktop.noindex"
    tmp_path.mkdir()
    monkeypatch.setitem(desktop.MAC_APPS, "blender", {
        **desktop.MAC_APPS["blender"],
        "sha256": hashlib.sha256(b"disk image fixture").hexdigest(),
    })
    for app in ("t3code", "obs"):
        monkeypatch.setitem(desktop.MAC_APPS[app]["architecture_sha256"], "arm64",
                            hashlib.sha256(b"disk image fixture").hexdigest())
    apps = tmp_path / "Applications"
    apps.mkdir()
    user_apps = tmp_path / "user" / "Applications"
    monkeypatch.setattr(desktop, "_mac_app_dirs", lambda: (apps, user_apps))
    monkeypatch.setattr(desktop, "_mac_input_method_dirs", lambda: (apps, user_apps))
    cache = tmp_path / "cache"
    cache.mkdir()
    monkeypatch.setattr(desktop, "_cache_dir", lambda: cache)
    calls = []

    def download(url, archive):
        spec = next(s for s in desktop.MAC_APPS.values()
                    if s["url"] == url or url in s.get("architecture_urls", {}).values())
        fixture = tmp_path / "source" / spec["bundle"]
        make_bundle(fixture, spec)
        calls.append(["download", url])
        if spec["format"] == "zip":
            with zipfile.ZipFile(archive, "w") as bundle:
                for path in fixture.rglob("*"):
                    bundle.write(path, path.relative_to(fixture.parent))
        else:
            archive.write_bytes(b"disk image fixture")

    def run(command, **kwargs):
        calls.append(command)
        if command[0].endswith("hdiutil") and command[1] == "attach":
            mount = Path(command[command.index("-mountpoint") + 1])
            for source in (tmp_path / "source").iterdir():
                shutil.copytree(source, mount / source.name)
        elif command[0].endswith("ditto"):
            shutil.copytree(command[-2], command[-1], symlinks=True)
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(desktop, "_download", download)
    monkeypatch.setattr(desktop, "_run", run)
    yield apps, user_apps, cache, calls
    shutil.rmtree(tmp_path)


@pytest.mark.parametrize("app", ["chrome", "chatgpt", "iterm", "snipaste", "blender", "wetype", "doubao", "t3code", "obs"])
def test_mac_install_verifies_and_is_idempotent(desktop, mac_install, monkeypatch, app):
    apps, _, cache, calls = mac_install
    if app == "chatgpt":
        from chatup.setup.chatgpt import setup_chatgpt
        monkeypatch.setattr(desktop.shutil, "which", lambda _: pytest.fail("must not need Homebrew"))
        first = setup_chatgpt()
    else:
        first = desktop.setup_desktop_app(app)
    assert first["status"] == "installed"
    assert first["verified"] is True
    assert first["version"] == desktop.MAC_APPS[app].get("download_version", "123.4.5")
    assert Path(first["path"]) == apps / desktop.MAC_APPS[app]["bundle"]
    assert not list(cache.iterdir())
    assert any(command[0].endswith("codesign") and desktop.MAC_APPS[app]["team_id"] in command[-2] for command in calls)
    assert all(command[-2].startswith("=anchor ") for command in calls if command[0].endswith("codesign"))
    if desktop.MAC_APPS[app].get("notarized"):
        assert sum(command[0].endswith("spctl") for command in calls) == 2
    if desktop.MAC_APPS[app]["format"] == "dmg":
        assert calls[-1][1] == "detach"
    calls.clear()
    args = ["macos", "--app", app, "-I"] if app in {"snipaste", "blender", "obs"} else [app]
    repeated = CliRunner().invoke(main, args)
    assert repeated.exit_code == 0, repeated.output
    assert ("已安装" if app == "chatgpt" else "Already installed") in repeated.output
    assert all(command[0].endswith(("codesign", "spctl")) for command in calls)


def test_chrome_dmg_metadata_is_excluded_before_strict_verification(desktop, mac_install, monkeypatch):
    apps, _, cache, calls = mac_install
    original = desktop._run

    def run(command, **kwargs):
        if command[0].endswith("codesign"):
            assert "volume" not in Path(command[-1]).parts, "read-only DMG carries Finder metadata"
            assert any(c[0].endswith("ditto") for c in calls)
            assert {"--verify", "--deep", "--strict", "-R"} <= set(command)
            assert 'certificate leaf[subject.OU] = "EQHXZ8M8AV"' in command[-2]
        if command[0].endswith("ditto"):
            assert {"--norsrc", "--noextattr", "--qtn"} <= set(command)
        return original(command, **kwargs)

    monkeypatch.setattr(desktop, "_run", run)
    result = desktop.setup_desktop_app("chrome")
    assert result["status"] == "installed" and result["verified"] is True
    assert (apps / "Google Chrome.app").is_dir()
    assert not list(cache.iterdir())


def test_chrome_tampered_staged_copy_is_rejected(desktop, mac_install, monkeypatch):
    apps, _, cache, calls = mac_install
    original = desktop._run

    def run(command, **kwargs):
        if command[0].endswith("codesign") and Path(command[-1]).parent != apps:
            raise RuntimeError("staged signature rejected")
        return original(command, **kwargs)

    monkeypatch.setattr(desktop, "_run", run)
    with pytest.raises(RuntimeError, match="staged signature rejected"):
        desktop.setup_desktop_app("chrome")
    assert not list(apps.iterdir())
    assert not list(cache.iterdir())
    assert any(command[0].endswith("ditto") for command in calls)
    assert calls[-1][1] == "detach"


def test_chatgpt_classic_bundle_is_preserved_and_rejected(desktop, mac_install):
    apps, _, cache, calls = mac_install
    target = apps / "ChatGPT.app"
    make_bundle(target, {**desktop.MAC_APPS["chatgpt"], "bundle_id": "com.openai.chat"})
    result = CliRunner().invoke(main, ["chatgpt"])
    assert result.exit_code != 0 and "bundle identity" in result.output
    assert plistlib.loads((target / "Contents/Info.plist").read_bytes())["CFBundleIdentifier"] == "com.openai.chat"
    assert not calls and not list(cache.iterdir())


def test_blender_dry_run_has_pinned_official_digest(desktop, monkeypatch):
    monkeypatch.setattr(desktop, "_run", lambda *a, **k: pytest.fail("must not execute"))
    result = CliRunner().invoke(main, ["macos", "--app", "blender", "--dry-run", "-I"])
    assert result.exit_code == 0, result.output
    assert "blender-5.2.2-macos-arm64.dmg" in result.output
    assert "dc4125399b8bfefe283cc1624d6cfc7809d1cac20ace51072127eb371f31f210" in result.output


@pytest.mark.parametrize("machine,arch,digest", [
    ("arm64", "Apple", "c881f919b9f5e44f5021828828f519ee7d08f4a1b3bf86a42c5495f306aa33a2"),
    ("x86_64", "Intel", "44f0ffbff2dab3c8f77360498943d6fcb7c608a9f501298dc10e55727794dfa3"),
])
def test_obs_dmg_matches_architecture_and_publisher(desktop, monkeypatch, machine, arch, digest):
    monkeypatch.setattr(desktop.platform, "machine", lambda: machine)
    monkeypatch.setattr(desktop.platform, "mac_ver", lambda: ("13.0", (), ""))
    plan = desktop.plan_desktop_install("obs")
    assert plan["bundle"] == "OBS.app" and plan["bundle_id"] == "com.obsproject.obs-studio"
    assert plan["team_id"] == "2MMRE5MTB8" and plan["notarized"]
    assert plan["download_version"] == "33.1.0"
    result = CliRunner().invoke(main, ["macos", "--app", "obs", "--dry-run", "-I"])
    assert result.exit_code == 0, result.output
    assert f"OBS-Studio-33.1.0-macOS-{arch}.dmg" in result.output
    assert digest in result.output


@pytest.mark.parametrize("system,machine", [("Darwin", "x86_64"), ("Linux", "arm64"), ("Windows", "AMD64")])
def test_blender_rejects_unverified_platforms(desktop, monkeypatch, system, machine):
    monkeypatch.setattr(desktop.platform, "system", lambda: system)
    monkeypatch.setattr(desktop.platform, "machine", lambda: machine)
    with pytest.raises(RuntimeError, match="macOS only"):
        desktop.plan_desktop_install("blender")


def test_blender_checksum_failure_precedes_mount(desktop, mac_install):
    apps, _, cache, calls = mac_install
    desktop.MAC_APPS["blender"]["sha256"] = "0" * 64
    with pytest.raises(RuntimeError, match="SHA-256"):
        desktop.setup_desktop_app("blender")
    assert not (apps / "Blender.app").exists()
    assert not list(cache.iterdir())
    assert not any(command[0].endswith("hdiutil") for command in calls)


@pytest.mark.parametrize("failure", ["signature", "notarization", "version", "copy"])
def test_blender_failed_verification_or_copy_detaches_image(desktop, mac_install, monkeypatch, failure):
    apps, _, cache, calls = mac_install
    original = desktop._run

    def run(command, **kwargs):
        suffix = {"signature": "codesign", "notarization": "spctl", "copy": "ditto"}.get(failure)
        if suffix and command[0].endswith(suffix):
            raise RuntimeError(failure + " failed")
        return original(command, **kwargs)

    monkeypatch.setattr(desktop, "_run", run)
    if failure == "version":
        original_bundle = desktop._mac_bundle
        monkeypatch.setattr(desktop, "_mac_bundle", lambda *a: {**original_bundle(*a), "version": "0.0.1"})
    with pytest.raises(RuntimeError):
        desktop.setup_desktop_app("blender")
    assert not (apps / "Blender.app").exists()
    assert not list(cache.iterdir())
    assert calls[-1][1] == "detach"


@pytest.mark.parametrize("app", ["chatgpt", "iterm", "doubao"])
def test_mac_reuses_user_application(desktop, mac_install, app):
    _, user_apps, _, calls = mac_install
    bundle = desktop.MAC_APPS[app]["bundle"]
    make_bundle(user_apps / bundle, desktop.MAC_APPS[app])
    result = desktop.setup_desktop_app(app)
    assert result["status"] == "already_installed"
    assert result["path"] == str(user_apps / bundle)
    assert not any(command[0] == "download" for command in calls)


@pytest.mark.parametrize("app", ["chatgpt", "iterm", "doubao"])
def test_mac_falls_back_to_user_applications(desktop, mac_install, monkeypatch, app):
    apps, user_apps, _, _ = mac_install
    real_access = desktop.os.access
    monkeypatch.setattr(desktop.os, "access", lambda p, mode: False if Path(p) == apps else real_access(p, mode))
    result = desktop.setup_desktop_app(app)
    assert result["path"] == str(user_apps / desktop.MAC_APPS[app]["bundle"])


@pytest.mark.parametrize("app", ["chatgpt", "iterm", "doubao"])
def test_mac_never_overwrites_invalid_existing_app(desktop, mac_install, app):
    apps, _, _, calls = mac_install
    target = apps / desktop.MAC_APPS[app]["bundle"]
    target.mkdir()
    sentinel = target / "keep.txt"
    sentinel.write_text("keep", encoding="utf-8")
    with pytest.raises(RuntimeError, match="never overwritten"):
        desktop.setup_desktop_app(app)
    assert sentinel.read_text(encoding="utf-8") == "keep"
    assert not calls


@pytest.mark.parametrize("failure", ["download", "signature", "copy", "timeout", "minimum_os"])
@pytest.mark.parametrize("app", ["chrome", "chatgpt", "doubao"])
def test_mac_failures_clean_staging_and_do_not_claim_success(desktop, mac_install, monkeypatch, failure, app):
    apps, _, cache, calls = mac_install
    original = desktop._run

    def run(command, **kwargs):
        if failure == "signature" and command[0].endswith("codesign"):
            raise RuntimeError("signature rejected")
        if failure in {"copy", "timeout"} and command[0].endswith("ditto"):
            if failure == "timeout":
                raise subprocess.TimeoutExpired(command, 1)
            raise OSError("copy failed")
        return original(command, **kwargs)

    monkeypatch.setattr(desktop, "_run", run)
    if failure == "download":
        def download(*args):
            raise OSError("network unavailable")
        monkeypatch.setattr(desktop, "_download", download)
    if failure == "minimum_os":
        monkeypatch.setattr(desktop.platform, "mac_ver", lambda: ("13.0", (), ""))
    result = CliRunner().invoke(main, [app])
    assert result.exit_code != 0
    assert "Installation verified" not in result.output
    assert not list(apps.iterdir())
    assert not list(cache.iterdir())
    if failure != "download":
        assert calls[-1][1] == "detach"


@pytest.mark.parametrize("unsafe", ["../escape", "symlink"])
@pytest.mark.parametrize("app", ["iterm", "wetype"])
def test_macos_apps_reject_unsafe_zip(desktop, mac_install, monkeypatch, unsafe, app):
    def download(url, archive):
        with zipfile.ZipFile(archive, "w") as bundle:
            if unsafe == "symlink":
                info = zipfile.ZipInfo("iTerm.app/link")
                info.external_attr = (stat.S_IFLNK | 0o777) << 16
                bundle.writestr(info, "../../escape")
            else:
                bundle.writestr(unsafe, "unsafe")
    monkeypatch.setattr(desktop, "_download", download)
    with pytest.raises(RuntimeError, match="archive"):
        desktop.setup_desktop_app(app)


@pytest.mark.parametrize("machine", ["arm64", "x86_64"])
def test_wetype_uses_input_method_directories(desktop, monkeypatch, tmp_path, machine):
    monkeypatch.setattr(desktop.platform, "machine", lambda: machine)
    system = tmp_path / "Library" / "Input Methods"
    user = tmp_path / "user" / "Library" / "Input Methods"
    monkeypatch.setattr(desktop, "_mac_input_method_dirs", lambda: (system, user))
    monkeypatch.setattr(desktop, "_mac_app_dirs", lambda: pytest.fail("not a desktop application"))
    monkeypatch.setattr(desktop.os, "access", lambda path, mode: Path(path) == system)
    assert desktop.plan_desktop_install("wetype")["path"] == str(system / "WeType.app")
    monkeypatch.setattr(desktop.os, "access", lambda *a: False)
    assert desktop.plan_desktop_install("wetype")["path"] == str(user / "WeType.app")
    (user / "WeType.app").mkdir(parents=True)
    monkeypatch.setattr(desktop.os, "access", lambda *a: True)
    assert desktop.plan_desktop_install("wetype")["path"] == str(user / "WeType.app")


def test_wetype_preserves_newer_existing_user_install(desktop, mac_install, monkeypatch):
    _, user, _, calls = mac_install
    monkeypatch.setitem(desktop.MAC_APPS, "wetype", {
        **desktop.MAC_APPS["wetype"], "download_version": "9.0.0",
    })
    make_bundle(user / "WeType.app", desktop.MAC_APPS["wetype"])
    monkeypatch.setitem(desktop.MAC_APPS, "wetype", {
        **desktop.MAC_APPS["wetype"], "download_version": "3.0.0",
    })
    result = CliRunner().invoke(main, ["wetype"])
    assert result.exit_code == 0, result.output
    assert "Already installed" in result.output
    assert "9.0.0" in result.output
    assert "System Settings > Keyboard > Text Input" in result.output
    assert "Fn+Space" in result.output
    assert {Path(command[0]).name for command in calls} == {"codesign", "spctl"}


@pytest.mark.parametrize("failure", ["signature", "notarization", "version", "copy"])
@pytest.mark.parametrize("app", ["wetype", "doubao"])
def test_signed_app_failure_never_installs_or_reports_success(desktop, mac_install, monkeypatch, failure, app):
    apps, _, cache, calls = mac_install
    original = desktop._run

    def run(command, **kwargs):
        suffix = {"signature": "codesign", "notarization": "spctl", "copy": "ditto"}.get(failure)
        if suffix and command[0].endswith(suffix):
            raise RuntimeError(failure + " failed")
        return original(command, **kwargs)

    monkeypatch.setattr(desktop, "_run", run)
    if failure == "version":
        original_bundle = desktop._mac_bundle
        monkeypatch.setattr(desktop, "_mac_bundle", lambda *a: {**original_bundle(*a), "version": "0.0.1"})
    result = CliRunner().invoke(main, [app])
    assert result.exit_code != 0
    assert "Installation verified" not in result.output
    assert "Default voice shortcuts" not in result.output
    assert not (apps / desktop.MAC_APPS[app]["bundle"]).exists()
    assert not list(cache.iterdir())


def test_wetype_invalid_existing_bundle_is_not_overwritten(desktop, mac_install):
    apps, _, _, calls = mac_install
    target = apps / "WeType.app"
    target.mkdir()
    (target / "keep.txt").write_text("keep", encoding="utf-8")
    result = CliRunner().invoke(main, ["wetype"])
    assert result.exit_code != 0
    assert "never overwritten" in result.output
    assert (target / "keep.txt").read_text(encoding="utf-8") == "keep"
    assert not calls


def test_wetype_broken_system_symlink_is_not_shadowed(desktop, monkeypatch, tmp_path, require_symlink_privilege):
    system = tmp_path / "system"
    system.mkdir()
    target = system / "WeType.app"
    target.symlink_to(tmp_path / "missing", target_is_directory=True)
    monkeypatch.setattr(desktop, "_mac_input_method_dirs", lambda: (system, tmp_path / "user"))
    monkeypatch.setattr(desktop, "_download", lambda *a: pytest.fail("must not download"))
    assert desktop.plan_desktop_install("wetype")["path"] == str(target)
    result = CliRunner().invoke(main, ["wetype"])
    assert result.exit_code != 0
    assert "never overwritten" in result.output


@pytest.mark.parametrize("machine,suffix", [
    ("arm64", "Arm64"), ("aarch64", "Arm64"),
    ("x86_64", "X64"), ("amd64", "X64"),
])
def test_doubao_plan_selects_official_architecture_without_io(desktop, monkeypatch, machine, suffix):
    monkeypatch.setattr(desktop.platform, "machine", lambda: machine)
    monkeypatch.setattr(desktop.platform, "mac_ver", lambda: ("12.0", (), ""))
    monkeypatch.setattr(desktop, "_run", lambda *a, **k: pytest.fail("no processes in a plan"))
    monkeypatch.setattr(desktop.urllib.request, "urlopen", lambda *a, **k: pytest.fail("no network in a plan"))
    monkeypatch.setattr(desktop, "_cache_dir", lambda: pytest.fail("no writes in a plan"))
    result = desktop.setup_desktop_app("doubao", dry_run=True)
    assert result["status"] == "planned" and result["verified"] is False
    assert result["url"] == (
        "https://lf-flow-web-cdn.doubao.com/obj/flow-doubao/doubao_pc/"
        f"2.34.6/Doubao_{suffix}_2.34.6.dmg"
    )
    assert result["bundle_id"] == "com.bot.pc.doubao"
    assert result["team_id"] == "96L78H6LMH"
    assert result["notarized"] is True


@pytest.mark.parametrize("machine,macos,error", [
    ("arm64", "11.7.10", "requires macOS 12.0"),
    ("ppc", "15.0", "architecture"),
])
def test_doubao_rejects_unsupported_mac_before_install_io(desktop, monkeypatch, machine, macos, error):
    monkeypatch.setattr(desktop.platform, "machine", lambda: machine)
    monkeypatch.setattr(desktop.platform, "mac_ver", lambda: (macos, (), ""))
    monkeypatch.setattr(desktop, "_download", lambda *a: pytest.fail("must not download"))
    monkeypatch.setattr(desktop, "_run", lambda *a, **k: pytest.fail("must not execute"))
    monkeypatch.setattr(desktop, "_cache_dir", lambda: pytest.fail("must not create cache"))
    result = CliRunner().invoke(main, ["doubao"])
    assert result.exit_code != 0
    assert error in result.output


@pytest.mark.parametrize("location", ["system", "user"])
def test_doubao_preserves_newer_existing_install(desktop, mac_install, location):
    apps, user, cache, calls = mac_install
    target = (apps if location == "system" else user) / "Doubao.app"
    make_bundle(target, {**desktop.MAC_APPS["doubao"], "download_version": "9.0.0"})
    result = desktop.setup_desktop_app("doubao")
    assert result["status"] == "already_installed"
    assert result["version"] == "9.0.0" and result["verified"] is True
    assert {Path(command[0]).name for command in calls} == {"codesign", "spctl"}
    assert not list(cache.iterdir())


def test_doubao_fresh_intel_install_uses_x64_artifact(desktop, mac_install, monkeypatch):
    _, _, _, calls = mac_install
    monkeypatch.setattr(desktop.platform, "machine", lambda: "x86_64")
    result = desktop.setup_desktop_app("doubao")
    assert result["status"] == "installed" and result["verified"] is True
    assert calls[0][0] == "download" and calls[0][1].endswith("/Doubao_X64_2.34.6.dmg")


@pytest.mark.parametrize("verification", ["codesign", "spctl"])
def test_doubao_untrusted_existing_app_is_preserved(desktop, mac_install, monkeypatch, verification):
    apps, _, cache, calls = mac_install
    target = apps / "Doubao.app"
    make_bundle(target, desktop.MAC_APPS["doubao"])
    original = desktop._run

    def run(command, **kwargs):
        if command[0].endswith(verification):
            raise RuntimeError("untrusted publisher or notarization")
        return original(command, **kwargs)

    monkeypatch.setattr(desktop, "_run", run)
    with pytest.raises(RuntimeError, match="untrusted"):
        desktop.setup_desktop_app("doubao")
    assert (target / "Contents" / "Info.plist").exists()
    assert not any(command[0] == "download" for command in calls)
    assert not list(cache.iterdir())


def test_doubao_broken_system_symlink_is_not_shadowed(desktop, mac_install, require_symlink_privilege):
    apps, user, _, calls = mac_install
    target = apps / "Doubao.app"
    target.symlink_to(apps / "missing", target_is_directory=True)
    make_bundle(user / "Doubao.app", desktop.MAC_APPS["doubao"])
    with pytest.raises(RuntimeError, match="never overwritten"):
        desktop.setup_desktop_app("doubao")
    assert target.is_symlink()
    assert not calls


def test_doubao_invalid_download_identity_is_rejected_before_copy(desktop, mac_install, monkeypatch):
    apps, _, cache, calls = mac_install
    original = desktop._run

    def run(command, **kwargs):
        result = original(command, **kwargs)
        if command[0].endswith("hdiutil") and command[1] == "attach":
            mount = Path(command[command.index("-mountpoint") + 1])
            info_path = mount / "Doubao.app" / "Contents" / "Info.plist"
            info = plistlib.loads(info_path.read_bytes())
            info["CFBundleIdentifier"] = "example.invalid"
            info_path.write_bytes(plistlib.dumps(info))
        return result

    monkeypatch.setattr(desktop, "_run", run)
    with pytest.raises(RuntimeError, match="bundle identity"):
        desktop.setup_desktop_app("doubao")
    assert not (apps / "Doubao.app").exists()
    assert not any(command[0].endswith("ditto") for command in calls)
    assert calls[-1][1] == "detach"
    assert not list(cache.iterdir())


def test_doubao_does_not_overwrite_app_appearing_during_copy(desktop, mac_install, monkeypatch):
    apps, _, cache, _ = mac_install
    target = apps / "Doubao.app"
    original = desktop._run

    def run(command, **kwargs):
        result = original(command, **kwargs)
        if command[0].endswith("ditto"):
            target.mkdir()
            (target / "keep.txt").write_text("another installer", encoding="utf-8")
        return result

    monkeypatch.setattr(desktop, "_run", run)
    with pytest.raises(RuntimeError, match="refusing to overwrite"):
        desktop.setup_desktop_app("doubao")
    assert (target / "keep.txt").read_text(encoding="utf-8") == "another installer"
    assert list(apps.iterdir()) == [target]
    assert not list(cache.iterdir())


def test_doubao_retains_cache_when_image_cannot_be_detached(desktop, mac_install, monkeypatch):
    _, _, cache, calls = mac_install
    original = desktop._run

    def run(command, **kwargs):
        if command[0].endswith("hdiutil") and command[1] == "detach":
            calls.append(command)
            return subprocess.CompletedProcess(command, 1, "", "busy")
        return original(command, **kwargs)

    monkeypatch.setattr(desktop, "_run", run)
    monkeypatch.setattr(desktop.os.path, "ismount", lambda path: Path(path).name == "volume")
    result = desktop.setup_desktop_app("doubao")
    assert result["verified"] is True
    assert calls[-1][1:3] == ["detach", "-force"]
    work = next(cache.iterdir())
    assert (work / "download.dmg").exists() and (work / "volume").exists()


def test_doubao_registered_without_changing_macos_defaults():
    from chatup.commands.macos import MACOS_APPS

    assert "doubao" not in MACOS_APPS
    for args in (["doubao", "--help"], ["--tree"], ["--tree-brief"]):
        result = CliRunner().invoke(main, args)
        assert result.exit_code == 0, result.output
        assert "doubao" in result.output


@pytest.mark.parametrize("relative", [
    "README.md", "README.en.md", "docs/commands.md", "docs/commands.en.md",
    "docs/cli-tree.md", "docs/cli-tree.en.md", "docs/capability-map.md",
    "docs/capability-map.en.md",
])
def test_doubao_is_documented(relative):
    text = (Path(__file__).resolve().parents[2] / relative).read_text(encoding="utf-8")
    assert "chatup doubao" in text


@pytest.mark.parametrize(
    "app,package_id,already_installed",
    [
        ("chrome", "Google.Chrome.EXE", True),
        ("chrome", "Google.Chrome.EXE", False),
        ("snipaste", "liule.Snipaste", True),
        ("snipaste", "liule.Snipaste", False),
    ],
)
def test_windows_exact_package_is_verified(desktop, monkeypatch, app, package_id, already_installed):
    monkeypatch.setattr(desktop.platform, "system", lambda: "Windows")
    monkeypatch.setattr(desktop.shutil, "which", lambda _: "C:/Program Files/winget.exe")
    calls = []

    monkeypatch.setattr(desktop, "_windows_chrome", lambda: (
        {"binary": "chrome.exe", "version": "154.0.0.1"}
        if already_installed or any(c[1] == "install" for c in calls) else None
    ))

    def run(command, **kwargs):
        calls.append(command)
        assert "--exact" in command and package_id in command
        assert "--accept-source-agreements" in command
        if command[1] == "list":
            present = already_installed or len(calls) > 1
            return subprocess.CompletedProcess(command, 0 if present else 1, f"App {package_id} 123" if present else "", "")
        assert "--no-upgrade" in command and "--silent" in command
        if app == "chrome":
            assert command[command.index("--scope") + 1] == "user"
        assert "--accept-package-agreements" in command
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(desktop, "_run", run)
    result = CliRunner().invoke(main, [app, "--yes"])
    assert result.exit_code == 0, result.output
    assert "Installation verified" in result.output
    assert len(calls) == (0 if app == "chrome" and already_installed else 1 if already_installed else 3)


def test_windows_missing_manager_and_failed_verification(desktop, monkeypatch):
    monkeypatch.setattr(desktop.platform, "system", lambda: "Windows")
    monkeypatch.setattr(desktop, "_windows_chrome", lambda: None)
    monkeypatch.setattr(desktop.shutil, "which", lambda _: None)
    with pytest.raises(RuntimeError, match="getwinget"):
        desktop.setup_desktop_app("chrome")
    monkeypatch.setattr(desktop.shutil, "which", lambda _: "winget.exe")
    monkeypatch.setattr(desktop, "_run", lambda command, **k: subprocess.CompletedProcess(command, 0, "Other app", ""))
    with pytest.raises(RuntimeError, match="verification failed"):
        desktop.setup_desktop_app("chrome")


def test_snipaste_rejects_linux_before_any_side_effect(desktop, monkeypatch):
    monkeypatch.setattr(desktop.platform, "system", lambda: "Linux")
    monkeypatch.setattr(desktop, "_download", lambda *a: pytest.fail("must not download"))
    result = CliRunner().invoke(main, ["snipaste", "--dry-run"])
    assert result.exit_code != 0
    assert "macOS and Windows only" in result.output


def test_linux_requires_explicit_privilege_before_download(desktop, monkeypatch):
    monkeypatch.setattr(desktop.platform, "system", lambda: "Linux")
    monkeypatch.setattr(desktop.platform, "machine", lambda: "x86_64")
    monkeypatch.setattr(desktop.shutil, "which", lambda name: "/usr/bin/apt-get" if name == "apt-get" else None)
    monkeypatch.setattr(desktop, "_is_root", lambda: False)
    monkeypatch.setattr(desktop, "_download", lambda *a: pytest.fail("must not download before privilege check"))
    result = CliRunner().invoke(main, ["chrome"])
    assert result.exit_code != 0
    assert "chatup chrome --sudo" in result.output


def test_linux_installs_and_reads_browser_version(desktop, monkeypatch, tmp_path):
    monkeypatch.setattr(desktop.platform, "system", lambda: "Linux")
    monkeypatch.setattr(desktop.platform, "machine", lambda: "x86_64")
    monkeypatch.setattr(desktop, "_is_root", lambda: False)
    monkeypatch.setattr(desktop, "_cache_dir", lambda: tmp_path)
    calls = []
    monkeypatch.setattr(desktop.shutil, "which", lambda name: "/usr/bin/" + name if name in {"apt-get", "sudo"} or (name == "google-chrome-stable" and calls) else None)
    monkeypatch.setattr(desktop, "_download", lambda url, path: path.write_bytes(b"package"))

    def run(command, **kwargs):
        calls.append(command)
        if "--version" in command:
            return subprocess.CompletedProcess(command, 0, "Google Chrome 150.0.1.2\n", "")
        assert command[:4] == ["sudo", "apt-get", "install", "-y"]
        assert Path(command[-1]).is_file()
        return subprocess.CompletedProcess(command, 0, "", "")

    monkeypatch.setattr(desktop, "_run", run)
    result = desktop.setup_desktop_app("chrome", sudo=True, yes=True)
    assert result["version"] == "150.0.1.2"
    assert result["status"] == "installed"
    assert desktop.setup_desktop_app("chrome")["status"] == "already_installed"
    assert len([c for c in calls if c[0] == "sudo"]) == 1


def test_subprocess_error_keeps_exit_code(desktop, monkeypatch):
    monkeypatch.setattr(desktop.subprocess, "run", lambda command, **k: subprocess.CompletedProcess(command, 7, "", "installer failed"))
    with pytest.raises(RuntimeError, match="exit 7.*installer failed"):
        desktop._run(["installer"])
