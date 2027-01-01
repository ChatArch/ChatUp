# ChatUp CLI Capability Map

This page is the concise capability map for the current ChatUp CLI. Use it to check which machine bootstrap, local-service, and agent-toolchain workflows have first-class commands, and which boundaries still belong to sibling projects or system operations.

For complete options, default paths, and command contracts, see [Command Reference](commands.md). For the new-machine path, see [Quick Start](quickstart.md).

## Top-level Commands

```text
chatup
|-- doctor      # Check that ChatUp is callable
|-- setup       # Prepare Python with uv and pip
|-- uv          # Install uv and create the default ChatArch Python runtime
|-- workspace   # Initialize the ChatArch workspace scaffold
|-- nodejs      # Install default LTS Node.js (nvm on POSIX; ChatArch portable ZIP on Windows)
|-- docker      # Check Docker and show sudo guidance when needed
|-- zsh         # Configure zsh / oh-my-zsh / plugins / aliases
|-- chrome              # Install regular Google Chrome for the current OS
|-- snipaste            # Install Snipaste on macOS or Windows
|-- iterm               # Install iTerm2 (macOS only)
|-- wetype              # Install WeType (macOS only)
|-- doubao              # Install Doubao desktop (macOS only)
|-- uuremote            # Install UU Remote (macOS only)
|-- cc-switch           # Install CC Switch from the official Windows MSI or macOS DMG
|-- all                 # Filter and select the complete command tree for this host
|-- linux               # Select and install common Ubuntu or Debian packages with APT
|-- macos               # Select supported macOS apps, including Blender on Apple Silicon
|-- windows             # Install missing Windows tools with WinGet (x64 or ARM64)
|-- remotion            # Initialize a locked local video project
|-- chrome-for-testing # Manage Google Chrome for Testing browsers
|-- computer-use       # Preview/apply same-user Linux X11 Computer Use
|-- chromedriver       # Manage ChromeDriver WebDriver servers
|-- playwright         # Manage Playwright packages and Chromium browsers
|-- frp         # Install FRP Client/Server
|-- ffmpeg      # Install standalone ffmpeg and ffprobe (no Homebrew)
|-- git-lfs     # Install official git-lfs (no Homebrew)
|-- tmux        # Install standalone tmux (macOS/Linux, no Homebrew)
|-- ripgrep     # Install official ripgrep (rg, no Homebrew)
|-- aria2       # Install standalone aria2c (Linux/Windows x64, no Homebrew)
|-- pwgen       # Build and install pwgen from official source (macOS/Linux, no Homebrew)
|-- gitea       # Install ChatTea-compatible Gitea runtime/config/service
|-- glance      # Install a verified loopback ChatArch Glance runtime
|-- discourse   # Prepare Discourse config and ChatEnv-managed admin credentials
|-- zulip       # Prepare Zulip Compose and ChatEnv-managed admin credentials
|-- mysql       # Install ChatData-compatible MySQL runtime/instance/service
|-- twikoo      # Install multi-instance Twikoo runtime/instance/service
|-- nginx       # Prepare user-level NGINX runtime and entry templates
|-- crs         # Install local Claude Relay Service + Redis + smoke check
|-- cc-connect  # Install CC Connect CLI and runtime dependencies
|-- t3code              # Install T3 Code Desktop or the t3 CLI
|-- gemini              # Install official Gemini CLI / Desktop App
|-- antigravity         # Install Google Antigravity CLI / Desktop App
|-- claude      # Configure Claude Code CLI and config files
|-- chatgpt     # Install the new ChatGPT desktop app (includes Codex)
|-- codex       # Configure Codex CLI and config files (uses CODEX_HOME when set)
|-- cursor-agent # Configure Cursor Agent CLI auth and config files
|-- opencode    # Configure OpenCode CLI and config files
|-- hermes      # Install Hermes Agent and optional WebUI
`-- lark-cli    # Install, verify or configure lark-cli with ChatEnv
```

## Capability Groups

<div class="grid cards" markdown>

- **Base Runtime**

    `setup`, `uv`, `linux`, `windows`, `nodejs`, `docker`, `zsh`, `chrome-for-testing`, `chromedriver`, `playwright`, `frp`, `ffmpeg`, `git-lfs`, `tmux`, `ripgrep`, `aria2`, and `pwgen` prepare common dependencies for a new machine. `doctor` is the minimum health check.

- **Linux X11 Computer Use**

    `computer-use` plans same-user desktop reuse, a managed driver, and separate entrypoints without writes; only `--sudo` applies. See [Computer Use](computer-use.md).

- **Local Services**

    `gitea`, `glance`, `discourse`, `zulip`, `mysql`, `twikoo`, `nginx`, and `crs` prepare common ChatArch local services with user-level defaults under `~/.chatarch/...`.

- **Agent Toolchains**

    `claude`, `codex`, `cursor-agent`, `opencode`, `hermes`, `cc-connect`, and `lark-cli` configure model CLIs, agent runtimes, and Feishu/Lark tooling.

- **Workspace Scaffold**

    `workspace` creates the ChatArch workspace directories such as `AGENTS.md`, `projects/`, `core/`, `skills/`, and `public/`.

</div>

## Base Runtime

```text
chatup doctor              # Check that the CLI is callable
chatup setup --dry-run     # Preview Python 3.12, pip and uv installation
chatup uv                  # Prepare the same Python environment
chatup linux --list        # List common Ubuntu and Debian packages
chatup windows --list      # List Windows tools and WinGet IDs
chatup nodejs              # Install default LTS Node.js (nvm on POSIX; ChatArch portable ZIP on Windows)
chatup docker              # Check Docker daemon and current-user permissions
chatup zsh                 # Configure zsh / oh-my-zsh / plugins / aliases
chatup chrome-for-testing  # Manage versioned Google Chrome for Testing browsers
chatup chromedriver        # Manage ChromeDriver WebDriver servers
chatup playwright          # Manage Playwright packages and Chromium browsers
chatup frp                 # Install FRP Client/Server
```

[`chatup setup`](commands.en.md#setup) prepares Python in `$CHATARCH_HOME/venv` (default `~/.chatarch/venv`). [`chatup linux`](commands.en.md#linux) installs missing packages through APT. The default `common` profile preselects 27 packages. The `quicksetup` profile adds `nginx`, `openssh-server` and `network-manager`. Preview on any platform with `chatup linux --dry-run`.

[`chatup windows`](commands.en.md#windows) installs missing tools through WinGet. Git, 7-Zip and Windows Terminal are selected by default. Preview on any platform with `chatup windows --dry-run`.

These commands only prepare the dependencies ChatArch commonly needs. They are not a general-purpose OS package-management layer. On Windows, `chatup nodejs` first reads a suitable Node/npm runtime from the current PATH; otherwise it installs an official Node.js LTS portable ZIP verified against the official SHA-256 manifest under `$CHATARCH_HOME/nodejs`, and npm runs through the detected `node.exe` and `npm-cli.js` argv list. Global packages installed through that managed runtime use `$CHATARCH_HOME/nodejs/npm`, not a system npm prefix. Running `chatup nodejs` or directly setting up Codex/OpenCode and other npm tools de-duplicates and saves the managed Node and npm directories in the current-user PATH, reads them back, and prepends them to the current process without dropping its Python/system entries; it does not modify system PATH. Fresh terminals can resolve the corresponding tools directly. A suitable existing Node installation is reused instead of forcibly replaced. `chatup chrome-for-testing` exposes a machine-readable browser descriptor for extension/CDP consumers such as ChatPost; `chatup chromedriver` exposes an independent driver descriptor for WebDriver consumers. `chatup playwright` pins the Playwright package, browser revision/version, and executable path. Profiles, accounts, and cookies remain consumer-owned.

## Local Services

```text
chatup gitea               # Align with ChatTea binary/work path/config/service
chatup glance              # Verify and initialize a loopback runtime without starting it
chatup mysql               # Align with ChatData runtime/instance/service
chatup nginx               # Prepare ~/.chatarch/nginx runtime/config/log/run/temp
chatup crs                 # Prepare local CRS, Redis, secrets, admin SPA, and smoke check
```

Local-service commands use user-level layouts by default:

| Command | Default directory | Runtime boundary |
| --- | --- | --- |
| `chatup gitea` | `~/.chatarch/chattea` | Gitea binds to `127.0.0.1:3000` by default; public entry belongs to NGINX/public-entry. |
| `chatup glance` | `~/.chatarch/glance` | Installs only verified maintained artifacts and preserves runtime data; start, update and public entry remain explicit operations. |
| `chatup mysql` | `~/.chatarch/chatdata` | MySQL binds to `127.0.0.1:3307` by default and can create a user-level service. |
| `chatup nginx` | `~/.chatarch/nginx` | Does not write `/etc/nginx` or reload system services; can render entry templates. |
| `chatup crs` | `~/.chatarch/crs/local` | Local CRS + Redis + smoke check with restricted secret-file permissions. |

## Desktop App

`chatup macos` defaults to Snipaste, iTerm2, Chrome and Blender on Apple Silicon, or the first three on Intel. OBS Studio is optional on macOS 13+ and unchecked by default. It supports explicit `--app` subsets, `-I` for scripts and `--dry-run` previews, using signed official downloads without Homebrew. Blender and OBS Studio also check pinned artifacts' SHA-256 values and notarization. See the [macOS install command](commands.md#macos).

`chatup remotion PROJECT_DIR` creates a local video project with locked dependencies and a renderable example. It requires existing Node/npm, protects existing directories and detects a local browser. Projects can use the Chrome/Blender tools prepared by the macOS installer. See the [Remotion contract](commands.md#remotion).

`chatup chrome` installs regular Google Chrome for the current OS. `chatup snipaste` installs Snipaste on macOS or Windows. `chatup iterm` installs iTerm2 on macOS. All three support `--dry-run` and reuse verified existing installations; macOS does not require Homebrew and Windows verifies exact WinGet package IDs. See the [install contract](commands.md#chrome-iterm).

`chatup wetype` installs the signed official macOS input method in Input Methods, reuses verified existing installations and prints activation/voice shortcut guidance. Supports `--dry-run`; Windows and Linux are not supported. See the [WeType contract](commands.md#wetype).

[`chatup t3code`](commands.en.md#t3code) installs Desktop on macOS and Windows or the standalone CLI on Linux. Both commands support offline previews and separate selection in `chatup all`.

`chatup gemini cli` installs the official npm package `@google/gemini-cli` (command `gemini`, Node.js 20+). `chatup gemini desktop` installs Google's native Gemini app on Apple Silicon macOS 15+, verifying bundle identity, Google signature and notarization. Both offer offline previews and verified existing-install reuse, with configuration independent of Antigravity App / `agy`. See the [Gemini contract](commands.en.md#gemini).

`chatup antigravity cli` installs and verifies official `agy` on macOS/Linux/Windows x64/arm64. `chatup antigravity desktop` installs Antigravity App 2.36.0 on macOS 13+, verifying Google signature and notarization. Both support offline previews, reuse existing installations and appear as separate host-supported `chatup all` actions. See the [Antigravity contract](commands.en.md#antigravity).

`chatup chatgpt` installs the official new ChatGPT desktop app including Codex directly from OpenAI's architecture-specific DMG on macOS 13+, without Homebrew, or through the exact Microsoft Store product on Windows. `--dry-run` has no side effects. macOS verifies bundle identity, OpenAI signature and notarization, reuses valid existing apps and cleans temporary downloads under the ChatArch cache; Windows checks Store registration. No launch, login, Codex CLI config changes or automatic Linux preview installation. See the [desktop install contract](commands.md#chatgpt-desktop).

`chatup doubao` installs official Doubao 2.34.6 on Apple Silicon or Intel Macs running macOS 12+, without Homebrew. It supports side-effect-free `--dry-run`, signature/notarization checks and reuse of existing installations. It does not overwrite invalid apps, launch, log in, grant permissions or add Doubao to `chatup macos` defaults. See the [Doubao install contract](commands.md#doubao).

`chatup all` enumerates every supported actionable registered command (including Agent/workspace, service and browser-management actions) by OS/architecture; checkboxes start unselected. Without a TTY, specify `--only`; `--list` and `--dry-run` make no changes. Original inputs and confirmations still apply. `chatup uuremote` installs a pinned official pkg on macOS 11+ after SHA-256, Apple signature and notarization checks, requiring `--sudo` for a fresh install. The vendor package launches its app, but no sign-in or permissions are automated. See [Full Selector](commands.en.md#all) and [UU Remote](commands.en.md#uuremote).

`chatup cc-switch` uses the official `4.0.59` MSI on Windows x64 and ARM64 and the `4.0.58` Universal DMG on macOS 12+ (Apple Silicon or Intel). Both support offline preview, check SHA-256 on download and reuse verified installations. You can select CC Switch in `chatup all`. It stays out of the `windows` and `macos` defaults. Installation leaves accounts and proxy settings unchanged. See the [CC Switch install contract](commands.en.md#cc-switch).

## Agent Toolchains

```text
chatup claude              # Configure Claude Code CLI and config files
chatup codex               # Configure Codex CLI and config files (uses CODEX_HOME when set)
chatup opencode            # Configure OpenCode CLI and config files
chatup hermes              # Install Hermes Agent and optional WebUI
chatup cc-connect          # Install CC Connect CLI and runtime dependencies
chatup lark-cli            # Configure official lark-cli with ChatEnv Feishu config
```

These commands prepare local CLIs and config files. Provider accounts, tokens, workflow permissions, and platform policies remain owned by the corresponding tool or ChatEnv.

## Workspace

```text
chatup workspace ~/Playground  # Initialize the ChatArch workspace
```

`workspace` creates and syncs directories and conventions. It does not replace project repo initialization, task PRDs, progress records, or review workflows. See [Workspace Scaffold](workspace.md).

## Out of Scope

- No system-level service orchestration; defaults do not write `/etc`, modify system NGINX, or create root-level services.
- No general-purpose package-management promise; ChatUp only collects common ChatArch setup flows.
- No secret, token, connection string, or Authorization header echo.
- No planned commands in the formal CLI tree; future capabilities belong in a roadmap or PRD until implemented.
