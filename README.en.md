# ChatUp

ChatUp is the standalone ChatArch setup CLI. It carries the former `chattool setup` responsibilities as first-level commands for development runtimes, agent CLIs, workspace scaffolds, and local services. For example, `chattool setup workspace` maps to `chatup workspace`.

- Documentation: <https://arch.gh.wzhecnu.cn/ChatUp/en/>
- Chinese README: [README.md](README.md)
- Source: <https://github.com/ChatArch/ChatUp>

Choose documentation by scenario:

| Scenario | Document |
| --- | --- |
| Verify ChatUp, the Python runtime, and a workspace on a new machine | `docs/quickstart.en.md` |
| Read the complete top-level CLI tree and independent CFT/ChromeDriver/Playwright contracts | `docs/cli-tree.en.md` |
| Read command groups, option boundaries, and service defaults | `docs/commands.en.md` |
| Check which ChatArch setup flows have first-class commands | `docs/capability-map.en.md` |
| Preview or configure a Linux X11 Computer Use execution host | `docs/computer-use.en.md` |
| Understand the directories and project-record conventions created by `chatup workspace` | `docs/workspace.en.md` |
| Install ChatTea-compatible Gitea, ChatData-compatible MySQL, user-level NGINX, and CRS | `docs/commands.en.md` |

## Quick Start

```bash
chatup --help
chatup --version
chatup --tree
chatup --tree-brief
chatup doctor
chatup setup --dry-run
chatup setup
chatup chrome-for-testing install --channel stable -I
chatup playwright install 1.61.1 -I
chatup workspace ~/Playground
```

`chatup setup` uses the same installer as `chatup uv` to prepare Python 3.12 with pip in `$CHATARCH_HOME/venv` (default `~/.chatarch/venv`). It updates auto-activation in existing `~/.bashrc` and `~/.zshrc` files. Use `chatup setup --no-activate` to leave startup files unchanged. Windows skips this step.

On a Debian/Ubuntu Linux x86_64 X11 execution host, `chatup computer-use` is a read-only preview; `chatup computer-use --sudo` explicitly applies. It can attach to a selected same-user desktop, reuse regular Chrome's default profile, and produce separate MCP/Chrome/terminal/status entrypoints. It does not edit Agent configuration or fix Hermes's per-topic SSH default screenshot route. See [Computer Use](docs/computer-use.en.md).

Common install commands:

```bash
chatup gitea --force
chatup glance --dry-run
chatup glance
chatup mysql
chatup nginx
chatup nginx proxy-pass ./gitea-local.conf --set SERVER_NAME=gitea.local.example.invalid --set PROXY_PASS=http://127.0.0.1:3000
chatup crs --install-dir ~/.chatarch/crs/local --port 12392 --redis-port 6379
```

## Common packages on Ubuntu and Debian

```bash
chatup linux --list
chatup linux --dry-run
chatup linux --app git --app jq --sudo --yes -I
```

The first two commands list packages and preview the plan on any platform. The third installs only Git and jq on Ubuntu or Debian. Run `chatup linux --sudo -i` in a terminal to edit the 27 preselected packages. Preview the 30-package profile with `chatup linux --profile quicksetup --dry-run` before including `nginx`, `openssh-server` and `network-manager`, which can affect services and networking. See the [command reference](https://arch.gh.wzhecnu.cn/ChatUp/en/commands/#linux).

## Windows tools

```powershell
chatup windows --list
chatup windows --app git --app vscode --dry-run
```

On Windows x64 or ARM64, run `chatup windows -i` to choose tools. Git, 7-Zip and Windows Terminal are preselected. After confirmation, WinGet installs missing tools only. The list and preview above work offline on any platform. See [Windows tools](https://arch.gh.wzhecnu.cn/ChatUp/en/commands/#windows).

## macOS Apps

```bash
chatup macos                       # Choose apps; all four are selected on Apple Silicon
chatup macos --app snipaste         # Install only Snipaste
chatup macos --app blender          # Install Blender 5.2.2 LTS (Apple Silicon)
chatup macos -I                    # Install all supported apps without prompting
chatup macos --dry-run             # Preview the installation plan
chatup macos --app obs --dry-run  # Preview OBS Studio installation
```

macOS only. Apple Silicon selects Snipaste, iTerm2, Chrome and Blender by default; Intel retains the first three. In a terminal, use Space to toggle apps and Enter to install; deselecting all apps exits without installation. Repeat `--app snipaste|iterm|chrome|blender|obs` to select several apps. OBS Studio is optional and unchecked by default. Official downloads require no Homebrew, and verified existing apps are reused. See the [macOS install command](https://arch.gh.wzhecnu.cn/ChatUp/en/commands/#macos).

## Full Command Selector

```bash
chatup all                                        # Host-filtered CLI checkboxes; none preselected
chatup all --list                                 # Read-only list of available actions
chatup all --only uv --only chrome --dry-run -I  # Preview selected actions
chatup all --only 'playwright install' -i        # Nested command uses its own input prompts
```

`chatup all` derives every supported leaf from the registered CLI tree: runtimes, desktop apps, Agent and workspace tools, services, and browser-management subcommands. Without a TTY, specify at least one `--only`; `--dry-run` only previews. Selected commands retain their own required arguments, prompts, permissions and confirmations. Additional required flags or deletion approval must be supplied through the original command, never implicitly by `all`. See [Full Selector](docs/commands.en.md#all).

## UU Remote

```bash
chatup uuremote --dry-run
chatup uuremote --sudo  # First install only; vendor package registers services and launches the app
```

Supports macOS 11+ on Apple Silicon and Intel. The pinned official 4.46.0 pkg is checked by SHA-256, Apple signature and notarization. Existing trusted installations are reused; the command never signs in, grants screen/accessibility permissions or enables remote control. See [UU Remote](docs/commands.en.md#uuremote).

## Remotion Video Projects

```bash
chatup remotion ./my-video --dry-run -I
chatup remotion ./my-video -I
cd my-video
npm run studio
```

Requires existing Node.js >=18.12 and npm >=9. Creates a locked Remotion 4.0.530 project, detects local Chrome and prints a render command. Existing unrelated directories are protected; Node is not replaced and browsers are not downloaded. Projects live in the specified directory. On supported Macs, `chatup macos --app blender --app chrome` prepares the desktop tools. See the [Remotion setup contract](https://arch.gh.wzhecnu.cn/ChatUp/en/commands/#remotion).

## Chrome, Snipaste, and iTerm2

```bash
chatup chrome --dry-run
chatup chrome             # Install regular Google Chrome for the current OS
chatup snipaste           # Install Snipaste on macOS or Windows
chatup iterm              # Install iTerm2, macOS only
chatup chrome --sudo --yes # Linux: allow elevation and package confirmation
```

macOS downloads official DMG/ZIP artifacts and verifies publisher signatures, without Homebrew. Apps go to `/Applications`, falling back to `~/Applications` if needed. Windows uses exact WinGet packages `Google.Chrome.EXE` (current user) and `liule.Snipaste`, with `--yes` required to accept first-time agreements. Chrome also verifies the installed executable's Google signature, product identity and version. Linux x86_64 supports Chrome through official DEB/RPM packages with apt/dnf/yum/zypper. Existing apps are verified and reused; defaults and profiles are unchanged. Automation browsers remain under `chatup chrome-for-testing`. See the [install contract](https://arch.gh.wzhecnu.cn/ChatUp/en/commands/#chrome-iterm).

## WeType (微信输入法)

```bash
chatup wetype --dry-run
chatup wetype
```

Install the official signed macOS input method; reuse existing installations. The command prints activation and default voice shortcut guidance: hold Fn to talk or Fn+Space for continuous input. See the [WeType contract](https://arch.gh.wzhecnu.cn/ChatUp/en/commands/#wetype).

## Doubao Desktop App

```bash
chatup doubao --dry-run
chatup doubao
```

Install official Doubao 2.34.6 on Apple Silicon or Intel Macs running macOS 12+, with publisher signature and notarization verification, without Homebrew. Verified existing installations are reused. The command does not launch, log in, grant permissions or add Doubao to `chatup macos` defaults. See the [Doubao install contract](https://arch.gh.wzhecnu.cn/ChatUp/en/commands/#doubao).

## CC Switch

```bash
chatup cc-switch --dry-run
chatup cc-switch
```

`chatup cc-switch` verifies and reuses an existing [CC Switch](https://github.com/farion1231/cc-switch) installation. For new installs, Windows x64 and ARM64 use the matching official `4.0.59` MSI. Apple Silicon and Intel Macs running macOS 12+ use the official `4.0.58` Universal DMG without Homebrew. Both platforms verify SHA-256. macOS also checks the Developer ID signature and Apple notarization.

Use `--dry-run` for an offline preview. ChatUp preserves accounts and settings without launching the app or signing in. CC Switch is optional and excluded from the `chatup windows` and `chatup macos` defaults. See the [CC Switch install contract](https://arch.gh.wzhecnu.cn/ChatUp/en/commands/#cc-switch).

## T3 Code

```sh
chatup t3code --dry-run
chatup t3code
```

On macOS and Windows the shortcut installs Desktop. Open T3 Code once, then run `t3 app .` from a project directory. Linux defaults to the standalone CLI. Use `chatup t3code cli` for the terminal client alone on Apple Silicon or Linux. Existing installations are verified and reused.

## Gemini CLI and Desktop

```bash
chatup gemini cli --dry-run
chatup gemini cli
chatup gemini desktop --dry-run
chatup gemini desktop
```

The CLI installs the official npm package `@google/gemini-cli` (command `gemini`) and requires Node.js 20+. Desktop installs Google's native Gemini app on Apple Silicon macOS 15+. Both offer offline previews and verified reuse of existing installations. Sign in manually after installation. Gemini and the Antigravity App / `agy` below have separate installations and configuration. See the [Gemini contract](https://arch.gh.wzhecnu.cn/ChatUp/en/commands/#gemini).

## Antigravity CLI and Desktop

```bash
chatup antigravity cli --dry-run
chatup antigravity cli
chatup antigravity desktop --dry-run
chatup antigravity desktop
```

The CLI installs `agy` through Google's official installer on macOS, Linux and Windows x64/arm64; `--install-dir PATH` selects another directory. Desktop installs Antigravity App 2.36.0 on Apple Silicon or Intel Macs running macOS 13+, with Google signature and notarization checks. Both actions support offline previews and verified reuse of existing installations. Sign in manually after installation. See the [Antigravity contract](https://arch.gh.wzhecnu.cn/ChatUp/en/commands/#antigravity).

## ChatGPT / Codex Desktop App

```bash
chatup chatgpt --dry-run
chatup chatgpt
chatup chatgpt --yes  # Accept first-time Microsoft Store agreements on Windows
```

Installs the official new ChatGPT desktop app including Codex. On macOS 13+ (Apple Silicon/Intel), downloads OpenAI's native DMG directly as `codex app` does, verifies identity, signature and notarization, and requires no Homebrew. Windows uses WinGet. Linux preview installation follows the [official manual instructions](https://learn.chatgpt.com/docs/linux/linux-app). Existing `chatup codex` still installs/configures the Codex CLI. No automatic launch, login or upgrade of existing installations. See the [full contract](https://arch.gh.wzhecnu.cn/ChatUp/en/commands/#chatgpt-desktop).

`chatup codex` and `chatup hermes` default to `gpt-5.6-terra` only when no model is configured; explicit choices and existing configuration retain precedence.

## Current Capabilities

| Capability group | Commands |
| --- | --- |
| Base runtime | `doctor`, `setup`, `uv`, `linux`, `windows`, `nodejs`, `docker`, `zsh`, `chrome-for-testing`, `chromedriver`, `playwright`, `frp` |
| Workspace scaffold | `workspace` |
| Full selector and desktop apps | `all` (host-filtered complete CLI tree), `macos` (Snipaste/iTerm2/Chrome/Blender selection with optional OBS Studio), `chrome`, `snipaste` / `cc-switch` (macOS/Windows), `iterm` / `wetype` / `doubao` / `uuremote` (macOS only), `chatgpt` (includes Codex), `antigravity desktop` (macOS), `t3code desktop` (macOS/Windows), `gemini desktop` (Apple Silicon macOS 15+) |
| Linux X11 Computer Use | `computer-use` (read-only preview by default; `--sudo` applies) |
| Video projects | `remotion` |
| Local service installers | `gitea`, `glance`, `mysql`, `nginx`, `crs` |
| Agent toolchains | `t3code cli`, `gemini cli`, `antigravity cli`, `cc-connect`, `claude`, `codex`, `cursor-agent`, `opencode`, `hermes`, `lark-cli` |

Bare `chatup glance` installs the latest stable maintained `ChatArch/glance` release under `glance` in the effective ChatArch home. The current matrix is Linux amd64 only. It verifies the archive, `SHA256SUMS`, `BUILDINFO.txt`, source SHA and raw binary version, then reuses ChatGlance portable APIs for loopback initialization. It never starts a service, creates a public endpoint or writes passwords; repeated runs preserve configuration/data, and version changes belong to `chatglance runtime update`.

Desktop apps use native application paths; ChatArch-managed install targets stay under `~/.chatarch/...`, for example `~/.chatarch/chrome-for-testing`, `~/.chatarch/chromedriver`, `~/.chatarch/playwright`, `~/.chatarch/chattea`, `~/.chatarch/discourse`, `~/.chatarch/zulip`, `~/.chatarch/chatdata`, `~/.chatarch/nginx`, and `~/.chatarch/crs/local`. `cursor-agent`, `discourse`, and `zulip` register typed ChatEnv profiles; an explicitly selected profile is isolated from credentials in the process environment. ChatStyle renders the CLI tree from the registered command surface. See `docs/capability-map.en.md` for the full capability boundary.

## Development

```bash
python -m pytest -q
python -m build
python -m twine check dist/*
mkdocs build --strict
chatup --version
chatup --tree
chatup --tree-brief
```

See the documentation site's [Quick Start](https://arch.gh.wzhecnu.cn/ChatUp/en/quickstart/), [Command Reference](https://arch.gh.wzhecnu.cn/ChatUp/en/commands/), and [CLI Capability Map](https://arch.gh.wzhecnu.cn/ChatUp/en/capability-map/) for more details.

## Release

Release is tag-driven. A `vX.Y.Z` tag must match `src/chatup/__init__.py::__version__`; the publish workflow builds and publishes to PyPI through Trusted Publishing/OIDC.
