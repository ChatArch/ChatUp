# CLI Tree

ChatUp uses first-class top-level commands without forcing unlike browser artifacts and toolchains into one `browser` abstraction. Chrome for Testing, ChromeDriver, and Playwright own independent command sets, Python APIs, metadata, and storage roots.

## Top-Level Commands

```text
chatup
├── --help              # Show help for the current command
├── --version           # Print the package version
├── --tree              # Print the registered CLI tree with signatures
├── --tree-brief        # Print the same CLI tree without signatures
├── doctor              # Verify that ChatUp is callable
├── all                 # Select the complete host-supported CLI command tree
├── zsh                 # Configure zsh, plugins, and aliases
├── cc-connect          # Install ChatArch CC Connect
├── gitea               # Install ChatTea-compatible Gitea
├── glance              # Install the verified local ChatArch Glance runtime (do not start)
├── discourse           # Prepare Discourse config and ChatEnv-managed admin credentials
├── zulip               # Prepare Zulip Compose and ChatEnv-managed admin credentials
├── mysql               # Install ChatData-compatible MySQL
├── twikoo              # Install multi-instance Twikoo comment services
├── nginx               # Prepare user-level NGINX
├── crs                 # Install local Claude Relay Service plus Redis
├── t3code              # Install T3 Code Desktop or the t3 CLI
├── gemini              # Install official Gemini CLI / Desktop App
├── antigravity         # Install Google Antigravity CLI / Desktop App
├── claude              # Install/configure Claude Code
├── docker              # Check Docker and permissions
├── frp                 # Install FRP Client/Server
├── ffmpeg              # Install standalone ffmpeg and ffprobe (no Homebrew)
├── git-lfs             # Install official git-lfs (no Homebrew)
├── tmux                # Install standalone tmux (macOS/Linux, no Homebrew)
├── ripgrep             # Install official ripgrep (rg, no Homebrew)
├── aria2               # Install standalone aria2c (Linux/Windows x64, no Homebrew)
├── pwgen               # Build and install pwgen from official source (macOS/Linux, no Homebrew)
├── nodejs              # Install default LTS Node.js (nvm on POSIX; ChatArch portable ZIP on Windows)
├── setup               # Prepare Python with uv and pip, with optional preview
├── uv                  # Install uv and configure the ChatArch Python environment
├── chatgpt             # Install the new ChatGPT desktop app (includes Codex)
├── codex               # Configure Codex CLI and config files (uses CODEX_HOME when set)
├── cursor-agent        # Install/configure Cursor Agent CLI
├── opencode            # Install/configure OpenCode
├── lark-cli            # Install, verify or configure lark-cli with ChatEnv
├── hermes              # Install Hermes Agent and optional WebUI
├── workspace           # Initialize a ChatArch workspace
├── chrome              # Install regular Google Chrome for the current OS
├── snipaste            # Install Snipaste on macOS or Windows
├── iterm               # Install iTerm2 (macOS only)
├── wetype              # Install WeType (macOS only)
├── doubao              # Install Doubao desktop (macOS only)
├── uuremote            # Install UU Remote (macOS only)
├── cc-switch           # Install CC Switch from the official Windows MSI or macOS DMG
├── linux               # Install common Ubuntu or Debian packages with APT
├── macos               # Select macOS apps, including optional OBS Studio and Apple Silicon Blender
├── windows             # Install missing Windows tools with WinGet (x64 or ARM64)
├── remotion            # Initialize a locked local video project
├── chrome-for-testing  # Manage Google Chrome for Testing browsers
├── computer-use        # Preview Linux X11 Computer Use; --sudo applies
├── chromedriver        # Manage ChromeDriver WebDriver servers
└── playwright          # Manage Playwright packages and Chromium browsers
```

Run `chatup --tree` to read back the registered tree with parameter signatures and command purposes. `chatup --tree-brief` keeps the same nodes and descriptions while omitting signatures. See [Command Reference](commands.md) for complete options.

`chatup all [--list] [--only 'COMMAND PATH']... [--dry-run] [--sudo] [--yes] [-i|-I]` derives every supported leaf from the registered CLI, including nested paths like `chrome-for-testing install`. No checkbox is preselected and non-TTY use requires explicit `--only`. List and dry-run do not execute commands; required inputs, elevation and deletion confirmation still follow each original command's rules. See [Full Selector](commands.en.md#all).

`chatup uuremote [--dry-run] [--sudo] [--log-level LEVEL]` supports macOS 11+; fresh installs require `--sudo` and verify the pinned official pkg's SHA-256, signature and notarization. See [UU Remote](commands.en.md#uuremote).

## Standalone CLI Tools (No Homebrew)

```text
chatup ffmpeg [--dry-run] [--install-dir PATH] [-f|--force] [-i|-I]
chatup git-lfs [--version latest|TAG] [--dry-run] [--install-dir PATH] [-f|--force] [-i|-I]
chatup tmux [--version latest|TAG] [--dry-run] [--install-dir PATH] [-f|--force] [-i|-I]
chatup ripgrep [--version latest|TAG] [--dry-run] [--install-dir PATH] [-f|--force] [-i|-I]
chatup aria2 [--version latest|TAG] [--dry-run] [--install-dir PATH] [-f|--force] [-i|-I]
chatup pwgen [--dry-run] [--install-dir PATH] [-f|--force] [-i|-I]
```

Tools install to `~/.local/bin` on POSIX (`%LOCALAPPDATA%\chatup\bin` on Windows), enforce HTTPS plus SHA-256 verification, and reuse verified existing installs unless `--force` is passed. `git-lfs` never edits `~/.gitconfig`; `tmux` supports macOS/Linux only; `aria2` uses `abcfy2/aria2-static-build` for Linux and Windows x64 (macOS fails closed because upstream provides no prebuilt macOS binary). `pwgen` builds the pinned official `2.08` source tarball in a staging directory (macOS/Linux only; requires a C compiler and `make`). See [Command Reference](commands.en.md#standalone-cli-tools).

## T3 Code

```text
chatup t3code [--dry-run] [--yes]
├── cli [--dry-run]
└── desktop [--dry-run] [--yes] [--log-level LOG-LEVEL]
```

Without a subcommand, [T3 Code](commands.en.md#t3code) selects Desktop on macOS and Windows or the CLI on Linux.

## Gemini CLI and Desktop

```text
chatup gemini
├── cli [--dry-run]
└── desktop [--dry-run] [--log-level LEVEL]
```

`cli` installs the official npm package `@google/gemini-cli` (command `gemini`); `desktop` installs Google's native Gemini app on Apple Silicon macOS 15+. Both offer offline previews and separate `chatup all` selection. Gemini and the independent Antigravity App / `agy` have separate installations and configuration. See the [Gemini contract](commands.en.md#gemini).

## Antigravity CLI and Desktop

```text
chatup antigravity
├── cli [--dry-run] [--install-dir PATH]
└── desktop [--dry-run] [--log-level LEVEL]
```

`cli` uses Google's official installer for `agy` on macOS/Linux/Windows; `desktop` installs the architecture-specific Antigravity App on macOS 13+. Both support offline previews and separate selection through `chatup all`. See the [Antigravity contract](commands.en.md#antigravity) for download, verification and existing-installation behavior.

## Linux Computer Use

```text
chatup computer-use [--sudo] [--dry-run] [--display DISPLAY] [--xauthority XAUTHORITY] [--state STATE] [--home HOME]
```

The bare command plans read-only; `--sudo --dry-run` stays read-only, while `--sudo` applies. It selects a same-user X11 desktop and creates separate side entrypoints. See [Computer Use](computer-use.md).

## Local Glance Runtime

```text
chatup glance [--version latest|chatarch-vMAJOR.MINOR.PATCH] [--runtime-home PATH] [--dry-run] [-i|-I]
```

The bare command performs setup. It supports only Linux amd64 in the current published matrix, downloads the exact `ChatArch/glance` archive, `SHA256SUMS` and `BUILDINFO.txt`, verifies them, and reuses the ChatGlance portable APIs. The default root is `glance` under the effective ChatArch home. Existing configuration and data are preserved and no server is started. Use `chatglance runtime update` for an explicit installed-version change.

## Python Runtime

```text
chatup setup
├── --venv, --venv-path TEXT          # Target environment
├── --python, --python-version TEXT   # Default 3.12
├── --uv-path TEXT                    # Explicit uv executable
├── -f, --force                       # Clear and recreate an inactive environment
├── --no-activate, --no-shell-activate
└── --dry-run                         # Preview only

chatup uv
├── --venv, --venv-path TEXT
├── --python, --python-version TEXT
├── -f, --force
├── --activate / --no-activate
└── -l, --log-level TEXT
```

Both commands share the installer and target `$CHATARCH_HOME/venv` by default (`~/.chatarch/venv` if unset). `--no-activate` preserves existing startup files. Windows skips this step. See [environment options](commands.en.md#setup).

## Common Ubuntu and Debian packages

```text
chatup linux
├── --profile common|quicksetup       # Preselect 27 or 30 packages
├── --app, --package NAME             # Repeat to replace the profile selection
├── --list                            # Display the catalog
├── --dry-run                         # Preview offline
├── --no-update                       # Skip apt-get update
├── --sudo                            # Allow non-root users to install via sudo
├── -y, --yes                         # Confirm installation
└── -i, --interactive / -I, --no-interactive
```

`chatup linux --list` and `chatup linux --dry-run` work on any platform. The default `common` profile leaves `nginx`, `openssh-server` and `network-manager` unchecked. See [installation details](commands.en.md#linux).

## Windows tools

```text
chatup windows [--app NAME | --package NAME]... [--list] [--dry-run] [--yes | -y] [-i | -I]
```

`chatup windows --list` shows selections and WinGet IDs. Use `chatup windows --dry-run` offline on any platform. Windows x64 and ARM64 also support `chatup all --only windows --dry-run -I` to preview the default tools. See [installation details](commands.en.md#windows).

## macOS Apps

```text
chatup macos [--app snipaste|iterm|chrome|blender|obs]... [--dry-run] [--log-level LEVEL] [-i|-I]
```

macOS only, with Snipaste, iTerm2, Chrome and Blender checked by default on Apple Silicon; Intel retains the first three. OBS Studio is optional on macOS 13+. Space toggles and Enter installs. Repeat `--app` to select a subset, use `-I` to skip prompts, or `--dry-run` to preview. See the [macOS install contract](commands.md#macos).

## Remotion Video Projects

```text
chatup remotion [PROJECT_DIR] [--browser-executable PATH] [--dry-run] [--log-level LEVEL] [-i|-I]
```

Create a local video project with locked dependencies. Missing directories prompt in a terminal, and existing unrelated paths are protected. See the [Remotion contract](commands.md#remotion) for runtime requirements and browser behavior.

## Chrome, Snipaste, and iTerm2

```text
chatup chrome [--dry-run] [--sudo] [-y|--yes] [--log-level LEVEL]
chatup snipaste [--dry-run] [-y|--yes] [--log-level LEVEL]
chatup iterm [--dry-run] [--log-level LEVEL]
```

Chrome installs the regular system browser; Snipaste supports macOS and Windows; iTerm2 is macOS-only. See the [install contract](commands.md#chrome-iterm).

## WeType

```text
chatup wetype [--dry-run] [--log-level LEVEL]
```

Install the official signed input method in Input Methods. Reuse verified existing installations; print activation and default Fn / Fn+Space voice shortcut guidance. See the [WeType contract](commands.md#wetype).

## Doubao Desktop App

```text
chatup doubao [--dry-run] [--log-level LOG-LEVEL]
```

Install official 2.34.6 on Apple Silicon and Intel Macs running macOS 12+, using Arm64 / X64 DMGs. Verify signatures and notarization, and reuse existing installations. A dry run makes no network requests, subprocesses or directory writes. See the [Doubao install contract](commands.md#doubao) for native paths, failure cleanup and Python APIs.

## CC Switch

```text
chatup cc-switch [--dry-run] [--log-level LOG-LEVEL]
```

Windows x64 and ARM64 use the matching `4.0.59` MSI. Apple Silicon and Intel Macs running macOS 12+ use the `4.0.58` Universal DMG without Homebrew. Both verify downloads against pinned SHA-256 digests and reuse valid installations. Preview offline with `chatup cc-switch --dry-run` or `chatup all --only cc-switch --dry-run -I`. See the [CC Switch install contract](commands.en.md#cc-switch).

## ChatGPT Desktop App

```text
chatup chatgpt
├── --dry-run   # Show the install plan without running it
└── -y, --yes   # Accept Windows Store source/package agreements
```

Installs the new ChatGPT desktop app including Codex, not the Codex CLI or ChatGPT Classic. macOS uses Homebrew; Windows uses the exact official Microsoft Store ID. See the [desktop install contract](commands.md#chatgpt-desktop) for prerequisites, Linux preview guidance, native storage paths and Python APIs.

## Twikoo

```text
chatup twikoo
├── --version VERSION
├── --repo OWNER/REPO
├── --home PATH
├── --name INSTANCE
├── --port PORT
├── --bind-address ADDRESS
├── --install / --no-install
├── --init / --no-init
├── --service / --no-service
├── --start / --no-start
├── --smoke / --no-smoke
└── --force
```

`chatup twikoo` installs Twikoo from GitHub Release binaries and prepares the multi-instance layout under `~/.chatarch/twikoo/instances/<name>/`. Each instance gets its own `bin/twikoo` and adjacent `bin/.env -> ../env/twikoo.env`, so instances do not accidentally share the runtime-adjacent `.env` that the release binary auto-loads. It binds to `127.0.0.1` by default; local/public domain entry remains the responsibility of NGINX/public-entry.

## Cursor Agent

```text
chatup cursor-agent
├── --auth-json PATH
├── --auth-env PATH
├── -e, --env FILE_OR_PROFILE
├── --env-profile NAME
├── --save-profile NAME
├── --cli-config PATH
├── --agent-state PATH
├── --api-key-env NAME
├── --credential-store native|file-wrapper
├── --install-only
├── --verify / --no-verify
└── -i / -I
```

`cursor-agent` manages Cursor Agent CLI installation and login-state copying, and registers the ChatEnv `CursorAgent` config type. It never prints tokens in argv or output; Cursor-owned files such as `auth.json`, `cli-config.json`, and `agent-cli-state.json` are written safely, while ChatEnv profile `.env` files are left to ChatEnv's own storage mechanism. `-e/--env` can quickly read either an env file or a ChatEnv profile. For migrated Linux file auth on macOS, use `--credential-store file-wrapper` to write a token-free wrapper.

Common migration form:

```bash
chatup cursor-agent --auth-json ./auth.json --cli-config ./cli-config.json --agent-state ./agent-cli-state.json --credential-store file-wrapper -I
chatup cursor-agent -e ./cursor.env --credential-store file-wrapper -I
chatup cursor-agent -e work --credential-store file-wrapper -I
```

## Artifact Identity

| Backend | Actual artifact | Role |
| --- | --- | --- |
| `chrome-for-testing` | Google Chrome for Testing | Launchable browser with extension and CDP support |
| `chromedriver` | ChromeDriver | WebDriver protocol server; not a browser |
| `playwright` | Playwright package + Playwright Chromium | Pins package, revision, browser version, and executable path |

`Chrome for Testing` is Google's official distribution name. The `for-testing` suffix identifies the artifact; it does not expose a ChatUp `test` operation. None of the three backends has a `test` subcommand. Health checks are named `doctor`.

`chatup chromium` is intentionally unregistered. ChatUp will add an independent Chromium backend only after selecting and verifying a real Chromium source, revision contract, platform layout, and acceptance path.

## Chrome for Testing

```text
chatup chrome-for-testing
├── install
│   ├── --version VERSION
│   ├── --channel stable|beta|dev|canary
│   ├── --platform PLATFORM
│   ├── --home PATH
│   ├── --sha256 HEX
│   ├── --force
│   ├── --doctor / --no-doctor
│   ├── --output text|json
│   └── -i / -I
├── list [--home PATH] [--output text|json]
├── show [VERSION] [--platform PLATFORM] [--output text|json] [-i|-I]
├── path [VERSION] [--platform PLATFORM] [--output text|json] [-i|-I]
├── doctor [VERSION] [--execute|--no-execute] [--output text|json] [-i|-I]
├── remove [VERSION] --yes [--output text|json] [-i|-I]
└── gc [--dry-run|--apply] [--yes] [--minimum-age-hours HOURS]
```

`--version` and `--channel` are mutually exclusive for installation. Stable is the default when neither is given. Resolve-style operations require an exact four-component version; channels and old `chrome@...` / `cft@...` references are rejected.

```bash
chatup chrome-for-testing install --channel stable -I
chatup chrome-for-testing install --version 145.0.7632.6 --output json -I
chatup chrome-for-testing path 145.0.7632.6 -I
chatup chrome-for-testing doctor 145.0.7632.6 --output json -I
```

## ChromeDriver

```text
chatup chromedriver
├── install
│   ├── --version VERSION
│   ├── --channel stable|beta|dev|canary
│   ├── --match-browser PATH
│   ├── --match-cft-version VERSION
│   ├── --platform PLATFORM
│   ├── --home PATH
│   ├── --sha256 HEX
│   ├── --force
│   ├── --doctor / --no-doctor
│   ├── --output text|json
│   └── -i / -I
├── list [--home PATH] [--output text|json]
├── show [VERSION] [--platform PLATFORM] [--output text|json] [-i|-I]
├── path [VERSION] [--platform PLATFORM] [--output text|json] [-i|-I]
├── doctor [VERSION] [--execute|--no-execute] [--output text|json] [-i|-I]
├── remove [VERSION] --yes [--output text|json] [-i|-I]
└── gc [--dry-run|--apply] [--yes] [--minimum-age-hours HOURS]
```

The four install selectors are mutually exclusive. `--match-browser` reads `--version` from the supplied browser binary, resolves Google's build manifest first, and falls back to the milestone manifest; the browser and driver patch components need not match. `--match-cft-version` uses an exact CFT version directly. ChromeDriver is not involved in ChatPost's current extension/CDP Zhihu path.

```bash
chatup chromedriver install --channel stable -I
chatup chromedriver install --match-cft-version 145.0.7632.6 -I
chatup chromedriver install --match-browser /path/to/browser --output json -I
```

## Playwright

```text
chatup playwright
├── install [VERSION]
│   ├── --browser chromium
│   ├── --home PATH
│   ├── --force
│   ├── --doctor / --no-doctor
│   ├── --output text|json
│   └── -i / -I
├── path [VERSION] [--browser chromium] [--output text|json] [-i|-I]
└── doctor [VERSION] [--execute|--no-execute] [--output text|json] [-i|-I]
```

The Playwright backend accepts an exact three-component package version. `install` uses an available Node.js/npm runtime to install that package and download its declared Chromium revision into the same ChatArch-owned installation. `path` returns the executable resolved by Playwright itself. This backend creates no profile, launches no browser, and installs no ChromeDriver.

```bash
chatup nodejs -I
chatup playwright install 1.61.1 --output json -I
chatup playwright path 1.61.1 -I
chatup playwright doctor 1.61.1 --output json -I
```

## Independent Storage

```text
~/.chatarch/
├── chrome-for-testing/
│   └── <version>/<platform>/
│       ├── installation.json
│       └── <Google archive tree>/
├── chromedriver/
│   └── <version>/<platform>/
│       ├── installation.json
│       └── <Google archive tree>/
└── playwright/
    └── <playwright-version>/<browser>/
        ├── installation.json
        ├── package/
        └── browsers/
```

Chrome for Testing and ChromeDriver enforce official Google HTTPS provenance, optional SHA-256 verification, bounded ZIP extraction, and atomic directory replacement. Playwright uses npm package integrity and Playwright's browser manifest/download flow with the same atomic installation boundary. None modifies system Chrome, creates profiles, stores cookies, or manages accounts/extensions.

`remove` requires explicit `--yes`. `gc` defaults to dry-run and only targets backend temporary/backup directories older than the minimum age; deletion requires `--apply --yes`.

## ChatStyle Interaction

Recoverable missing inputs use ChatStyle `CommandSchema`:

- `-i` forces missing-value prompts for the current subcommand;
- `-I` disables prompts and fails fast when required values are absent;
- `CHATARCH_AUTO_PROMPT=0/false/no/off` disables automatic prompting;
- CLI and prompted values receive the same validation;
- destructive remove/gc paths still require `--yes` and are never relaxed by a default prompt.

## Python API

Consumers choose an exact backend module instead of a generic Browser base:

```python
from chatup.chrome_for_testing import resolve as resolve_cft
from chatup.chromedriver import resolve as resolve_driver
from chatup.playwright import resolve as resolve_playwright

browser = resolve_cft("145.0.7632.6")
driver = resolve_driver("145.0.7632.6")
playwright_browser = resolve_playwright("1.61.1", browser="chromium")
print(browser.binary_path)
print(driver.binary_path)
print(playwright_browser.binary_path)
```

ChatPost can select either a `chatup.chrome_for_testing` or `chatup.playwright` descriptor according to the proven task. It still owns isolated user-data directories, runner processes, CDP/bridge endpoints, extensions, manual login, account mapping, and the publication ledger.
