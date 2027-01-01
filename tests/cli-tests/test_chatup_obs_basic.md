# OBS Studio installation acceptance

1. Check `chatup macos --help` and confirm `obs` appears in the `--app` choices.
2. On macOS 13 or later, compare `chatup macos --app obs --dry-run -I` with the official [OBS Studio 33.1.0 release](https://github.com/obsproject/obs-studio/releases/tag/33.1.0). Confirm the architecture-specific URL, SHA-256 and `/Applications/OBS.app` target.
3. Confirm the default `chatup macos --dry-run -I` selection remains the original four apps and does not include OBS Studio.
4. On an authorized Mac, run the installer only when desired. Existing valid `OBS.app` installations should be verified and reused without another download.
