# Windows software selection

- On every host, `chatup windows --list` labels the WinGet IDs and checks Git, 7-Zip and Windows Terminal. Repeated `--app` or `--package` arguments replace that selection.
- `chatup windows --app git --package vscode --dry-run -I` shows each exact ID once without launching WinGet. An unknown name fails before any changes.
- Windows x64 and ARM64 support installation. The interactive checkbox can be cleared or cancelled. A non-interactive install requires `--yes` to accept package/source agreements. Skip installed packages and verify every new installation.
- On Windows, `chatup all --only windows --dry-run -I` previews the default selection. `--yes` confirms only the selected actions. Do not pass sudo to WinGet. Linux and macOS exclude the Windows action from the selector.
