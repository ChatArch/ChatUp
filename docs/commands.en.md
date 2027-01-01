# Command Reference

This page lists the currently implemented first-level `chatup` commands. Runtime help from `chatup <command> --help` is authoritative.

## CLI Tree

Run `chatup setup` to prepare Python. Use `chatup linux`, `chatup workspace` and other installers directly at the same level.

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
|-- all                 # Select the complete host-supported command tree
|-- linux               # Select and install common Ubuntu or Debian packages with APT
|-- macos               # Select macOS apps, including optional OBS Studio and Apple Silicon Blender
|-- windows             # Install missing Windows tools with WinGet (x64 or ARM64)
|-- remotion            # Initialize a locked local video project
|-- chrome-for-testing # Manage Google Chrome for Testing browsers
|-- computer-use       # Preview Linux X11 Computer Use; --sudo applies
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
|-- glance      # Install a verified loopback ChatArch Glance runtime (do not start)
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
|-- chatgpt      # Install the new ChatGPT desktop app (includes Codex)
|-- codex       # Configure Codex CLI and config files (uses CODEX_HOME when set)
|-- cursor-agent # Configure Cursor Agent CLI auth and config files
|-- opencode    # Configure OpenCode CLI and config files
|-- hermes      # Install Hermes Agent and optional WebUI
`-- lark-cli    # Install, verify or configure lark-cli with ChatEnv
```

## Command Group Overview

<div class="grid cards" markdown>

- **Base Runtime**

    `doctor`, `setup`, `uv`, `linux`, `nodejs`, `docker`, `zsh`, `chrome-for-testing`, `chromedriver`, `playwright`, and `frp` prepare and check machine-level runtime basics.

- **Local Services**

    `gitea`, `glance`, `discourse`, `zulip`, `mysql`, `twikoo`, `nginx`, and `crs` prepare common ChatArch local services under `~/.chatarch/...` by default. Discourse/Zulip admin credentials come from ChatEnv profiles or env files.

- **Agent Toolchains**

    `claude`, `codex`, `cursor-agent`, `opencode`, `hermes`, `cc-connect`, and `lark-cli` configure model, agent, and Feishu/Lark tooling.

- **Workspace**

    `workspace` creates the ChatArch human-AI collaboration layout and project-record entry points.

</div>

## Windows Compatibility

- `chatup setup` and `chatup uv` use the official PowerShell installer on Windows and print the `Scripts/Activate.ps1` activation hint.
- `chatup nodejs` first reads `node`/`npm` from the current Windows PATH. If they are missing or too old, it downloads the official Node.js LTS portable ZIP, verifies it against the official `SHASUMS256.txt` SHA-256, and safely extracts it under `$CHATARCH_HOME/nodejs`. It does not write nvm shell init or alter system Node/PATH; npm children use the detected `node.exe` and `npm-cli.js` argv list, preserving paths with spaces, Unicode, and shell metacharacters. Global npm packages installed with the managed runtime stay in `$CHATARCH_HOME/nodejs/npm`. ChatUp adds the managed Node and npm directories to the current process and user PATH.
- `chatup docker` checks Docker Desktop's `docker`/`docker compose` on Windows and skips Unix group/systemd checks.
- `chatup mysql` selects the MySQL Windows ZIP asset, `.exe` binary names, and TCP client config; `gitea`/`mysql`/`twikoo`/`nginx` `--service` flows still require user-level systemd and fail clearly on Windows.
- `chatup cursor-agent --credential-store file-wrapper` writes `.cmd` wrappers on Windows; `chatup frp` supports Windows ZIP release assets; `zsh` and `crs` remain POSIX/Linux-only setup flows.

## Base Commands

| Command | Current capability |
|---|---|
| `chatup doctor` | Check that ChatUp is callable. |
| `chatup setup` | [Prepare Python](#setup) with an optional uv path and offline preview. |
| `chatup linux` | [Install common Ubuntu or Debian packages](#linux) by profile or individual selection. |
| `chatup windows` | [Install Windows tools with WinGet](#windows) or list and preview them offline. |
| `chatup uv` | Install `uv` and create the ChatArch Python runtime; `--activate / --no-activate` controls existing Bash/Zsh startup updates (enabled by default). See [Quick Start](quickstart.md). |
| `chatup nodejs` | Install default LTS Node.js with nvm on POSIX; on Windows reuse a suitable PATH runtime or bootstrap an official SHA-256-verified portable LTS ZIP under ChatArch home. |
| `chatup docker` | Check the Docker environment and show sudo guidance when needed. |
| `chatup zsh` | Configure zsh, oh-my-zsh, plugins, theme, and shell aliases. |
| `chatup chrome-for-testing` | Independently manage Google Chrome for Testing browsers and JSON/Python descriptors. |
| `chatup chromedriver` | Independently manage ChromeDriver WebDriver servers and match CFT/browser versions. |
| `chatup playwright` | Install an exact Playwright package plus its managed Chromium and return a reusable descriptor. |
| `chatup frp` | Install FRP Client/Server. |
| `chatup ffmpeg` | [Install standalone `ffmpeg` and `ffprobe`](#standalone-cli-tools) (Martin Riedl on macOS; BtbN on Linux/Windows). |
| `chatup git-lfs` | [Install official `git-lfs`](#standalone-cli-tools) without editing `~/.gitconfig`. |
| `chatup tmux` | [Install official `tmux/tmux-builds`](#standalone-cli-tools) (macOS/Linux only). |
| `chatup ripgrep` | [Install official `ripgrep` (`rg`)](#standalone-cli-tools). |
| `chatup aria2` | [Install `aria2c`](#standalone-cli-tools) (community static build, Linux/Windows x64 only). |
| `chatup pwgen` | [Build and install `pwgen` from official source](#standalone-cli-tools) (macOS/Linux only). |
| `chatup computer-use` | Plan same-user Linux X11 Computer Use; apply only with `--sudo`. |

## Standalone CLI Tools (No Homebrew) {#standalone-cli-tools}

```bash
chatup ffmpeg --dry-run
chatup git-lfs --dry-run
chatup tmux --dry-run
chatup ripgrep --dry-run
chatup aria2 --dry-run
chatup pwgen --dry-run
```

| Command | Source | Supported Platforms | Verification |
|---|---|---|---|
| `chatup ffmpeg` | macOS: Martin Riedl; Linux/Windows: `BtbN/FFmpeg-Builds` | macOS/Linux/Windows (`x64`/`arm64`) | `.sha256` / GitHub digest / `checksums.sha256` |
| `chatup git-lfs` | Official `git-lfs/git-lfs` releases | macOS/Linux/Windows (`x64`/`arm64`) | `sha256sums.asc` + GitHub digest |
| `chatup tmux` | Official `tmux/tmux-builds` releases | macOS/Linux (`x64`/`arm64`) | GitHub digest (`sha256`) |
| `chatup ripgrep` | Official `BurntSushi/ripgrep` releases | macOS/Linux/Windows (`x64`/`arm64`) | `.sha256` + GitHub digest |
| `chatup aria2` | `abcfy2/aria2-static-build` (community static build) | Linux (`x64`/`arm64`), Windows (`x64`) | GitHub digest (`sha256`) |
| `chatup pwgen` | Official SourceForge `pwgen-2.08.tar.gz` (compiled locally) | macOS/Linux (`x64`/`arm64`) | Pinned SHA-256 (`dab03dd3...`) |

- Default install dir: `~/.local/bin` on POSIX (`%LOCALAPPDATA%\chatup\bin` on Windows), overridable via `--install-dir`.
- All commands support offline `--dry-run` and `-f/--force`; `git-lfs`, `tmux`, `ripgrep`, and `aria2` also accept `--version`.
- Valid existing installations are reused; invalid targets fail closed unless `--force` is provided.
- `pwgen` compiles the pinned official `2.08` source tarball in a staging directory using a local C compiler (`cc`/`clang`/`gcc`) and `make`; since `pwgen 2.08` has no `--version` flag, verification smoke-tests random output without echoing the password. Windows fails closed and filters `pwgen` out of `chatup all`.
- `git-lfs` never edits `~/.gitconfig`; run `git lfs install` separately if you want global LFS filter hooks.
- Upstream `aria2/aria2` publishes no prebuilt macOS binaries, so `chatup aria2` fails closed on macOS and is filtered out of `chatup all`.

## Python environment {#setup}

```bash
chatup setup --dry-run
chatup setup
chatup setup --venv ~/.chatarch/venvs/example --python 3.12 --no-activate
chatup setup --uv-path uv --venv-path ~/.chatarch/venvs/example --python-version 3.12 --dry-run
```

`chatup setup` accepts the environment options from `chatuv setup` and shares the installer with `chatup uv`. By default it installs or reuses uv and prepares Python 3.12 with pip under `$CHATARCH_HOME/venv` (default `~/.chatarch/venv`).

- Set the directory with `--venv` or `--venv-path` and the Python version with `--python` or `--python-version` (for example, `3.12` or `3.12.13`). A program specified with `--uv-path` must be executable, even in preview mode.
- `--dry-run` prints the plan without running commands or writing files. A matching environment is reused. For a version mismatch, select another directory or deactivate the environment and use `-f` / `--force` to recreate it. This clears installed packages from the target environment.
- On Windows, when `UV_PYTHON_PREFERENCE` is `system` or `only-system`, or when `UV_PYTHON_DOWNLOADS=never`, `setup` and `uv` skip the explicit `uv python install` step and let `uv venv` select the interpreter according to your settings.
- By default ChatUp updates the activation block in existing Bash and Zsh startup files. Use `--no-activate` or `--no-shell-activate` to skip the update. Windows skips this step. See [Quick Start](quickstart.md).

## Common packages on Ubuntu and Debian {#linux}

```bash
chatup linux --list
chatup linux --profile quicksetup --dry-run
chatup linux --sudo -i
chatup linux --app git --package jq --sudo --yes -I
```

`--list` shows the catalog and current selections. `--dry-run` previews installation commands. Both work on any platform and show the Ubuntu catalog on other systems. Installation requires Ubuntu or Debian and uses the configured APT sources.

| Selection | Preselected packages |
| --- | --- |
| `--profile common` (default) | 27 packages including Git, Vim, tmux, compilers, document converters and disk tools. |
| `--profile quicksetup` | 30 packages including `nginx`, `openssh-server` and `network-manager`. These three can start services or change networking. |
| `--app NAME` or `--package NAME` | Select individual catalog entries. Repeat either flag to replace the profile with your own selection. |

The catalog comes from the [basic APT script in RexWzh/QuickSetup-Ubuntu](https://github.com/RexWzh/QuickSetup-Ubuntu/blob/f8273600afb29c1ecd54166c00478c85d5d5ec2b/scripts/apts/basic.sh). Ubuntu uses `openjdk-11-jdk`, Debian uses `default-jdk`. ChatUp skips remote scripts, third-party desktop downloads and the separate Conda, Docker and Node.js installers.

Use `-i` in a terminal for a checklist. Press Space to toggle packages and Enter to review and confirm. An empty selection exits without changes. `-I` disables prompts. Non-interactive installs require `-y` / `--yes`. Non-root users also need `--sudo` to install missing packages.

ChatUp checks installed packages with `dpkg-query`. If all selected packages are present, it skips APT. Otherwise, it runs `apt-get update`, installs missing packages and checks the result. Use `--no-update` to skip refreshing the package index if it is already up to date.

Installing disk tools such as `smartmontools` and `lvm2` may enable system monitoring services.

## Linux Computer Use {#computer-use}

`chatup computer-use` returns a JSON plan by default; `--sudo --dry-run` also stays read-only. Only `--sudo` installs the managed driver/needed OS packages and generates side entrypoints. Pass `--display` with `--xauthority` to attach to a selected same-user X11 desktop, or use `--state` to select its metadata. The effective ChatEnv/`CHATARCH_HOME` is the default. The current installer supports Debian/Ubuntu Linux x86_64 X11 only. See [Computer Use](computer-use.md) for lifecycle, security, and Agent routing limits.

## Agents and Toolchains

| Command | Current capability |
|---|---|
| `chatup t3code` | Install [T3 Code](#t3code) Desktop or the t3 CLI. |
| `chatup gemini cli` | Install and verify official `@google/gemini-cli`; see [Gemini](#gemini) for Desktop. |
| `chatup antigravity cli` | Install and verify the official Antigravity CLI; see [Antigravity](#antigravity) for Desktop. |
| `chatup claude` | Configure Claude Code CLI and config files. |
| `chatup codex` | Configure Codex CLI and config files, using `CODEX_HOME` when it is set. |
| `chatup cursor-agent` | Install/verify Cursor Agent CLI and safely copy `auth.json`, `cli-config.json`, and `agent-cli-state.json`. |
| `chatup opencode` | Configure OpenCode CLI and config files. |
| `chatup hermes` | Install Hermes Agent and optional Hermes WebUI; fall back to `gpt-5.6-terra` only when no model is configured. Explicit models, profiles, existing config and environment values retain precedence. |
| `chatup cc-connect` | Install the CC Connect CLI and runtime dependencies. |
| `chatup lark-cli` | Install or verify the official lark-cli, or configure it with ChatEnv Feishu/Lark settings. |

### Checking agent tools on Windows

Windows accepts mixed case for top-level commands and command paths passed to `all --only`. Flags remain case-sensitive. Use `-i` to force prompts and `-I` to disable them.

```powershell
chatup LARK-CLI --dry-run -I
chatup LARK-CLI --install-only -I
```

- `lark-cli --dry-run` previews the steps offline without loading credentials or running tools. `--install-only` installs or verifies the CLI. It checks `lark-cli.exe` on PATH first and uses Node.js and npm only if the executable is absent. If the active local or agent workspace already has a `config.json`, ChatUp preserves its binding and only installs or verifies the CLI unless you provide configuration arguments or `-i`.
- With explicit `--install-only`, `claude`, `codex` and `opencode` skip loading account settings and ChatEnv credentials. Add `-I` to check an existing launcher on PATH with `--version`. A working launcher skips npm, and a failed check stops setup. Adding `--plugin` to `opencode` still reads the OpenCode configuration file and updates its plugin list.
- `cursor-agent --install-only` runs `--version` by default and reports a failed check. Use `--no-verify` to skip verification. `hermes --install-only` looks for a launcher on PATH or under the Hermes home’s `bin` directory. An empty directory does not count as an installation.

## Full Command Selector {#all}

```bash
chatup all
chatup all --list
chatup all --only setup --only uv --dry-run -I
chatup all --only uv --only chrome --dry-run -I
chatup all --only 'chrome-for-testing install' -i
```

`chatup all` reads the registered Click command tree and filters by OS, architecture and the original command's read-only platform selectors on macOS, Windows and Linux. It offers runtimes, desktops, Agent/account tools, services, workspace setup and browser-management leaves such as `chrome-for-testing install`. Only `all` itself and non-actionable group headings are omitted. `--list` shows every supported action without a TTY or writes. Checkboxes start unselected: Space toggles, Enter runs, Ctrl-C cancels. Without a TTY, repeat `--only 'COMMAND PATH'` explicitly. Unsupported/unknown paths fail before changes. `--dry-run` shows the selected paths and the default WinGet commands for `windows` without invoking any installers.

Selected actions run through their original CLI contracts. Missing inputs use the original terminal prompts or fail without a TTY. Management leaves such as `remove`/`gc` are listed, but `all --yes` does not approve deletion; use the direct command for an exact version or mandatory confirmation. Selecting both `setup` and `uv` prepares the environment once. Only Ubuntu and Debian offer `linux`, which receives both `--sudo` and `--yes` when selected. Chrome, UU Remote, Docker and Linux Computer Use also receive `--sudo`. Chrome, Snipaste, ChatGPT and `t3code desktop` also receive `--yes`. On non-Linux hosts, NGINX/MySQL/Twikoo setup skips user-level systemd services while retaining supported runtime/config steps. Selecting `macos` retains that command's own multi-app defaults. Errors are reported per item, subsequent items continue and the batch exits nonzero on partial failure; explicit cancellation stops the batch. Nothing is installed by default, and no login or secret entry is automated.

## Windows tools {#windows}

```powershell
chatup windows --list
chatup windows --app git --package vscode --dry-run -I
chatup windows -i
chatup windows --app git --app vscode --yes -I
```

`--list` shows selections and WinGet IDs. `--dry-run` shows the commands that would run for missing tools. Both work offline on any platform without starting WinGet. Installation requires Windows x64 or ARM64 and [WinGet](https://aka.ms/getwinget).

- The default selection is `git`, `7zip` and `terminal`. Also available are `vscode`, `ripgrep`, `powershell`, `everything`, `powertoys` and `notepad++`. Repeat `--app` or its alias `--package` to replace the defaults. Each selected tool is processed once.
- Use `-i` for a checklist in a terminal. Clearing the selection exits without changes. Non-interactive installs require `--yes` (`-y`) to confirm installation and accept source and package agreements.
- ChatUp checks exact IDs in the `winget` source, skips installed tools and verifies each new installation with a second lookup. Existing tools are never upgraded.

On supported Windows hosts, `chatup all --only windows --dry-run -I` previews the WinGet commands for the three defaults. `all` forwards `--yes` to the selected `windows` action and omits `--sudo`. For a custom selection, use `chatup windows --app NAME` directly.

## macOS Apps {#macos}

`chatup macos` is macOS-only. Apple Silicon defaults to Snipaste, iTerm2, Google Chrome and Blender; Intel defaults to the first three. OBS Studio is optional on macOS 13+.

```bash
chatup macos
chatup macos --app snipaste
chatup macos --app iterm --app chrome
chatup macos --app blender
chatup macos -I
chatup macos --dry-run
chatup macos -i --dry-run
```

| Option / context | Behavior |
| --- | --- |
| Terminal without `--app` | Show all supported apps checked; Space toggles, Enter confirms, Ctrl-C cancels. Deselecting everything exits successfully without installation. |
| `--app snipaste\|iterm\|chrome\|blender\|obs` | Install only the named apps; repeat to select several. Duplicates are removed and no prompt appears by default. Blender requires Apple Silicon. OBS Studio is optional. |
| `-i` | Force the menu, using explicit `--app` values as preselection; fail before installation if no terminal is available. |
| `-I`, no terminal, or `CHATARCH_AUTO_PROMPT=0` | Skip prompts and install explicit selections, or every app supported on the current architecture. |
| `--dry-run` | Skip automatic prompting and preview selected sources/paths. Add `-i` to choose first. No network, installer execution, or directory writes. |
| `--log-level DEBUG\|INFO\|WARNING\|ERROR` | Set installer logging; defaults to `INFO`. |

Snipaste uses the [macOS DMG download](https://dl.snipaste.com/mac) linked by its [official website](https://www.snipaste.com/). Apps share the [native macOS install flow](#chrome-iterm), without Homebrew: verify bundle identity and official publisher signature, then install to `/Applications`, falling back to `~/Applications` if needed. Existing apps are verified and reused, without automatic upgrades or launch. Users grant Snipaste's screen-capture permissions through macOS when first needed.

Blender uses the pinned [official 5.2.2 LTS Apple Silicon DMG](https://download.blender.org/release/Blender5.2/blender-5.2.2-macos-arm64.dmg), checked against its [official SHA-256](https://download.blender.org/release/Blender5.2/blender-5.2.2.sha256) before mounting, followed by version, publisher signature and Gatekeeper notarization checks. Existing Blender installations are verified and preserved, without overwrites or downgrades. Explicit Blender selection on Intel fails before installing any selected app; Intel installation is not implemented in this release.

OBS Studio uses the [official 33.1.0 macOS DMGs](https://github.com/obsproject/obs-studio/releases/tag/33.1.0), with SHA-256 `c881f919b9f5e44f5021828828f519ee7d08f4a1b3bf86a42c5495f306aa33a2` for Apple Silicon and `44f0ffbff2dab3c8f77360498943d6fcb7c608a9f501298dc10e55727794dfa3` for Intel. ChatUp then checks `com.obsproject.obs-studio`, version, executable, Wizards of OBS LLC Team ID `2MMRE5MTB8` and Gatekeeper notarization. Existing OBS Studio installations are verified and preserved, without automatic upgrades or launch.

Apps install sequentially in selection order. An error stops subsequent installations; earlier successes remain and are reused on the next run. Other operating systems fail before installation, even when only Chrome is selected.

## OBS Studio {#obs}

```bash
chatup macos --app obs --dry-run -I
chatup macos --app obs -I
```

OBS Studio is supported on macOS 13 and later. ChatUp selects the [official OBS Studio 33.1.0 DMG](https://github.com/obsproject/obs-studio/releases/tag/33.1.0) for Apple Silicon or Intel, verifies the architecture-specific SHA-256, bundle ID `com.obsproject.obs-studio`, version, executable, Wizards of OBS LLC Team ID `2MMRE5MTB8` and Apple notarization. The installer uses native macOS tools without Homebrew or sudo.

ChatUp installs `OBS.app` in `/Applications`, falling back to `~/Applications` if needed. Valid existing installations are verified and reused. Invalid apps are preserved and rejected. The command does not upgrade, launch or grant screen-recording, camera or microphone permissions.

## Remotion Video Projects {#remotion}

`chatup remotion PROJECT_DIR` creates a Remotion 4.0.530 / React 19.1.0 project with a complete npm lockfile and a renderable 3-second 720p example. Existing Node.js >=18.12 and npm >=9 are checked before installation; the system runtime is not replaced.

```bash
chatup remotion ./my-video --dry-run -I
chatup remotion ./my-video -I
chatup remotion ./my-video -I  # Verify the existing project and preserve source edits
chatup remotion ./my-video --browser-executable /path/to/chrome -I
cd my-video
npm run studio
npm run render -- --browser-executable='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
```

Without a directory, a terminal prompt suggests `remotion-video` under the current directory. An explicit directory skips automatic prompting. `-i` forces the prompt; `-I` disables it. Missing input fails without a terminal or when `CHATARCH_AUTO_PROMPT=0`. `--dry-run` only previews: no Node/npm execution, network requests or directory creation. `--log-level` accepts `DEBUG|INFO|WARNING|ERROR`, defaulting to `INFO`.

New projects are staged beside the target. ChatUp runs `npm ci --ignore-scripts --include=optional --no-audit --no-fund`, verifies the four direct dependency versions and then renames the project into place. Dependencies stay local and their lifecycle scripts do not run. Failures clean staging. Existing unrelated directories, files and symlink targets are rejected. The `.chatup-remotion.json` marker identifies managed projects; repeated runs verify them without reinstalling dependencies or replacing source edits. Missing or changed dependencies cause an error for the user to repair inside the project, never an automatic overwrite.

Initialization detects local Chrome/Chromium or accepts `--browser-executable PATH`, then prints the corresponding render command. It does not start Studio or download browsers. A missing browser does not prevent project creation; the output recommends `chatup chrome` before rendering. Running Remotion render without an explicit browser can trigger Remotion's own browser download. On supported Macs, `chatup macos --app chrome --app blender` prepares desktop tools; Remotion belongs in its own project directory.

Real installation and MP4 rendering were verified on Apple Silicon macOS with Node 24.21.0 and npm 11.19.0. Other systems use the same Node/npm project flow, but native installation and rendering have not been exercised on every platform.

## Chrome, Snipaste, and iTerm2 {#chrome-iterm}

`chatup chrome` installs regular Google Chrome. `chatup snipaste` installs Snipaste on macOS or Windows. `chatup iterm` installs iTerm2 on macOS only.

| Platform | Chrome installation | Snipaste | iTerm2 |
| --- | --- | --- | --- |
| macOS Intel / Apple Silicon | Google's official universal stable DMG, no Homebrew needed | Official DMG | Official stable ZIP |
| Windows | Exact WinGet package `Google.Chrome.EXE`, silent current-user installation | Exact WinGet package `liule.Snipaste`, silent installation | Unsupported, exits with an error |
| Linux x86_64 | Official stable DEB (apt-get) or RPM (dnf/yum/zypper) | Unsupported, exits with an error | Unsupported, exits with an error |
| Linux ARM / other systems | Explicit unsupported-platform error | Unsupported, exits with an error | Unsupported |

```bash
chatup chrome
chatup snipaste
chatup iterm
chatup chrome --dry-run
chatup snipaste --dry-run
chatup iterm --dry-run
chatup chrome --sudo --yes   # Linux: allow sudo and package confirmation
chatup chrome --yes          # Windows: accept source and package agreements
chatup snipaste --yes        # Windows: accept source and package agreements
```

All three commands accept `--log-level DEBUG|INFO|WARNING|ERROR`. There are no required inputs or input prompts. `--dry-run` only reads local platform/paths and prints the plan, without network requests, installer processes or directory writes.

macOS reuses existing apps in `/Applications` or `~/Applications`. New apps go to writable `/Applications`, falling back to `~/Applications`. Downloads are checked for bundle ID, version, executable and minimum macOS version, then copied into staging without resource forks or extended attributes, retaining quarantine information. The staged copy must pass strict, deep official Developer ID signature verification before being renamed into place. This handles Finder metadata shipped in the official Chrome DMG without changing the read-only image or weakening signature checks. Invalid existing apps cause an error and are not overwritten. Commands do not upgrade, launch, log in, or change browser/terminal defaults. Temporary downloads use `~/.chatarch/cache/desktop` (respecting `CHATARCH_HOME`); staging is cleaned and DMGs detached afterward.

Linux needs a supported package manager. Non-root users must explicitly pass `--sudo`; otherwise installation stops with instructions. Root may install directly. The package manager resolves dependencies/system requirements, and `google-chrome --version` verifies the result. Windows installation requires [WinGet](https://aka.ms/getwinget); exact `Google.Chrome.EXE` or `liule.Snipaste` package records are checked before and after installation, without upgrading existing apps. Chrome uses a versioned official EXE with WinGet hash verification intact, avoiding drift between a floating MSI URL and its manifest. Its installed `chrome.exe` must also have a valid Google LLC signature, expected product identity and version. Valid existing user/machine Chrome installations in standard directories are reused without reinstallation; invalid executables or records without executables are errors.

Desktop installers do not write CFT/ChromeDriver/Playwright metadata, browser profiles or cookies. Automation artifacts retain their independent backends.

Sources: [Google Chrome](https://www.google.com/chrome/), [Snipaste](https://www.snipaste.com/), [iTerm2 downloads](https://iterm2.com/downloads.html).

## WeType {#wetype}

```bash
chatup wetype --dry-run
chatup wetype
```

`chatup wetype` supports Intel and Apple Silicon macOS. It uses the official universal 3.0.0 (build 670) ZIP advertised by the [WeType website](https://z.weixin.qq.com/) through its [InstallInfo manifest](https://download.weread.qq.com/app/wxkb/mac/3.0.0/install_info_3.0.0_670.json), without Homebrew. Options are `--dry-run` and `--log-level DEBUG|INFO|WARNING|ERROR`. A dry run performs no network requests, subprocesses or filesystem writes.

Existing `/Library/Input Methods/WeType.app` or `~/Library/Input Methods/WeType.app` bundles are verified and reused, including newer versions. Fresh installs use the writable system Input Methods directory or fall back to the user's directory, without sudo. Before staged copying and atomic placement, verify bundle ID `com.tencent.inputmethod.wetype`, version, executable, minimum macOS, Tencent Developer ID Team `88L2Q4487U`, and Gatekeeper notarization. Invalid existing bundles are never overwritten. Temporary downloads follow `CHATARCH_HOME` and are cleaned after success or failure.

Add WeType under System Settings > Keyboard > Text Input > Edit > + (Chinese, Simplified); log out and back in if it is not listed. Default voice shortcuts: hold `Fn` to talk and release to finish, or `Fn + Space` for continuous input and any key to finish. Customize shortcuts in WeType Settings > Voice Input and allow microphone access when prompted on first use. The command prints these instructions without launching the app, selecting an input source, granting permissions or changing shortcuts. It does not change the `chatup macos` default apps. Windows and Linux currently return explicit unsupported-platform errors.

## Doubao Desktop App {#doubao}

```bash
chatup doubao --dry-run
chatup doubao
```

`chatup doubao` supports Apple Silicon and Intel Macs running macOS 12+. It uses official 2.34.6 DMGs advertised by the [Doubao website](https://www.doubao.com/download) through its [update settings API](https://www.doubao.com/service/settings/v3/?device_platform=web&brand=doubao&aid=582465). The release is pinned: `arm64` / `aarch64` use the Arm64 package and `x86_64` / `amd64` use X64, without Homebrew. Options are `--dry-run` and `--log-level DEBUG|INFO|WARNING|ERROR`. A dry run only reads local platform and paths, without network requests, subprocesses or directory writes. Unsupported systems, architectures or macOS versions fail before downloading.

Existing `/Applications/Doubao.app` and `~/Applications/Doubao.app` bundles are verified and reused, including newer versions. Invalid apps and broken symlinks cause errors and are never overwritten; an invalid system app is not bypassed by installing a user copy. Fresh installs use writable `/Applications`, falling back to `~/Applications` without sudo. Bundle ID `com.bot.pc.doubao`, version, executable, minimum macOS, Developer ID Team `96L78H6LMH`, and Gatekeeper notarization are verified before staged copying and atomic placement, followed by installed-bundle readback. Download or verification failures exit nonzero, preserve existing apps, clean staging and detach the DMG. A still-mounted image retains its cache with a warning showing the path instead of recursively removing mounted contents.

Temporary downloads use `~/.chatarch/cache/desktop` (respecting `CHATARCH_HOME`); native application data remains app-owned. The command does not upgrade, launch, log in, grant permissions, enable startup items or add Doubao to `chatup macos` defaults.

## UU Remote {#uuremote}

```bash
chatup uuremote --dry-run
chatup uuremote --sudo
```

On macOS 11+ Apple Silicon/Intel, download the pinned 4.46.0 pkg from the [UU website](https://uuyc.163.com/) through its [official release API](https://api.nrd.nie.163.com/api/v1/release/dl/4?channel=gwqd). Fresh installation requires explicit `--sudo` (or root): the vendor package writes `/Applications/UURemote.app`, system LaunchAgent/Daemon and a CLI link, and launches the app. A user-only application folder is not equivalent. The installer verifies the SHA-256, Apple Developer ID Installer Team `PU9BNSBJW7` and notarization before invoking the system installer, then verifies the app signature/version and Gatekeeper result. Existing valid apps are reused; orphan receipts/legacy components block destructive replacement. If the vendor updates the official download, the pinned checksum fails closed until ChatUp is updated. Signing in, granting Accessibility/Screen Recording and enabling remote control require user action.

## CC Switch {#cc-switch}

```bash
chatup cc-switch --dry-run
chatup cc-switch
chatup all --only cc-switch --dry-run -I
```

Use `chatup cc-switch --dry-run` to preview the plan offline without downloading files, starting subprocesses or writing to disk. Set verbosity with `--log-level DEBUG|INFO|WARNING|ERROR`. Linux, unsupported CPU architectures and macOS versions below 12.0 fail before downloading.

**Windows x64 and ARM64**

`chatup all --only CC-SWITCH --dry-run -I` shows the same offline plan, including the existing version and path if found, the MSI URL for the host architecture, the pinned SHA-256 digest and the install command.

ChatUp checks the current user's installation directory recorded under `HKCU\Software\ccswitch\CC Switch`, then `%LOCALAPPDATA%\Programs\CC Switch`, `%LOCALAPPDATA%\CC Switch` and common Program Files locations. It reads the product name, company name and version from `cc-switch.exe` without running it. A valid installation is reused at its existing version. An incomplete or unverifiable installation stops the command and leaves existing files intact.

Only a missing installation requires the [official 4.0.59 MSI](https://github.com/farion1231/cc-switch/releases/tag/v4.0.59). The x64 package is `CC-Switch-v4.0.59-Windows.msi` and the ARM64 package is `CC-Switch-v4.0.59-Windows-arm64.msi`. ChatUp verifies SHA-256, checks that the application is still absent, runs `msiexec.exe /i <MSI> /qn /norestart` and then verifies the installed executable and version. Exit code `3010` triggers a restart reminder. ChatUp never restarts Windows.

**macOS 12+**

Apple Silicon and Intel Macs use the [official 4.0.58 Universal DMG](https://github.com/farion1231/cc-switch/releases/tag/v4.0.58) (`CC-Switch-v4.0.58-macOS.dmg`) without Homebrew.

Existing `/Applications/CC Switch.app` and `~/Applications/CC Switch.app` bundles are verified and reused, including newer versions; invalid apps and broken symlinks fail closed without overwriting. Fresh installs target writable `/Applications`, falling back to `~/Applications` without `sudo`. Downloads are verified against the pinned SHA-256 (`7675b661c2d4d519ae762e3b070e3dedb71b367172eb8d2b571365ff42b4b536`), bundle ID `com.ccswitch.desktop`, version `4.0.58`, executable, Developer ID Team `R8UR22V2F9` signature and Apple notarization (Gatekeeper) before staged copying, atomic placement and installed-bundle readback. Failures exit nonzero, preserve existing apps, clean staging and detach the DMG.

**Both platforms**

ChatUp does not launch CC Switch, sign in or change provider, proxy or failover settings. CC Switch is excluded from the `chatup windows` and `chatup macos` defaults.

The same preview is available in Python.

```python
from chatup.setup.desktop import plan_desktop_install, setup_desktop_app

plan = plan_desktop_install("cc-switch")
result = setup_desktop_app("cc-switch", dry_run=True)
# To install, call setup_desktop_app("cc-switch")
```

Plans include `app`, `platform`, `url`, `path` and verification requirements. Install results add `status` (`planned` / `already_installed` / `installed`) and `verified`, with `version` and `binary` after successful verification. Failures raise `RuntimeError` and produce a nonzero CLI exit.

## T3 Code {#t3code}

```sh
chatup t3code --dry-run
chatup t3code
chatup t3code desktop --dry-run
chatup t3code cli --dry-run
chatup all --only 't3code desktop' --dry-run -I
```

Run `chatup t3code` to install Desktop on macOS and Windows or the standalone CLI on Linux. Use `--dry-run` before or after a subcommand for an offline preview. Run `chatup all --list` to see which actions are available.

- **macOS 13+**. Desktop uses the [0.1.16 release](https://github.com/pingdotgg/t3code/releases/tag/v0.1.16) for Apple Silicon or Intel. ChatUp checks SHA-256 before mounting, then verifies the bundle ID `com.t3tools.t3code`, version, executable, T3 Tools signature (`ARK85ZXQ4Z`) and notarization. It places `T3 Code (Beta).app` in `/Applications` or falls back to `~/Applications`.
- **Windows x64 and ARM64**. Desktop uses the exact WinGet package `T3Tools.T3Code`. Pass `--yes` only if you accept the package and source agreements.
- **CLI**. On Apple Silicon and Linux x64/arm64, `chatup t3code cli` uses the official 0.1.16 installer and verifies `~/.local/bin/t3 --version`. On Intel Macs, use Desktop to get the bundled CLI.

Open Desktop once to set up `t3`, then run `t3 app .` in a project directory. The installer reuses valid installations, preserves invalid targets and leaves sign-in and server startup to you. See the [official setup guide](https://t3.codes/docs/install).

## Gemini CLI and Desktop {#gemini}

```bash
chatup gemini cli --dry-run
chatup gemini cli
chatup gemini desktop --dry-run
chatup gemini desktop
chatup all --only 'gemini cli' --only 'gemini desktop' --dry-run -I
```

`chatup gemini cli` installs Google's official npm package `@google/gemini-cli`, providing the `gemini` command on macOS, Linux and Windows with Node.js 20+. It uses ChatUp's shared Node/npm helpers: POSIX hosts without a suitable runtime receive `chatup nodejs` guidance; Windows can bootstrap the official portable Node under ChatArch home using the existing runtime rules. It installs the current stable package with `npm install -g @google/gemini-cli` and requires a successful `gemini --version` readback. A valid existing Gemini CLI is verified and reused without a forced upgrade. No authentication or model settings are written; complete sign-in manually on first use.

Existing `gemini` launchers must also resolve to the official `@google/gemini-cli` package, including alternate npm or Homebrew prefixes. Unrecognized same-name wrappers are preserved and rejected. Success requires a callable `gemini` launcher on the selected Node runtime PATH. An installed package with a missing or unreachable launcher is preserved with repair guidance; repair a missing launcher with the suggested `npm install -g @google/gemini-cli`, or add its bin directory to PATH, then retry.

`chatup gemini desktop` installs the native `Gemini.app` through the stable `https://gemini.google/download/mac/` endpoint advertised by [Google's Desktop page](https://gemini.google/desktop/). It supports Apple Silicon (`arm64` / `aarch64`) macOS 15+. This stable endpoint follows Google's current app version rather than a ChatUp-pinned version. Intel Mac, Linux and Windows installation is not automated here; Windows users can use the [official downloads](https://gemini.google/desktop/). Unsupported hosts, architectures and older macOS fail before downloading. Desktop accepts `--log-level DEBUG|INFO|WARNING|ERROR`.

Desktop prefers writable `/Applications/Gemini.app`, falling back to `~/Applications/Gemini.app`, without Homebrew. Verify bundle ID `com.google.GeminiMacOS`, executable, version, minimum macOS, Google Developer ID Team `EQHXZ8M8AV`, strict signature and Gatekeeper notarization. Verify staging before atomic placement and read back the installed bundle. Valid existing apps, including newer versions, are reused; invalid apps and broken symlinks are preserved and rejected. Temporary downloads use `~/.chatarch/cache/desktop`, respecting `CHATARCH_HOME`, and are cleaned with the mounted DMG; still-mounted images retain their cache. The installer does not launch, sign in, grant permissions, add startup items or include Gemini in `chatup macos` defaults.

Both leaves offer offline `--dry-run` without downloads, processes or installation-cache writes. `chatup all` lists `gemini cli` and `gemini desktop` separately according to host support. Gemini app / `@google/gemini-cli` (`gemini`) and [Antigravity App / `agy`](#antigravity) are separate products with independent installation and configuration; these commands do not share or migrate their authentication, runtime or settings.

Sources: [Gemini Desktop](https://gemini.google/desktop/), [official Gemini CLI installation](https://geminicli.com/docs/get-started/installation/).

## Antigravity CLI and Desktop {#antigravity}

```bash
chatup antigravity cli --dry-run
chatup antigravity cli
chatup antigravity cli --install-dir "$HOME/tools/bin"
chatup antigravity desktop --dry-run
chatup antigravity desktop
chatup all --only 'antigravity cli' --only 'antigravity desktop' --dry-run -I
```

`chatup antigravity cli` installs Google's official Antigravity terminal client (`agy`) on macOS, Linux and Windows x64/arm64. It downloads and runs `https://antigravity.google/cli/install.sh` with Bash on macOS/Linux, or `https://antigravity.google/cli/install.ps1` with PowerShell on Windows. The default binary is `~/.local/bin/agy`, or `%LOCALAPPDATA%\agy\bin\agy.exe` on Windows; `--install-dir PATH` selects another directory. Temporary bootstrappers use `cache/antigravity/install-*/` under the effective ChatArch home and are cleaned after execution. Google's installer selects the current release, verifies the manifest SHA512 and configures the user's shell/PATH. The official CLI owns its own cache and update behavior. Existing target binaries are verified with `--version` and reused; invalid targets fail without replacement. A successful version readback is required after installation. Complete account sign-in and first-run interaction manually.

`chatup antigravity desktop` installs **Antigravity App**, using pinned 2.36.0 DMGs advertised by the [official download page](https://antigravity.google/download), rather than the separate Antigravity IDE. It supports macOS 13+: `arm64` / `aarch64` select `darwin-arm`, and `x86_64` / `amd64` select `darwin-x64`, from `https://storage.googleapis.com/antigravity-public/antigravity-hub/2.36.0-5596661662220288/<platform>/Antigravity.dmg`. For Windows/Linux Desktop use Google's downloads; this command rejects unsupported hosts, architectures and macOS versions before downloading. Desktop accepts `--log-level DEBUG|INFO|WARNING|ERROR`.

Desktop prefers writable `/Applications/Antigravity.app`, falling back to `~/Applications/Antigravity.app`, without Homebrew. Verify bundle ID `com.google.antigravity`, version, executable, minimum macOS, Google Developer ID Team `EQHXZ8M8AV`, strict signature and Gatekeeper notarization. Verify a staged copy before atomic placement and read back the installed bundle. Valid existing apps, including newer versions, are reused; invalid bundles and broken symlinks are preserved and rejected. Temporary downloads use `~/.chatarch/cache/desktop` (respecting `CHATARCH_HOME`) and are cleaned with the mounted DMG. Failures exit nonzero without overwriting existing apps; still-mounted images retain their cache. The installer does not launch, sign in, grant permissions, change startup items or add Antigravity to `chatup macos` defaults.

Both leaves offer an offline `--dry-run` with no downloads, processes or installation-cache writes. `chatup all` exposes `antigravity cli` and `antigravity desktop` separately according to host support. CLI uses the current official release; Desktop uses the pinned download. These commands reuse existing installations rather than force upgrades.

Under the same local OS user, Antigravity App and `agy` use unified sign-in; the CLI can reuse a valid session through the native secure keyring. This is Antigravity behavior and does not imply shared authentication with Gemini app / `gemini`. See [official authentication](https://antigravity.google/docs/install/).

Sources: [official installation guide](https://antigravity.google/docs/getting-started?tab=cli), [official downloads](https://antigravity.google/download).

## ChatGPT Desktop App {#chatgpt-desktop}

`chatup chatgpt` installs the official new ChatGPT desktop app, including Codex. It is separate from `chatup codex` (the Codex CLI), and does not install ChatGPT Classic or the deprecated `codex-app` cask.

| Platform | Install source | Prerequisites |
| --- | --- | --- |
| macOS | Official OpenAI DMG used by `codex app`, selected for Apple Silicon or Intel | macOS 13+; no Homebrew or sudo |
| Windows | `winget install --id 9PLM9XGG6VKS --exact --source msstore` | WinGet on PATH and Microsoft Store access |
| Linux | [Official Linux preview instructions](https://learn.chatgpt.com/docs/linux/linux-app) | Not automated by ChatUp; no sudo, repository configuration or full-system upgrade |

```bash
chatup chatgpt --dry-run  # Show the download/path or Store command; no network/download
chatup chatgpt            # Install the desktop app
chatup chatgpt --yes      # Windows: explicitly accept Store source/package agreements
```

On macOS, Apple Silicon uses `https://persistent.oaistatic.com/codex-app-prod/Codex.dmg`; Intel uses `https://persistent.oaistatic.com/codex-app-prod/Codex-latest-x64.dmg`. Download and stage the official `ChatGPT.app`, exclude resource forks/Finder metadata while retaining quarantine, then verify bundle ID `com.openai.codex`, executable, version, minimum macOS, OpenAI Developer ID Team `2DC432GLL2`, strict deep signature and Gatekeeper notarization before placement. Prefer writable `/Applications`, falling back to `~/Applications`. Verify and reuse valid existing apps, including manually installed apps and newer versions. Invalid or Classic bundles are preserved and rejected. Temporary downloads use `~/.chatarch/cache/desktop`, respecting `CHATARCH_HOME`, and are cleaned with the mounted DMG after success or failure.

Windows installation is non-interactive. Use `--yes` when first-time Store agreements need acceptance; this flag does not change macOS behavior. Missing WinGet produces installation guidance. Registered Store installations are skipped, not upgraded (`--no-upgrade`).

Success means the package manager installation record was read back, not that the app was launched or authenticated. Homebrew/Microsoft Store and the official app own application paths, caches and runtime data using native layouts (typically `/Applications/ChatGPT.app` on macOS), rather than ChatArch service directories. ChatUp does not write desktop login state or change Codex CLI configuration. Open ChatGPT and sign in manually after installation.

Call the Python API without shelling out to the CLI:

```python
from chatup.setup.chatgpt import plan_chatgpt_install, setup_chatgpt

plan = plan_chatgpt_install()  # Pure plan; no package manager required
result = setup_chatgpt(dry_run=True)
# Actual installation: setup_chatgpt(yes=True)
```

Results include `app`, `platform`, `manager`, `status` (`planned` / `already_installed` / `installed`) and `verified`. macOS plans add `url`, `path`, bundle/publisher requirements and `method="macos"`; verified installs add `version` and `binary`. Windows plans retain `package`, `command` and `verify_command`. Failures/timeouts raise `RuntimeError` and produce a nonzero CLI exit. Check Store state before retrying a Windows timeout.

Sources: [OpenAI downloads](https://chatgpt.com/download/), [native Codex app installer](https://github.com/openai/codex/blob/main/codex-rs/cli/src/desktop_app/mac.rs), [official Windows instructions](https://learn.chatgpt.com/docs/windows/windows-app).

## Codex Command Contract

`chatup codex` configures the OpenAI Codex CLI (by default `~/.codex/config.toml` and `~/.codex/auth.json`; use the native `CODEX_HOME` override when it is set):

The fallback model is `gpt-5.6-terra` (GPT-5.6 Terra), used only when no model is configured. An explicit `--model`, the selected OpenAI profile, and (when no profile is selected) existing Codex config, process environment and the active profile retain their existing precedence. User-configured models are not forcibly replaced by the fallback.

- `-e, --env VALUE` is the credential source: a file path is read as an env file; otherwise `VALUE` is treated as a ChatEnv `OpenAI` profile name.
- When `-e PROFILE` selects a ChatEnv profile, ChatUp reads only that explicit profile. It does not backfill missing secrets from the active profile, an existing Codex config, or process environment variables. Profile files are loaded without interpolation; unresolved `${...}` references fail instead of falling back to the process environment.
- ChatEnv profile names cannot contain path separators, `.` or `..`; pass an existing file path when file-based config is intended.
- If the selected profile lacks `OPENAI_API_KEY`, non-interactive setup fails instead of writing a different account's key.
- Model, provider, and API login mode are written as root-level `model`, `model_provider`, and `forced_login_method = "api"` fields in `config.toml`; provider details live in `[model_providers.crs]` (including `requires_openai_auth = true`). The obsolete root-level `preferred_auth_method` is replaced. Only the root-level `OPENAI_API_KEY` in `auth.json` is updated. Other existing config tables and auth JSON fields are retained; ChatUp neither migrates nor prints login credentials.
- Codex CLI 0.144+ requires `wire_api = "responses"`; `chatup codex` writes the CRS/OpenAI-compatible provider with the responses wire API.
- Verify a model channel through Codex itself, for example `chatup codex -e apple -I` followed by `codex exec ...`; direct curl success is not enough for Codex routing.

Common forms:

```bash
chatup codex -e apple -I
chatup codex -e ~/.chatarch/envs/OpenAI/.env -I
chatup codex --api-key "$OPENAI_API_KEY" --base-url https://example.invalid/openai/v1 --model gpt-5.6-terra -I
```

## Native Windows setup and boundaries

On Windows 10/11, prepare an independent Python environment with ChatUV bootstrap first; ChatUp itself requires Python >=3.10. After installing ChatUp:

```powershell
chatup nodejs -I
chatup codex -e work -I
chatup opencode -e work -I
chatup cursor-agent --install-only -I
```

`chatup nodejs` reuses Node >=20/npm on PATH; otherwise it downloads an official LTS Windows ZIP, verifies SHA-256, safely extracts under effective `CHATARCH_HOME`, and updates the current user's PATH for the managed Node directory and npm prefix. It does not modify the system PATH. Direct Codex/OpenCode and other npm-backed setup commands also persist those user PATH entries; a prior `chatup nodejs` is not required. The current process prepends managed directories while preserving Python and system PATH. Runtime selection excludes candidates without runnable npm before comparing versions. Fresh terminals can read the persisted user PATH. Shared npm execution uses `node.exe + npm-cli.js` rather than directly launching `npm.cmd`; Codex, OpenCode, Claude, CC Connect, Lark CLI, Playwright, and Remotion reuse this foundation.

Cursor Agent uses its official Windows PowerShell installer. The installer recreates `%LOCALAPPDATA%\cursor-agent`, so ChatUp refuses to run it if that directory already exists. Hermes uses the ChatArch fork's `install.ps1`, checks its home and install paths and installs noninteractively. It leaves the gateway and WebUI stopped by default. Windows checks cover the hosted test matrix, managed Node/Codex/OpenCode installation and a read-only Hermes path check. They exclude user sign-in and model requests.

`iterm`, `wetype`, `doubao` and `macos` are macOS-only; `zsh` is POSIX-only; `crs` is currently a POSIX service path; `glance` currently ships a Linux amd64 release asset only. Windows binary/configuration support for Gitea, MySQL, Twikoo, and NGINX does not imply support for their systemd service/start operations. Discourse/Zulip Docker configuration is not Docker Desktop service acceptance. See the capability map for the per-command boundary.

## Cursor Agent Command Contract

`chatup cursor-agent` targets the Cursor Agent CLI, not the Cursor IDE GUI:

- `--auth-json PATH` copies Cursor `auth.json` with `accessToken` / `refreshToken`;
- `--auth-env PATH` reads `CURSOR_ACCESS_TOKEN` and `CURSOR_REFRESH_TOKEN` from an env file and writes Cursor JSON;
- `-e, --env VALUE` is the fast credential source: a file path is read as an env file, otherwise `VALUE` is treated as a ChatEnv `CursorAgent` profile name;
- `--env-profile NAME` reads tokens from a ChatEnv `CursorAgent` profile and writes Cursor JSON;
- `--save-profile NAME` saves imported tokens to a ChatEnv `CursorAgent` profile without printing secret values;
- `--cli-config PATH` copies `~/.cursor/cli-config.json`;
- `--agent-state PATH` copies `~/.cursor/agent-cli-state.json`;
- `--api-key-env NAME` uses the named environment variable as `CURSOR_API_KEY` only during verification, avoiding secrets in argv;
- `--credential-store file-wrapper` writes a token-free `cursor-agent` wrapper that reads `auth.json` at runtime and uses file-backed auth, useful when migrating Linux `auth.json` to macOS;
- Cursor's own login/config files are written with restrictive permissions; ChatEnv `CursorAgent` profiles are left to ChatEnv's native storage mechanism, and ChatUp does not chmod profile `.env` files.

Common forms:

```bash
chatup cursor-agent --install-only -I
chatup cursor-agent --auth-json ./auth.json --cli-config ./cli-config.json --agent-state ./agent-cli-state.json --credential-store file-wrapper -I
chatup cursor-agent -e ./cursor.env --credential-store file-wrapper -I
chatup cursor-agent --auth-env ./cursor.env --save-profile work --credential-store file-wrapper -I
chatup cursor-agent -e work --credential-store file-wrapper -I
```

## Local Services

| Command | Current capability |
|---|---|
| `chatup gitea` | Install ChatArch Gitea from `ChatArch/gitea` release assets; defaults to latest and can generate a ChatTea-compatible `app.ini` plus user-level systemd service. |
| `chatup glance` | Install and initialize the verified `ChatArch/glance` Linux amd64 local runtime without starting it or writing credentials. |
| `chatup discourse` | Prepare `~/.chatarch/discourse` Discourse Docker/app.yml layout and write ChatEnv-managed `DISCOURSE_ADMIN_USERNAME`, `DISCOURSE_ADMIN_EMAIL`, and `DISCOURSE_ADMIN_PASSWORD` to a restricted `secrets/admin.env`. |
| `chatup zulip` | Prepare `~/.chatarch/zulip` Zulip Docker Compose, bind-mounted data directories, secret files, and ChatEnv-managed `ZULIP_ADMIN_USERNAME`, `ZULIP_ADMIN_EMAIL`/`ZULIP_ADMIN_MAIL`, and `ZULIP_ADMIN_PASSWORD`. |
| `chatup mysql` | Install and prepare a ChatData-compatible user-level MySQL runtime, instance layout, `my.cnf`, and optional user-level systemd service. |
| `chatup twikoo` | Install Twikoo from `twikoojs/twikoo` release assets and prepare a multi-instance layout, instance env, instance-local `bin/twikoo`, and optional user-level systemd service. |
| `chatup nginx` | Prepare a user-level NGINX runtime/config/log/run/temp layout under `~/.chatarch/nginx`, and also render reverse-proxy, HTTPS proxy, WebSocket proxy, static root, and redirect templates. |
| `chatup crs` | Install local Claude Relay Service with Redis, config, secrets, admin SPA, and smoke checks. |

## Workspace

| Command | Current capability |
|---|---|
| `chatup workspace` | Initialize the ChatArch human-AI collaboration workspace. |

## Browser Artifact Backend Contract

The regular desktop browser is installed with `chatup chrome`. The managed automation artifacts keep independent backends:

- `chatup chrome-for-testing` manages the launchable Google Chrome for Testing browser under `~/.chatarch/chrome-for-testing` by default;
- `chatup chromedriver` manages the ChromeDriver WebDriver server under `~/.chatarch/chromedriver` by default;
- `chatup playwright` manages an exact Playwright package and Playwright Chromium under `~/.chatarch/playwright` by default;
- Chrome for Testing and ChromeDriver own full artifact lifecycles; Playwright exposes only the task-required `install/path/doctor`;
- Testing in `Chrome for Testing` is the official artifact name, not a user-facing `test` operation;
- `chromium` remains unregistered until a provider is verified;
- installations use official HTTPS manifests, optional SHA-256, bounded ZIP extraction, `installation.json`, and atomic directory replacement;
- `remove` requires `--yes`; `gc` defaults to dry-run and apply also requires `--yes`;
- neither backend modifies system Chrome or creates profile/cookie/account/extension state.

```bash
chatup chrome-for-testing install --channel stable -I
chatup chrome-for-testing path 145.0.7632.6 -I
chatup chromedriver install --match-cft-version 145.0.7632.6 -I
chatup chromedriver doctor 145.0.7632.6 --output json -I
chatup playwright install 1.61.1 --output json -I
chatup playwright path 1.61.1 -I
```

See [CLI Tree](cli-tree.md) for the full subcommand tree, ChatStyle behavior, and Python contract.

## Gitea Command Contract

Bare `chatup glance` is the installer. It resolves the latest stable maintained `ChatArch/glance` release by default, or accepts a strict `--version chatarch-vMAJOR.MINOR.PATCH`. The current release matrix is Linux amd64 only and unsupported platforms fail before writes. It downloads only the matching archive, `SHA256SUMS`, and `BUILDINFO.txt`; verifies archive and BUILDINFO hashes, tag, source SHA, platform and raw binary version; then delegates safe extraction and loopback resource initialization to ChatGlance portable APIs.

```bash
chatup glance
chatup glance --version chatarch-v0.2.1 --runtime-home ~/.chatarch/glance -I
chatup glance --dry-run
```

Output includes binary/config paths and the exact native start command. Setup does not start or enable a service, create a public endpoint, or add auth fixtures/plaintext passwords. Repeated setup only reuses exact provenance and preserves config, pages, notes, data, accounts and timers. If the installed release differs or provenance cannot be verified, setup refuses replacement and directs the operator to native `chatglance runtime update`.

`chatup gitea` aligns with ChatTea's local Gitea layout:

- Default release: `latest`, resolved from the newest `ChatArch/gitea` GitHub Release.
- Default binary: `~/.chatarch/chattea/bin/gitea`.
- Default work path: `~/.chatarch/chattea/gitea`.
- Optional `--init` writes `custom/conf/app.ini` with `0600` permissions.
- Optional `--service` writes a user-level systemd service.
- Gitea binds to `127.0.0.1:3000` by default; public or local domain entry belongs to NGINX/public-entry.

Common forms:

```bash
chatup gitea --force
chatup gitea --init --service --base-url http://127.0.0.1:3000
chatup gitea --init --database-backend mysql --database-host ~/.chatarch/chatdata/instances/mysql/default/run/mysql.sock
```

## MySQL Command Contract

`chatup mysql` reuses the first ChatData no-sudo runtime model:

- Default MySQL version: `8.4.6`.
- Default home: `~/.chatarch/chatdata`.
- Default instance: `default`.
- Default port: `3307`.
- Default bind address: `127.0.0.1`.
- By default it downloads the runtime, initializes the instance layout, writes `my.cnf`, and writes a user-level systemd service, but it does not start the service.
- `--smoke` and `--database` require `--start` to avoid delayed failures when the service is not running.

Common forms:

```bash
chatup mysql
chatup mysql --start --smoke
chatup mysql --start --database gitea
chatup mysql --home ~/.chatarch/chatdata --name default --port 3307
```

## Twikoo Command Contract

`chatup twikoo` targets no-Docker, multi-instance Twikoo comment-service installs:

- Default Twikoo version: `1.7.15`.
- Default repo: `twikoojs/twikoo`.
- Default home: `~/.chatarch/twikoo`.
- Default instance: `chatblog`.
- Default port: `8892`.
- Default bind address: `127.0.0.1`.
- By default it downloads the release binary, initializes the instance layout, writes `env/twikoo.env`, and writes a user-level systemd service, but it does not start the service.
- Each instance starts through `instances/<name>/bin/twikoo`, with `bin/.env` pointing at that instance's own `env/twikoo.env`; do not run multiple instances directly from a shared runtime-adjacent `.env`.
- Local/public domain entry remains the responsibility of NGINX/public-entry.

Common forms:

```bash
chatup twikoo --name chatblog --port 8892
chatup twikoo --name chatblog --port 8892 --start --smoke
chatup twikoo --home ~/.chatarch/twikoo --name another-blog --port 8893 --no-start
```

## NGINX Command Contract

`chatup nginx` prepares user-level NGINX by default instead of changing system NGINX:

- Default home: `~/.chatarch/nginx`.
- Default binary: copy an existing `nginx` into `~/.chatarch/nginx/bin/nginx`; if PATH has no `nginx`, pass `--binary PATH`.
- Default config: `~/.chatarch/nginx/conf/nginx.conf`.
- Default logs/run/temp: `~/.chatarch/nginx/logs`, `~/.chatarch/nginx/run`, and `~/.chatarch/nginx/temp`.
- Default site directories: `~/.chatarch/nginx/conf/sites-available` and `~/.chatarch/nginx/conf/sites-enabled`.
- Default listener: `127.0.0.1:8080`.
- By default it writes a user-level systemd service; it does not write `/etc/nginx` or reload system services.

```bash
chatup nginx
chatup nginx --home ~/.chatarch/nginx --binary /usr/sbin/nginx --port 8080
chatup nginx --start --smoke
```

`chatup nginx` also keeps template rendering mode:

```bash
chatup nginx --list
chatup nginx proxy-pass ./gitea-local.conf --set SERVER_NAME=gitea.local.example.invalid --set PROXY_PASS=http://127.0.0.1:3000
chatup nginx websocket-proxy ./ws.conf --set SERVER_NAME=ws.local.example.invalid --set PROXY_PASS=http://127.0.0.1:3000
chatup nginx static-root ./site.conf --set SERVER_NAME=site.local.example.invalid --set ROOT_DIR=/srv/site
```

## CRS Command Contract

`chatup crs` targets local development by default:

- Default install directory: `~/.chatarch/crs/local`
- Default CRS port: `12392`
- Default Redis port: `6379`
- Secret file: `.local-secrets.env` under the install directory with restrictive permissions.
- By default it starts the service and runs a smoke check.

Common forms:

```bash
chatup crs --install-dir ~/.chatarch/crs/local --port 12392 --redis-port 6379
chatup crs --no-start --no-smoke
```
