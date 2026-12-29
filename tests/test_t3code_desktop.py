"""Desktop installer acceptance for the T3 Code shortcut and explicit command."""
import plistlib

import pytest
from click.testing import CliRunner

from chatup.cli import main
from chatup.setup import desktop


@pytest.fixture
def host(monkeypatch, tmp_path):
    def select(system, machine, version="13.0"):
        monkeypatch.setattr(desktop.platform, "system", lambda: system)
        monkeypatch.setattr(desktop.platform, "machine", lambda: machine)
        monkeypatch.setattr(desktop.platform, "mac_ver", lambda: (version, (), ""))

    def unexpected(*args, **kwargs):
        pytest.fail(f"Unexpected installer side effect: {args}")

    monkeypatch.setattr(desktop, "_mac_app_dirs", lambda: (tmp_path, tmp_path / "user"))
    for name in ("_cache_dir", "_download", "_run"):
        monkeypatch.setattr(desktop, name, unexpected)
    return select


@pytest.mark.parametrize("machine,arch,digest", [
    ("arm64", "arm64", "d4225bddd776ae8bb5fa1bde427b5289a15313f2bda5cba86378a24942c3a9e6"),
    ("x86_64", "x64", "b57c5daeef1161302fd9de5c6b1c44ad06640fa2154c51073429292456728480"),
])
def test_preview_pairs_official_dmg_and_checksum(host, tmp_path, machine, arch, digest):
    host("Darwin", machine)
    for args in ([], ["desktop"]):
        result = CliRunner().invoke(main, ["t3code", *args, "--dry-run"])
        assert result.exit_code == 0, result.output
        url = f"https://github.com/pingdotgg/t3code/releases/download/v0.1.16/T3-Code-0.1.16-{arch}.dmg"
        assert url in result.output and digest in result.output
        assert str(tmp_path / "T3 Code (Beta).app") in result.output


@pytest.mark.parametrize("machine", ["arm64", "x86_64"])
def test_reject_bad_checksum_before_mount(host, tmp_path, machine, monkeypatch):
    host("Darwin", machine)
    monkeypatch.setattr(desktop, "_cache_dir", lambda: tmp_path)
    monkeypatch.setattr(desktop, "_download", lambda url, path: path.write_bytes(b"corrupt"))
    result = CliRunner().invoke(main, ["t3code"])
    assert result.exit_code != 0 and "SHA-256" in result.output
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("identifier", ["com.t3tools.t3code", "org.example.different"])
def test_existing_bundle_must_match_and_pass_signature_checks(host, tmp_path, monkeypatch, identifier):
    host("Darwin", "arm64")
    contents = tmp_path / "T3 Code (Beta).app" / "Contents"
    binary = contents / "MacOS" / "T3 Code (Beta)"
    binary.parent.mkdir(parents=True)
    binary.write_bytes(b"fixture")
    binary.chmod(0o755)
    (contents / "Info.plist").write_bytes(plistlib.dumps({
        "CFBundleIdentifier": identifier,
        "CFBundleExecutable": binary.name,
        "CFBundleShortVersionString": "0.2.0",
    }))
    calls = []
    monkeypatch.setattr(desktop, "_run", lambda command, **kwargs: calls.append(command))
    result = CliRunner().invoke(main, ["t3code"])
    assert binary.read_bytes() == b"fixture"
    if identifier == "com.t3tools.t3code":
        assert result.exit_code == 0, result.output
        assert "Already installed" in result.output and "0.2.0" in result.output
        codesign, gatekeeper = calls
        assert codesign[0].endswith("codesign") and "--strict" in codesign
        assert 'certificate leaf[subject.OU] = "ARK85ZXQ4Z"' in codesign[-2]
        assert gatekeeper[0].endswith("spctl") and "--assess" in gatekeeper
    else:
        assert result.exit_code != 0 and "bundle identity" in result.output
        assert not calls


@pytest.mark.parametrize("machine", ["AMD64", "ARM64"])
def test_windows_shortcut_and_explicit_agreements(host, machine):
    host("Windows", machine)
    for args in ([], ["--yes"], ["desktop"], ["desktop", "--yes"]):
        result = CliRunner().invoke(main, ["t3code", *args, "--dry-run"])
        assert result.exit_code == 0, result.output
        assert "winget install --id T3Tools.T3Code --exact" in result.output
        for flag in ("--accept-source-agreements", "--accept-package-agreements"):
            assert (flag in result.output) == ("--yes" in args)


@pytest.mark.parametrize("system,machine,version", [
    ("Darwin", "arm64", "12.7"), ("Darwin", "i386", "13.0"),
    ("Windows", "x86", ""), ("Linux", "x86_64", ""),
])
def test_unsupported_desktop_fails_before_installation(host, system, machine, version):
    host(system, machine, version)
    result = CliRunner().invoke(main, ["t3code", "desktop"])
    assert result.exit_code != 0 and "Error:" in result.output
