# T3 Code installation acceptance

1. Inspect `chatup --tree`, `chatup --tree-brief`, `chatup t3code --help` and
   `chatup all --list`. The batch selector only offers supported leaves.
2. Run `chatup t3code --dry-run`. Compare with `chatup t3code desktop --dry-run`
   on macOS and Windows, or `chatup t3code cli --dry-run` on Linux.
   Confirm that previews leave files and processes untouched.
3. On an authorized Mac, run `chatup t3code` and then `chatup t3code desktop`.
   Confirm that a fresh install verifies its DMG, bundle, publisher and
   notarization. A repeat must reuse the signed app even if newer. Preserve
   existing apps during testing. On Windows, check the exact WinGet package.
4. On a supported CLI host run `chatup t3code cli` twice and compare the
   reported version with `~/.local/bin/t3 --version`. Test reuse with the
   desktop launcher after first launch. Do not start a server, import
   conversations or request credentials as part of installation.
