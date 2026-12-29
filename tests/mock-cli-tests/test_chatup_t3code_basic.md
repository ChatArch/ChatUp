# T3 Code desktop installation contract

On macOS and Windows, `chatup t3code` selects the same installer as
`chatup t3code desktop`. Preview either command with `--dry-run` without
downloading files, creating an installer cache or running subprocesses.

- For macOS 13 or later, match the official T3 Code 0.1.16 DMG and SHA-256
  to Apple Silicon or Intel. Reject an incorrect checksum before mounting.
- Verify `T3 Code (Beta).app` by bundle ID `com.t3tools.t3code`, executable,
  version, T3 Tools team `ARK85ZXQ4Z`, strict signature and Gatekeeper
  notarization. Reuse verified installations and preserve invalid bundles.
- On Windows x64 and ARM64, use the exact WinGet ID `T3Tools.T3Code`.
  Accept source and package agreements only with explicit `--yes`.
- Reject unsupported desktop hosts before contacting the network or writing
  files. Installing the app does not launch it or sign in.

```sh
chatup t3code --dry-run
chatup t3code desktop --dry-run
chatup t3code desktop --yes --dry-run
```

The Linux shortcut selects the CLI. A parent-level `--dry-run` must still apply
with an explicit leaf. Keep both leaves separate in `chatup all`, filter them
by platform and forward Windows agreement flags only to Desktop.

If the standalone installer exits unsuccessfully, report the exit code
without echoing its stderr. Download diagnostics can include signed URLs.
Check that temporary files are removed and existing launchers are retained.

For an existing launcher, the CLI preview describes verification only.
When an installation times out, stop the shell and its download helpers.
