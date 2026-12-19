# CC Switch real acceptance (no Homebrew)

Use an authorized Mac running macOS 12 or later without relying on Homebrew.
Record whether `/Applications/CC Switch.app` or `~/Applications/CC Switch.app`
already exists. Never move or replace an existing installation just to exercise
fresh install.

1. Run installed `chatup cc-switch --help`, `chatup cc-switch --dry-run`, and
   `chatup --tree`. Confirm the pinned official `CC-Switch-v4.0.58-macOS.dmg`
   URL, SHA-256 digest, and native application destination. Dry-run must not
   download or write installer state.
2. Run `chatup cc-switch`, then repeat. Confirm `com.ccswitch.desktop`, version
   `4.0.58`, Developer ID Team `R8UR22V2F9`, and Gatekeeper notarization. A
   valid existing app, including a newer version, must be reused.
3. Fresh installation must verify SHA-256, signature, notarization, and version
   before atomic placement, followed by readback, image detach, and cache/staging
   cleanup.
4. Do not launch, sign in, or enable local proxy/failover mode during installer
   acceptance. `chatup macos` retains its existing default selection.

```sh
chatup cc-switch --help
chatup cc-switch --dry-run
chatup cc-switch
chatup cc-switch
chatup --tree
```
