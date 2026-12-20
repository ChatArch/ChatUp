# Agent tools on Windows

- With a working standalone lark-cli.exe and no npm, run `chatup LARK-CLI --install-only -I` twice. Verify the same executable and leave Node, application settings and user accounts unchanged.
- `chatup lark-cli --dry-run -I` previews the launcher and setup steps offline. Do not read credentials or run installers. Retain the agent context policy.
- With no credentials, a noninteractive configuration request must fail before bootstrapping Node. When credentials are provided, pass the secret via stdin and keep both the version check and configuration on the same launcher.
- If the standalone binary is absent, preserve managed npm support. Fail on a missing or broken launcher. Do not start login or change identity policies.
- Installation-only workflows should not require account credentials. Explicit command verification must report a failing launcher.
