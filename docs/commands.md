# 命令参考

本页只列当前已经实现的 `chatup` 一级命令。运行时以 `chatup <command> --help` 为准。

## CLI 树

运行 `chatup setup` 可直接准备 Python 环境。`linux`、`workspace` 和其他安装命令都与 `setup` 同级。

```text
chatup
|-- doctor      # 检查 ChatUp 是否可调用
|-- setup       # 安装或复用 uv，准备带 pip 的 Python 环境
|-- uv          # 安装 uv，并创建默认 ChatArch Python 运行环境
|-- workspace   # 初始化 ChatArch workspace scaffold
|-- nodejs      # 安装默认 LTS Node.js（POSIX 使用 nvm，Windows 使用 ChatArch 便携 ZIP）
|-- docker      # 检查 Docker 环境，并提示 sudo 配置
|-- zsh         # 配置 zsh / oh-my-zsh / 插件 / alias
|-- chrome              # 按当前系统安装普通 Google Chrome
|-- snipaste            # 在 macOS 或 Windows 安装 Snipaste
|-- iterm               # 安装 iTerm2（仅限 macOS）
|-- wetype              # 安装微信输入法（仅限 macOS）
|-- doubao              # 安装豆包电脑版（仅限 macOS）
|-- uuremote            # 安装 UU 远程（仅限 macOS）
|-- cc-switch           # 安装 CC Switch 官方 Windows MSI 或 macOS DMG
|-- all                 # 复选当前系统支持的完整命令树
|-- linux               # 通过 APT 选择并安装 Ubuntu 或 Debian 常用软件
|-- macos               # 勾选 macOS 应用，Apple Silicon 可选 Blender，OBS Studio 可选
|-- windows             # 用 WinGet 安装缺失的 Windows 工具（x64 或 ARM64）
|-- remotion            # 初始化带锁定依赖的本地视频项目
|-- chrome-for-testing # 管理 Google Chrome for Testing 浏览器
|-- computer-use       # 预览 Linux X11 Computer Use，--sudo 才应用
|-- chromedriver       # 管理 ChromeDriver WebDriver server
|-- playwright         # 管理 Playwright package 与 Chromium browser
|-- frp         # 安装 FRP Client/Server
|-- ffmpeg      # 安装独立 ffmpeg 与 ffprobe（无需 Homebrew）
|-- git-lfs     # 安装官方 git-lfs（无需 Homebrew）
|-- tmux        # 安装独立 tmux（macOS/Linux，无需 Homebrew）
|-- ripgrep     # 安装官方 ripgrep（rg，无需 Homebrew）
|-- aria2       # 安装独立 aria2c（Linux/Windows x64，无需 Homebrew）
|-- pwgen       # 从官方源码编译安装 pwgen（macOS/Linux，无需 Homebrew）
|-- gitea       # 安装 ChatTea-compatible Gitea runtime/config/service
|-- glance      # 安装已校验的 ChatArch Glance loopback runtime（不启动）
|-- discourse   # 准备 Discourse docker 配置和 ChatEnv 管理的管理员凭据
|-- zulip       # 准备 Zulip Docker Compose 配置和 ChatEnv 管理的管理员凭据
|-- mysql       # 安装 ChatData-compatible MySQL runtime/instance/service
|-- twikoo      # 安装多实例 Twikoo 评论服务 runtime/instance/service
|-- nginx       # 准备 user-level NGINX runtime，并生成入口模板
|-- crs         # 安装本地 Claude Relay Service + Redis + smoke check
|-- cc-connect  # 安装 CC Connect CLI 和运行依赖
|-- t3code              # 安装 T3 Code 桌面版或 t3 命令行
|-- gemini              # 安装官方 Gemini CLI / Desktop App
|-- antigravity         # 安装 Google Antigravity CLI / Desktop App
|-- claude      # 配置 Claude Code CLI 和配置文件
|-- chatgpt      # 安装新版 ChatGPT 桌面应用（含 Codex）
|-- codex       # 配置 Codex CLI 和配置文件（设置时使用 CODEX_HOME）
|-- cursor-agent # 配置 Cursor Agent CLI 登录态和配置文件
|-- opencode    # 配置 OpenCode CLI 和配置文件
|-- hermes      # 安装 Hermes Agent 和可选 WebUI
`-- lark-cli    # 安装、验证 lark-cli 或复用 ChatEnv 飞书配置
```

## 命令分组速览

<div class="grid cards" markdown>

- **基础环境**

    `doctor`、`setup`、`uv`、`linux`、`nodejs`、`docker`、`zsh`、`chrome-for-testing`、`chromedriver`、`playwright`、`frp` 负责机器级运行环境准备和检查。

- **本地服务**

    `gitea`、`glance`、`discourse`、`zulip`、`mysql`、`twikoo`、`nginx`、`crs` 负责 ChatArch 常用本地服务，默认落在 `~/.chatarch/...`，其中 Discourse/Zulip 管理员凭据从 ChatEnv 读取。

- **Agent 工具链**

    `claude`、`codex`、`cursor-agent`、`opencode`、`hermes`、`cc-connect`、`lark-cli` 负责模型、Agent 和飞书工具链配置。

- **工作区**

    `workspace` 创建 ChatArch 人类-AI 协作目录结构和项目记录入口。

</div>

## Windows 兼容性

- `chatup setup` 和 `chatup uv` 在 Windows 使用官方 PowerShell installer，并输出 `Scripts/Activate.ps1` 激活提示。
- `chatup nodejs` 先在 Windows 的当前 PATH 中回读 `node`/`npm`；缺失或版本不足时，会从 Node.js 官方 LTS release 下载便携 ZIP，并以官方 `SHASUMS256.txt` 的 SHA-256 校验后安全解压到 `$CHATARCH_HOME/nodejs`。它不写 nvm shell init、不改系统 Node/PATH；npm 子进程通过检测到的 `node.exe` 与 `npm-cli.js` 的 argv 列表执行，可保留空格、Unicode 和 shell 元字符路径。由受管 runtime 执行的 npm 全局安装固定在 `$CHATARCH_HOME/nodejs/npm`。受管 Node 和 npm 目录会加入当前进程及当前用户的 PATH。
- `chatup docker` 在 Windows 检查 Docker Desktop 提供的 `docker`/`docker compose`，跳过 Unix group 和 systemd 检查。
- `chatup mysql` 会选择 MySQL Windows ZIP asset、`.exe` 二进制名和 TCP client config；`gitea`/`mysql`/`twikoo`/`nginx` 的 `--service` 仍依赖 user-level systemd，在 Windows 会给出明确错误。
- `chatup cursor-agent --credential-store file-wrapper` 在 Windows 写 `.cmd` wrapper；`chatup frp` 支持 Windows ZIP release asset；`zsh` 和 `crs` 仍属于 POSIX/Linux-only setup。

## 基础命令

| 命令 | 当前能力 |
|---|---|
| `chatup doctor` | 检查 ChatUp 是否可调用。 |
| `chatup setup` | [准备 Python 环境](#setup)，支持指定 uv 路径及离线预览。 |
| `chatup linux` | [安装 Ubuntu 或 Debian 常用软件](#linux)，可选择清单或单个包。 |
| `chatup windows` | [用 WinGet 安装 Windows 工具](#windows)，可离线查看清单和安装计划。 |
| `chatup uv` | 安装 `uv` 并创建 ChatArch Python 运行环境；`--activate / --no-activate` 控制已有 Bash/Zsh 启动配置更新，默认开启。见[快速开始](quickstart.md)。 |
| `chatup nodejs` | POSIX 使用 nvm 安装默认 LTS Node.js；Windows 复用合格 PATH runtime，或在 ChatArch home 内 bootstrap 经官方 SHA-256 校验的便携 LTS ZIP。 |
| `chatup docker` | 检查 Docker 环境，并在需要时给出 sudo 相关建议。 |
| `chatup zsh` | 配置 zsh、oh-my-zsh、插件、主题和 shell alias。 |
| `chatup chrome-for-testing` | 独立管理 Google Chrome for Testing 浏览器及其 JSON/Python descriptor。 |
| `chatup chromedriver` | 独立管理 ChromeDriver WebDriver server，可匹配 CFT 或指定浏览器版本。 |
| `chatup playwright` | 安装精确 Playwright package 与其管理的 Chromium，并输出可复用 descriptor。 |
| `chatup frp` | 安装 FRP Client/Server。 |
| `chatup ffmpeg` | [独立安装 `ffmpeg` 和 `ffprobe`](#standalone-cli-tools)（macOS 用 Martin Riedl 签名构建，Linux/Windows 用 BtbN）。 |
| `chatup git-lfs` | [独立安装官方 `git-lfs`](#standalone-cli-tools)（不自动改写 `~/.gitconfig`）。 |
| `chatup tmux` | [独立安装官方 `tmux/tmux-builds`](#standalone-cli-tools)（仅 macOS/Linux）。 |
| `chatup ripgrep` | [独立安装官方 `ripgrep`（`rg`）](#standalone-cli-tools)。 |
| `chatup aria2` | [独立安装 `aria2c`](#standalone-cli-tools)（社区静态构建，仅 Linux/Windows x64）。 |
| `chatup pwgen` | [从官方源码编译安装 `pwgen`](#standalone-cli-tools)（仅 macOS/Linux）。 |
| `chatup computer-use` | 规划同用户 Linux X11 Computer Use；仅 `--sudo` 应用。 |

## 独立 CLI 工具（无 Homebrew） {#standalone-cli-tools}

```bash
chatup ffmpeg --dry-run
chatup git-lfs --dry-run
chatup tmux --dry-run
chatup ripgrep --dry-run
chatup aria2 --dry-run
chatup pwgen --dry-run
```

| 命令 | 下载源 | 支持平台 | 校验方式 |
|---|---|---|---|
| `chatup ffmpeg` | macOS：Martin Riedl；Linux/Windows：`BtbN/FFmpeg-Builds` | macOS/Linux/Windows（`x64`/`arm64`） | `.sha256` / GitHub digest / `checksums.sha256` |
| `chatup git-lfs` | `git-lfs/git-lfs` 官方 Release | macOS/Linux/Windows（`x64`/`arm64`） | `sha256sums.asc` + GitHub digest |
| `chatup tmux` | `tmux/tmux-builds` 官方 Release | macOS/Linux（`x64`/`arm64`） | GitHub digest（`sha256`） |
| `chatup ripgrep` | `BurntSushi/ripgrep` 官方 Release | macOS/Linux/Windows（`x64`/`arm64`） | `.sha256` + GitHub digest |
| `chatup aria2` | `abcfy2/aria2-static-build`（社区静态构建） | Linux（`x64`/`arm64`）、Windows（`x64`） | GitHub digest（`sha256`） |
| `chatup pwgen` | SourceForge 官方 `pwgen-2.08.tar.gz`（本地编译） | macOS/Linux（`x64`/`arm64`） | 固定 SHA-256（`dab03dd3...`） |

- 默认安装目录：POSIX 为 `~/.local/bin`，Windows 为 `%LOCALAPPDATA%\chatup\bin`，可用 `--install-dir` 覆盖。
- 所有命令支持 `--dry-run`（离线预览）和 `-f/--force`（覆盖既有文件）；`git-lfs`/`tmux`/`ripgrep`/`aria2` 另支持 `--version`。
- 既有文件若通过版本校验则直接复用；若校验失败且未传 `--force` 则拒绝覆盖。
- `pwgen` 固定使用官方 `2.08` 源码包在暂存目录中用本地 C 编译器（`cc`/`clang`/`gcc`）与 `make` 编译安装；因 `pwgen 2.08` 无 `--version` 参数，校验仅检查随机生成退出码与输出格式且不回显密码；Windows 显式报错并在 `chatup all` 中过滤。
- `git-lfs` 不会自动修改 `~/.gitconfig`；需要全局 LFS 过滤器时请自行运行 `git lfs install`。
- `aria2` 上游未发布 macOS 预编译包，因此 macOS 会显式报错并在 `chatup all` 中自动过滤。

## Python 环境 {#setup}

```bash
chatup setup --dry-run
chatup setup
chatup setup --venv ~/.chatarch/venvs/example --python 3.12 --no-activate
chatup setup --uv-path uv --venv-path ~/.chatarch/venvs/example --python-version 3.12 --dry-run
```

`chatup setup` 兼容 `chatuv setup` 的环境选项，复用 `chatup uv` 的安装流程。默认安装或复用 uv，在 `$CHATARCH_HOME/venv`（未设置时为 `~/.chatarch/venv`）准备 Python 3.12 和 pip。

- 用 `--venv` 或 `--venv-path` 指定环境目录，用 `--python` 或 `--python-version` 指定 Python 版本，例如 `3.12` 或 `3.12.13`。`--uv-path` 指定的程序须可执行，预览时也会检查。
- `--dry-run` 输出计划，不执行命令或修改文件。已有环境符合版本要求时会复用。版本不匹配时可另选目录，或在退出该虚拟环境后用 `-f` / `--force` 清空并重建。重建会删除该环境中已安装的包。
- Windows 上，若 `UV_PYTHON_PREFERENCE` 为 `system` 或 `only-system`，或 `UV_PYTHON_DOWNLOADS=never`，`setup` 和 `uv` 会跳过显式的 `uv python install`，由 `uv venv` 按配置选择解释器。
- 默认更新已有 Bash/Zsh 启动文件的自动激活块。`--no-activate` 和 `--no-shell-activate` 都会跳过更新。Windows 跳过这一步。详见[快速开始](quickstart.md)。

## Ubuntu 和 Debian 常用软件 {#linux}

```bash
chatup linux --list
chatup linux --profile quicksetup --dry-run
chatup linux --sudo -i
chatup linux --app git --package jq --sudo --yes -I
```

`--list` 显示清单和当前勾选项，`--dry-run` 预览安装命令。两者均可跨平台使用，其他系统显示 Ubuntu 清单。实际安装仅支持 Ubuntu 和 Debian，使用本机配置的 APT 软件源。

| 选择 | 预选内容 |
| --- | --- |
| `--profile common`（默认） | 27 个常用包，含 Git、Vim、tmux、编译工具、文档转换和磁盘工具。 |
| `--profile quicksetup` | 30 个包，额外包含 `nginx`、`openssh-server` 和 `network-manager`，可能启动服务或改变网络配置。 |
| `--app NAME` 或 `--package NAME` | 只选清单中指定的包。两个选项都可重复使用，替代预选清单。 |

清单取自 [RexWzh/QuickSetup-Ubuntu 的 APT 基础脚本](https://github.com/RexWzh/QuickSetup-Ubuntu/blob/f8273600afb29c1ecd54166c00478c85d5d5ec2b/scripts/apts/basic.sh)。Ubuntu 使用 `openjdk-11-jdk`，Debian 使用 `default-jdk`。ChatUp 不执行远程脚本，也不会顺带下载第三方桌面安装包或安装 Conda、Docker 和 Node.js。

在终端中用 `-i` 打开复选框，空格切换，回车后确认，清空选择会直接退出。`-I` 禁用提示，非交互安装须加 `-y` / `--yes`。普通用户安装缺失包还需加 `--sudo`，root 可直接安装。

ChatUp 先用 `dpkg-query` 检查已安装的包。全部已安装时跳过 APT 操作。否则默认运行 `apt-get update`，再安装缺失包并复查结果。若已刷新软件包索引，可用 `--no-update` 跳过刷新。

安装磁盘工具（如 `smartmontools`、`lvm2`）可能启用系统监控服务。

## Linux Computer Use {#computer-use}

`chatup computer-use` 默认仅输出 JSON 计划，`--sudo --dry-run` 同样只读；`--sudo` 才安装受管 driver/必要系统包并生成侧入口。`--display` 和 `--xauthority` 同传可明确附着同用户 X11 桌面，或用 `--state` 选择其元数据；默认使用有效 ChatEnv/`CHATARCH_HOME`。目前只支持 Debian/Ubuntu Linux x86_64 X11。详细的生命周期、安全边界和 Agent 路由限制见 [Computer Use](computer-use.md)。

## Agent 与工具链

| 命令 | 当前能力 |
|---|---|
| `chatup t3code` | 安装 [T3 Code](#t3code) 桌面版或 t3 命令行。 |
| `chatup gemini cli` | 安装并验证官方 `@google/gemini-cli`；Desktop 见 [Gemini](#gemini)。 |
| `chatup antigravity cli` | 安装并验证官方 Antigravity CLI；Desktop 见 [Antigravity](#antigravity)。 |
| `chatup claude` | 配置 Claude Code CLI 和配置文件。 |
| `chatup codex` | 配置 Codex CLI 和配置文件；设置时使用 `CODEX_HOME`。 |
| `chatup cursor-agent` | 安装/验证 Cursor Agent CLI，并安全复制 `auth.json`、`cli-config.json` 和 `agent-cli-state.json`。 |
| `chatup opencode` | 配置 OpenCode CLI 和配置文件。 |
| `chatup hermes` | 安装 Hermes Agent 和可选 Hermes WebUI；未配置模型时兜底为 `gpt-5.6-terra`，显式模型、profile、已有配置和环境值仍优先。 |
| `chatup cc-connect` | 安装 CC Connect CLI 和运行依赖。 |
| `chatup lark-cli` | 安装、验证官方 lark-cli，或复用 ChatEnv 飞书配置。 |

### Windows 下检查 Agent 工具

Windows 下的顶层命令名及 `all --only` 的命令路径忽略大小写。选项仍区分大小写，`-i` 强制交互，`-I` 禁用交互。

```powershell
chatup LARK-CLI --dry-run -I
chatup LARK-CLI --install-only -I
```

- `lark-cli --dry-run` 离线预览，不读取凭据或运行外部工具。`--install-only` 仅安装或验证程序，优先检查 PATH 上的 `lark-cli.exe`，找不到时才走 Node.js 和 npm。在当前本地或 Agent 工作区检测到 `config.json` 时，若未指定配置参数或 `-i`，ChatUp 只安装或检查程序，保留已有绑定。
- 对 `claude`、`codex`、`opencode` 显式指定 `--install-only` 时，ChatUp 不加载已有账号配置或 ChatEnv 凭据，也无需提供密钥。加上 `-I` 时优先运行 PATH 中已有启动器的 `--version`。验证通过就跳过 npm，启动器损坏则报错。若为 OpenCode 同时指定 `--plugin`，ChatUp 仍会读取并更新 OpenCode 配置文件中的插件列表。
- `cursor-agent --install-only` 默认执行 `--version` 并报告失败，可用 `--no-verify` 跳过验证。`hermes --install-only` 检查 PATH 或 Hermes 主目录下 `bin` 中的启动器。空目录不会被当作有效安装。

## 全命令复选入口 {#all}

```bash
chatup all
chatup all --list
chatup all --only setup --only uv --dry-run -I
chatup all --only uv --only chrome --dry-run -I
chatup all --only 'chrome-for-testing install' -i
```

`chatup all` 在 macOS、Windows、Linux 上读取真实注册的 Click 命令树，按操作系统、架构和原命令的只读支持检查筛选，覆盖基础环境、桌面、Agent、服务、工作区及浏览器管理；命令组显示实际子命令，例如 `chrome-for-testing install`。仅 `all` 本身和不可执行的组标题不作为选项。`--list` 不需要 TTY，可只读回看当前机器能选的全部命令。复选框默认全不选：`Space` 勾选、`Enter` 运行、`Ctrl-C` 取消；空选择不写入。无 TTY 必须重复 `--only 'COMMAND PATH'` 显式指定；不支持或未注册的选项在运行前报错。`--dry-run` 列出将执行的命令路径，选中 `windows` 时还会显示默认工具的 WinGet 计划。预览不会调用安装器。

选中后依次调用原命令，不修改其认证和必填参数规则；不足的输入在可交互终端沿用原命令提示，非交互会报错。`remove`/`gc` 等管理操作会显示在树中，但 `all --yes` 不代替其删除确认；若需要特定版本或必须的确认标志，直接使用相应的独立命令。同时选择 `setup` 和 `uv` 时只准备一次环境。仅 Ubuntu 和 Debian 提供 `linux`。选中 `linux` 时会透传 `--sudo` 和 `--yes`。`--sudo` 还可传给 Chrome、UU 远程、Docker 和 Linux Computer Use，`--yes` 也可传给 Chrome、Snipaste、ChatGPT 和 `t3code desktop`。非 Linux 系统选 NGINX、MySQL、Twikoo 时只配置其支持的运行时，显式跳过 user-level systemd 服务。选 `macos` 会沿用其自身默认的多选/安装行为。任一操作失败会报告并继续其他项，最后非零退出；主动取消则停止批量流程。不自动安装全部、不为未选项写入、不替用户登录或输入秘密。

## Windows 常用工具 {#windows}

```powershell
chatup windows --list
chatup windows --app git --package vscode --dry-run -I
chatup windows -i
chatup windows --app git --app vscode --yes -I
```

`--list` 显示勾选状态和 WinGet 包 ID。`--dry-run` 显示工具缺失时将执行的命令。两者均可跨平台离线使用，不调用 WinGet。安装需要 Windows x64 或 ARM64 和 [WinGet](https://aka.ms/getwinget)。

- 默认勾选 `git`、`7zip`、`terminal`。另可选择 `vscode`、`ripgrep`、`powershell`、`everything`、`powertoys` 和 `notepad++`。重复使用 `--app` 或其别名 `--package` 可替换默认选择，重复项仅处理一次。
- 在终端中用 `-i` 打开复选框，清空选择后退出。非交互安装须加 `--yes`（`-y`）确认安装并接受软件源和软件包协议。
- ChatUp 在 `winget` 源按精确 ID 查询，跳过已安装的工具，安装后再次查询验证。已有工具不会升级。

在支持的 Windows 主机上，`chatup all --only windows --dry-run -I` 会列出默认三项的 WinGet 计划。`all` 会将 `--yes` 传给选中的 `windows`，不会传递 `--sudo`。如需自选工具，直接用 `chatup windows --app NAME`。

## macOS 常用应用 {#macos}

`chatup macos` 仅限 macOS。Apple Silicon 默认勾选 Snipaste、iTerm2、Google Chrome、Blender，Intel 默认勾选前三项。macOS 13+ 可另选 OBS Studio。

```bash
chatup macos
chatup macos --app snipaste
chatup macos --app iterm --app chrome
chatup macos --app blender
chatup macos -I
chatup macos --dry-run
chatup macos -i --dry-run
```

| 参数 / 场景 | 行为 |
| --- | --- |
| 终端中不传 `--app` | 显示默认全选菜单；空格切换、回车确认、Ctrl-C 取消。全部取消勾选后正常退出，不安装。 |
| `--app snipaste\|iterm\|chrome\|blender\|obs` | 只安装指定应用；可重复，自动去重，默认不再询问。Blender 仅支持 Apple Silicon，OBS Studio 为可选项。 |
| `-i` | 强制显示菜单，显式 `--app` 作为预选项；没有终端时安装前报错。 |
| `-I`、无终端或 `CHATARCH_AUTO_PROMPT=0` | 不询问；执行显式选择，未指定时安装当前架构支持的全部选项。 |
| `--dry-run` | 默认不询问，只打印所选应用的来源和安装路径；可配合 `-i` 先勾选。不联网、不执行安装、不写目录。 |
| `--log-level DEBUG\|INFO\|WARNING\|ERROR` | 设置安装日志级别，默认 `INFO`。 |

Snipaste 从[官方网站](https://www.snipaste.com/)提供的 [macOS 下载地址](https://dl.snipaste.com/mac)获取 DMG。应用均复用[原生 macOS 安装流程](#chrome-iterm)，无需 Homebrew，校验应用身份与官方签名后安装到 `/Applications`，不可写时使用 `~/Applications`。已有应用验证后复用；不自动升级或启动应用。Snipaste 首次截图所需的系统权限由用户在 macOS 中授权。

Blender 固定使用[官方 5.2.2 LTS Apple Silicon DMG](https://download.blender.org/release/Blender5.2/blender-5.2.2-macos-arm64.dmg)，对照[官方 SHA-256](https://download.blender.org/release/Blender5.2/blender-5.2.2.sha256)校验后才挂载，再检查版本、开发者签名和 Gatekeeper 公证。已有 Blender 验证后保留，不覆盖或降级。Intel Mac 上显式选择 Blender 会在安装任何选项前报错；此版本未实现 Intel 安装。

OBS Studio 使用[官方 33.1.0 macOS DMG](https://github.com/obsproject/obs-studio/releases/tag/33.1.0)，Apple Silicon 和 Intel 分别校验 SHA-256 `c881f919b9f5e44f5021828828f519ee7d08f4a1b3bf86a42c5495f306aa33a2` 与 `44f0ffbff2dab3c8f77360498943d6fcb7c608a9f501298dc10e55727794dfa3`，再检查 `com.obsproject.obs-studio`、版本、可执行文件、Wizards of OBS LLC Team ID `2MMRE5MTB8` 和 Gatekeeper 公证。已有 OBS Studio 验证后保留，不自动升级或启动。

按选择顺序逐个安装；遇到错误立即停止，已完成的安装保留，再次运行会验证并复用。非 macOS 系统在任何安装前报错，即使只选择 Chrome。

## OBS Studio {#obs}

```bash
chatup macos --app obs --dry-run -I
chatup macos --app obs -I
```

OBS Studio 支持 macOS 13 及以上版本。ChatUp 按 Apple Silicon 或 Intel 选择[官方 OBS Studio 33.1.0 DMG](https://github.com/obsproject/obs-studio/releases/tag/33.1.0)，校验对应架构的 SHA-256、bundle ID `com.obsproject.obs-studio`、版本、可执行文件、Wizards of OBS LLC Team ID `2MMRE5MTB8` 和 Apple 公证。安装使用 macOS 原生工具，无需 Homebrew 或 sudo。

ChatUp 安装 `OBS.app` 到 `/Applications`，不可写时改用 `~/Applications`。有效的已有安装会验证后复用，无效应用会保留并报错。命令不会自动升级、启动或授予屏幕录制、摄像头和麦克风权限。

## Remotion 视频项目 {#remotion}

`chatup remotion PROJECT_DIR` 创建 Remotion 4.0.530 / React 19.1.0 项目，附带可渲染的 3 秒 720p 示例和完整 npm 锁文件。需要已有 Node.js >=18.12、npm >=9；安装前检查，不替换系统运行环境。

```bash
chatup remotion ./my-video --dry-run -I
chatup remotion ./my-video -I
chatup remotion ./my-video -I  # 再次验证已有项目，不覆盖源码
chatup remotion ./my-video --browser-executable /path/to/chrome -I
cd my-video
npm run studio
npm run render -- --browser-executable='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
```

终端中省略目录会询问，默认建议当前目录下的 `remotion-video`；显式目录直接执行。`-i` 强制询问，`-I` 禁止询问；无终端或 `CHATARCH_AUTO_PROMPT=0` 时缺少目录会报错。`--dry-run` 只预览，不运行 Node/npm、不联网、不创建目录。`--log-level` 支持 `DEBUG|INFO|WARNING|ERROR`，默认 `INFO`。

首次安装在目标目录旁暂存模板并执行 `npm ci --ignore-scripts --include=optional --no-audit --no-fund`，验证四个直接依赖版本后才移入目标路径。依赖仅安装到项目，不运行依赖生命周期脚本；失败时清理暂存目录。已有无关目录、文件和目标符号链接会被拒绝。ChatUp 通过 `.chatup-remotion.json` 识别自己创建的项目；再次运行只验证，不重装依赖或修改用户源码。依赖被修改或缺失时返回错误，用户可在项目中自行修复，不会自动覆盖。

初始化检测已安装的 Chrome/Chromium，或接受 `--browser-executable PATH`，并输出使用该浏览器的渲染命令。不启动 Studio、不下载浏览器；没有本机浏览器时仍可创建项目，并提示先用 `chatup chrome` 安装。直接运行不带浏览器参数的 Remotion render 可能由 Remotion 下载浏览器。macOS 可先运行 `chatup macos --app chrome --app blender` 准备桌面工具；Remotion 项目应放在自己的项目目录。

真实安装与 MP4 渲染已在 Apple Silicon macOS、Node 24.21.0、npm 11.19.0 验证；其他系统使用相同的 Node/npm 项目流程，原生安装与渲染尚未逐个平台实测。

## Chrome、Snipaste 与 iTerm2 {#chrome-iterm}

`chatup chrome` 安装普通 Google Chrome；`chatup snipaste` 在 macOS 或 Windows 安装 Snipaste；`chatup iterm` 安装 iTerm2，且仅限 macOS。

| 系统 | Chrome 安装路径 | Snipaste | iTerm2 |
| --- | --- | --- | --- |
| macOS Intel / Apple Silicon | Google 官方 universal stable DMG，无需 Homebrew | Snipaste 官方 DMG | iTerm2 官方 stable ZIP |
| Windows | WinGet 精确选择 `Google.Chrome.EXE`，当前用户 silent 安装 | WinGet 精确选择 `liule.Snipaste`，silent 安装 | 不支持，返回错误 |
| Linux x86_64 | 官方 stable DEB（apt-get）或 RPM（dnf/yum/zypper） | 不支持，返回错误 | 不支持，返回错误 |
| Linux ARM / 其他系统 | 明确返回不支持错误 | 不支持，返回错误 | 不支持 |

```bash
chatup chrome
chatup snipaste
chatup iterm
chatup chrome --dry-run
chatup snipaste --dry-run
chatup iterm --dry-run
chatup chrome --sudo --yes   # Linux 允许 sudo 并自动确认包安装
chatup chrome --yes          # Windows 明确接受来源和包协议
chatup snipaste --yes        # Windows 明确接受来源和包协议
```

三个命令支持 `--log-level DEBUG|INFO|WARNING|ERROR`；没有必填参数，不会触发补参交互。`--dry-run` 只检查本机平台/路径并打印计划，不联网、不执行安装程序、不写目录。

macOS 优先复用 `/Applications` 或 `~/Applications` 中已有的应用，否则安装到可写的 `/Applications`，不可写时回退到 `~/Applications`。下载后校验 bundle ID、版本、可执行文件和最低 macOS 版本；暂存复制时排除资源叉与扩展属性，保留 quarantine 信息，再对暂存应用执行严格、递归的官方 Developer ID 签名验证，成功后才原子移入目标位置。这可处理 Chrome 官方 DMG 自带的 Finder 元数据，无需修改只读镜像或放宽签名检查。已有异常应用会报错，不覆盖；不会自动升级、启动、登录或更改默认浏览器/终端。安装缓存暂存于 `~/.chatarch/cache/desktop`（遵循 `CHATARCH_HOME`），完成后清理并卸载 DMG。

Linux 需要对应系统包管理器；普通用户必须显式提供 `--sudo`，否则安装前返回操作提示，root 可直接安装。包管理器负责依赖和系统要求，安装后回读 `google-chrome --version`。Windows 安装需要 [WinGet](https://aka.ms/getwinget)，安装前后按精确包 ID 回读 `Google.Chrome.EXE` 或 `liule.Snipaste`，不自动升级已有应用。Chrome 使用带版本号的官方 EXE，保留 WinGet 哈希校验，避免浮动 MSI 下载地址与清单不同步；安装后还会验证 `chrome.exe` 的有效 Google LLC 签名、产品身份及版本。标准用户或系统目录中已有的有效 Chrome 可直接复用，无需重新安装；无效程序或仅有登记记录而缺少程序时返回错误。

这些桌面安装入口不写 CFT/ChromeDriver/Playwright metadata、浏览器 profile 或 Cookie。自动化制品继续使用各自的独立 backend。

来源：[Google Chrome](https://www.google.com/chrome/)、[Snipaste](https://www.snipaste.com/)、[iTerm2 下载](https://iterm2.com/downloads.html)。

## 微信输入法 {#wetype}

```bash
chatup wetype --dry-run
chatup wetype
```

`chatup wetype` 仅支持 macOS Intel 和 Apple Silicon，使用[微信输入法官网](https://z.weixin.qq.com/)的 [InstallInfo](https://download.weread.qq.com/app/wxkb/mac/3.0.0/install_info_3.0.0_670.json) 提供的官方 universal 3.0.0（build 670）ZIP，无需 Homebrew。支持 `--dry-run` 和 `--log-level DEBUG|INFO|WARNING|ERROR`；预览不联网、不执行进程、不写目录。

先检查 `/Library/Input Methods/WeType.app` 和 `~/Library/Input Methods/WeType.app`；已有有效安装验证后复用，保留较新版本。首次安装到可写的系统 Input Methods 目录，否则使用当前用户的同名目录，无需 sudo。校验 bundle ID `com.tencent.inputmethod.wetype`、版本、可执行文件、最低 macOS 要求、腾讯 Team ID `88L2Q4487U` 的 Developer ID 签名与 Gatekeeper 公证，再暂存复制并原子移入目标。异常已有安装不会被覆盖。下载缓存遵循 `CHATARCH_HOME`，完成或失败后清理。

安装后在「系统设置 → 键盘 → 文本输入 → 编辑 → +」中添加微信输入法（简体中文）；未出现时可注销后重新登录。默认按住 `Fn` 说话、松开结束；`Fn + 空格` 启动连续输入、按任意键结束。在「微信输入法设置 → 语音输入」中可自定义快捷键，首次使用需按系统提示授权麦克风。命令只安装并显示这些提示，不自动启动、选择输入法、授权或修改快捷键，也不加入 `chatup macos` 的默认应用集合。Windows/Linux 当前返回明确的不支持错误。

## 豆包电脑版 {#doubao}

```bash
chatup doubao --dry-run
chatup doubao
```

`chatup doubao` 支持 macOS 12+ 的 Apple Silicon 和 Intel Mac，使用[豆包官网](https://www.doubao.com/download)的[更新配置 API](https://www.doubao.com/service/settings/v3/?device_platform=web&brand=doubao&aid=582465) 提供的官方 2.34.6 DMG。版本固定：`arm64` / `aarch64` 使用 Arm64 包，`x86_64` / `amd64` 使用 X64 包，无需 Homebrew。支持 `--dry-run` 和 `--log-level DEBUG|INFO|WARNING|ERROR`；预览只读取本机平台和路径，不联网、不执行进程、不写目录。其他系统、架构或低于最低要求的 macOS 在下载前报错。

先检查 `/Applications/Doubao.app` 和 `~/Applications/Doubao.app`，验证并复用已有安装，包括较新版本；无效应用或断开的符号链接会报错，不覆盖，也不会通过另装用户目录来绕过异常系统应用。首次安装到可写的 `/Applications`，否则使用 `~/Applications`，无需 sudo。校验 bundle ID `com.bot.pc.doubao`、版本、可执行文件、最低 macOS 要求、Developer ID Team `96L78H6LMH` 的签名与 Gatekeeper 公证，再暂存复制并原子移入目标，最后回读验证。下载或校验失败时非零退出，保留已有应用，清理暂存文件并卸载 DMG；仍挂载的镜像会保留缓存并提示路径，避免递归清理挂载内容。

缓存使用 `~/.chatarch/cache/desktop`（遵循 `CHATARCH_HOME`）；豆包应用数据仍由应用按原生目录管理。命令不自动升级、启动、登录、授权或设置开机启动，也不把豆包加入 `chatup macos` 默认集合。

## UU 远程 {#uuremote}

```bash
chatup uuremote --dry-run
chatup uuremote --sudo
```

macOS 11+ Apple Silicon/Intel 使用[UU 官网](https://uuyc.163.com/)的[官方安装 API](https://api.nrd.nie.163.com/api/v1/release/dl/4?channel=gwqd) 下载 4.46.0 pkg。首次安装必须显式 `--sudo`（或以 root 执行），因为官方包写入 `/Applications/UURemote.app`、系统 LaunchAgent/Daemon 和命令行链接，并会启动应用；不能使用用户应用目录替代。下载先校验固定 SHA-256，再验 Apple Developer ID Installer Team `PU9BNSBJW7` 与公证，通过系统 Installer 安装，最后验证 app bundle 签名、版本和 Gatekeeper。已安装应用只验证复用，不降级或覆盖；若仅有孤立 receipt/旧服务则拒绝覆盖并提示人工处理。官网发布新包时固定 SHA-256 不一致会安全失败，需更新 ChatUp 的版本和摘要。命令不登录、不代授 macOS 辅助功能或录屏权限，也不启用被控；这些步骤需用户自行确认。

## CC Switch {#cc-switch}

```bash
chatup cc-switch --dry-run
chatup cc-switch
chatup all --only cc-switch --dry-run -I
```

运行 `chatup cc-switch --dry-run` 可离线预览安装计划，不下载、不启动子进程、不写入文件。用 `--log-level DEBUG|INFO|WARNING|ERROR` 选择日志级别。Linux、不支持的 CPU 架构和低于 12.0 的 macOS 会在下载前报错。

**Windows x64 / ARM64**

`chatup all --only CC-SWITCH --dry-run -I` 也会显示同一份离线计划，包括已安装的版本和路径（如有）、对应架构的 MSI 地址、固定 SHA-256 和安装命令。

ChatUp 先检查当前用户注册表 `HKCU\Software\ccswitch\CC Switch` 记录的安装目录，再检查 `%LOCALAPPDATA%\Programs\CC Switch`、`%LOCALAPPDATA%\CC Switch` 和 Program Files 下的常用目录。它只读检查 `cc-switch.exe` 的产品名、公司名和版本，验证通过后直接复用，保留现有版本。若发现残缺安装或无法验证的文件，命令报错并保留原文件。

仅在未安装时下载 [官方 4.0.59 MSI](https://github.com/farion1231/cc-switch/releases/tag/v4.0.59)，x64 使用 `CC-Switch-v4.0.59-Windows.msi`，ARM64 使用 `CC-Switch-v4.0.59-Windows-arm64.msi`。校验 SHA-256 后，ChatUp 确认应用仍未安装，执行 `msiexec.exe /i <MSI> /qn /norestart`，再检查可执行文件和版本。返回码 `3010` 表示需要重启，ChatUp 会提示用户，不会自动重启。

**macOS 12+**

Apple Silicon 和 Intel Mac 直接使用 [官方 4.0.58 Universal DMG](https://github.com/farion1231/cc-switch/releases/tag/v4.0.58)（`CC-Switch-v4.0.58-macOS.dmg`），无需 Homebrew。

先检查 `/Applications/CC Switch.app` 与 `~/Applications/CC Switch.app`，验证并复用已有有效安装（包括更新版本）；无效应用或断开的符号链接会报错且不覆盖。首次安装到可写的 `/Applications`，否则回退到 `~/Applications`，无需 `sudo`。下载后依次校验固定 SHA-256（`7675b661c2d4d519ae762e3b070e3dedb71b367172eb8d2b571365ff42b4b536`）、bundle ID `com.ccswitch.desktop`、版本 `4.0.58`、可执行文件、Developer ID Team `R8UR22V2F9` 签名与 Apple 公证（Gatekeeper），暂存复制并原子移入目标后再回读验证。失败时非零退出、保留已有应用、清理暂存并卸载镜像。

**两个平台的共同约定**

命令不启动 CC Switch、不登录账号，也不更改服务商、代理或故障转移设置。`chatup windows` 和 `chatup macos` 均不默认安装 CC Switch。

也可以在 Python 中预览安装计划。

```python
from chatup.setup.desktop import plan_desktop_install, setup_desktop_app

plan = plan_desktop_install("cc-switch")
result = setup_desktop_app("cc-switch", dry_run=True)
# 确认安装时可调用 setup_desktop_app("cc-switch")
```

计划含 `app`、`platform`、`url`、`path` 和验证要求；安装结果另含 `status`（`planned` / `already_installed` / `installed`）与 `verified`，验证成功时包含 `version` 和 `binary`。失败抛出 `RuntimeError`，CLI 非零退出。

## T3 Code {#t3code}

```sh
chatup t3code --dry-run
chatup t3code
chatup t3code desktop --dry-run
chatup t3code cli --dry-run
chatup all --only 't3code desktop' --dry-run -I
```

执行 `chatup t3code` 即可在 macOS 或 Windows 上安装桌面版，在 Linux 上安装独立命令行。`--dry-run` 放在子命令前后均可离线预览。`chatup all --list` 会按本机支持情况列出可选项。

- **macOS 13 及以上**。桌面版按 Apple 芯片或 Intel 选择[官方 0.1.16 镜像](https://github.com/pingdotgg/t3code/releases/tag/v0.1.16)。挂载前核对 SHA-256，安装前验证应用标识 `com.t3tools.t3code`、版本、可执行文件、T3 Tools 签名（`ARK85ZXQ4Z`）和公证。优先安装至 `/Applications/T3 Code (Beta).app`，无写权限时放到 `~/Applications`。
- **Windows x64 和 ARM64**。桌面版通过 WinGet 精确匹配 `T3Tools.T3Code`。仅在接受软件包及来源协议时传入 `--yes`。
- **命令行**。在 Apple 芯片 Mac 和 Linux x64/arm64 上，`chatup t3code cli` 使用官方 0.1.16 安装脚本，安装后回读 `~/.local/bin/t3 --version`。Intel Mac 可从桌面版获得自带的命令行。

首次打开桌面版后，可在项目目录运行 `t3 app .`。安装器复用已有有效安装，遇到异常文件会保留并报错。登录及启动服务由用户自行操作。详见[官方安装指南](https://t3.codes/docs/install)。

## Gemini CLI 与桌面应用 {#gemini}

```bash
chatup gemini cli --dry-run
chatup gemini cli
chatup gemini desktop --dry-run
chatup gemini desktop
chatup all --only 'gemini cli' --only 'gemini desktop' --dry-run -I
```

`chatup gemini cli` 安装 Google 官方 npm 包 `@google/gemini-cli`，提供 `gemini` 命令，支持 macOS、Linux、Windows，需要 Node.js 20+。使用 ChatUp 的共享 Node/npm 运行时：POSIX 缺少合格 Node 时提示先运行 `chatup nodejs`；Windows 可按现有运行时规则在 ChatArch home 内安装官方便携 Node。通过 `npm install -g @google/gemini-cli` 安装当前稳定版，并成功回读 `gemini --version` 才报告完成。已有有效 Gemini CLI 直接验证并复用，不主动升级、不写入认证或模型设置。登录由用户在首次使用时完成。

已有 `gemini` 启动入口还需验证其官方 `@google/gemini-cli` 包身份，支持其他 npm 或 Homebrew 安装前缀；无法识别的同名包装程序会保留并报错。成功要求 `gemini` 在所选 Node 运行环境的 PATH 中可调用。若包已安装但启动入口缺失或不可达，命令会保留包并给出修复提示；按提示使用 `npm install -g @google/gemini-cli` 修复缺失入口，或将对应 bin 目录加入 PATH 后重试。

`chatup gemini desktop` 从 [Google 官方桌面下载页](https://gemini.google/desktop/)的稳定入口 `https://gemini.google/download/mac/` 下载原生 `Gemini.app`，支持 macOS 15+ Apple Silicon（`arm64` / `aarch64`）。下载入口随官方版本更新，不在 ChatUp 固定应用版本。Intel Mac、Linux 和 Windows 不由此安装入口自动化；Windows 用户可使用[官方下载页](https://gemini.google/desktop/)。其他系统、架构或过旧 macOS 在下载前报错。支持 `--log-level DEBUG|INFO|WARNING|ERROR`。

Desktop 优先安装到可写的 `/Applications/Gemini.app`，否则使用 `~/Applications/Gemini.app`，无需 Homebrew。验证 bundle ID `com.google.GeminiMacOS`、可执行文件、版本、最低 macOS、Google Developer ID Team `EQHXZ8M8AV` 的严格签名与 Gatekeeper 公证；暂存副本验证后原子移入，再回读已安装应用。复用有效已有应用，包括较新版本；无效应用和断开的符号链接会保留并报错。临时下载遵循 `CHATARCH_HOME`，位于 `~/.chatarch/cache/desktop`，结束后清理并卸载 DMG；无法卸载的镜像保留缓存。安装器不自动启动、登录、授权或添加启动项，也不加入 `chatup macos` 默认集合。

两个子命令都支持离线 `--dry-run`，不下载、不运行进程、不写安装缓存；`chatup all` 按本机支持情况分别列出 `gemini cli` 与 `gemini desktop`。Gemini app / `@google/gemini-cli`（`gemini`）和 [Antigravity App / `agy`](#antigravity) 是不同产品，各自安装与配置；此入口不共享或迁移两者认证、运行时与设置。

来源：[Gemini Desktop](https://gemini.google/desktop/)、[Gemini CLI 官方安装说明](https://geminicli.com/docs/get-started/installation/)。

## Antigravity CLI 与桌面应用 {#antigravity}

```bash
chatup antigravity cli --dry-run
chatup antigravity cli
chatup antigravity cli --install-dir "$HOME/tools/bin"
chatup antigravity desktop --dry-run
chatup antigravity desktop
chatup all --only 'antigravity cli' --only 'antigravity desktop' --dry-run -I
```

`chatup antigravity cli` 安装 Google 官方 Antigravity CLI（`agy`），支持 macOS、Linux、Windows 的 x64/arm64。macOS/Linux 下载并运行官方 `https://antigravity.google/cli/install.sh`；Windows 使用 `https://antigravity.google/cli/install.ps1` 和 PowerShell。默认位置为 `~/.local/bin/agy`，Windows 为 `%LOCALAPPDATA%\agy\bin\agy.exe`；`--install-dir PATH` 可自定义。临时 bootstrapper 放入有效 ChatArch home 的 `cache/antigravity/install-*/`，执行后清理。官方安装器负责选择当前版本、按 manifest 校验 SHA512 和配置用户 shell/PATH；其自身缓存与更新行为仍由官方 CLI 管理。已有目标只校验 `--version` 并复用，不覆盖或主动升级；无效已有目标会报错。安装后必须成功读回版本才报告完成。账户登录和首次交互配置由用户完成。

`chatup antigravity desktop` 安装 **Antigravity App**，使用[官方下载页](https://antigravity.google/download)公布的固定 2.36.0 DMG，而非另一个 Antigravity IDE 下载。支持 macOS 13+：`arm64` / `aarch64` 选择 `darwin-arm`，`x86_64` / `amd64` 选择 `darwin-x64`，地址为 `https://storage.googleapis.com/antigravity-public/antigravity-hub/2.36.0-5596661662220288/<平台>/Antigravity.dmg`。Windows/Linux Desktop 当前请使用官方下载页；此命令在不支持的平台、架构或 macOS 版本上于下载前报错。支持 `--log-level DEBUG|INFO|WARNING|ERROR`。

Desktop 优先安装到可写的 `/Applications/Antigravity.app`，否则使用 `~/Applications/Antigravity.app`，无需 Homebrew。检查 bundle ID `com.google.antigravity`、版本、可执行文件、最低 macOS、Google Developer ID Team `EQHXZ8M8AV` 的严格签名与 Gatekeeper 公证；暂存校验后原子移入并回读。验证并复用已有有效应用，包括较新版本；无效应用或断开的符号链接会保留并报错。临时下载使用 `~/.chatarch/cache/desktop`（遵循 `CHATARCH_HOME`），结束后清理并卸载 DMG。失败时非零退出，不覆盖已有应用；仍挂载的镜像会保留缓存。不自动启动、登录、授权或改启动项，不加入 `chatup macos` 默认集合。

两个子命令的 `--dry-run` 均离线，只显示计划，不下载、不运行进程、不创建安装缓存；`chatup all` 按本机支持范围分别提供 `antigravity cli` 与 `antigravity desktop`。CLI 使用最新官方发行版，Desktop 下载固定版本；这两个安装入口不提供主动覆盖升级。

同一台机器、同一系统用户下，Antigravity App 与 `agy` 使用统一登录；CLI 可通过操作系统安全钥匙串复用有效会话，通常无需分别登录。此行为属于 Antigravity 产品本身，不表示 Gemini app / `gemini` 共享其认证。见[官方认证说明](https://antigravity.google/docs/install/)。

来源：[官方安装说明](https://antigravity.google/docs/getting-started?tab=cli)、[官方下载页](https://antigravity.google/download)。

## ChatGPT 桌面应用 {#chatgpt-desktop}

`chatup chatgpt` 安装官方新版 ChatGPT 桌面应用，包含 Codex。它不是 `chatup codex`（Codex CLI），也不安装 ChatGPT Classic 或已弃用的 `codex-app`。

| 平台 | 安装来源 | 前提 |
| --- | --- | --- |
| macOS | 与 `codex app` 相同的 OpenAI 官方 DMG，按 Apple Silicon/Intel 选择 | macOS 13+，无需 Homebrew 或 sudo |
| Windows | `winget install --id 9PLM9XGG6VKS --exact --source msstore` | PATH 中有 WinGet，允许访问 Microsoft Store |
| Linux | [官方 Linux preview 安装说明](https://learn.chatgpt.com/docs/linux/linux-app) | ChatUp 暂不自动化 Linux 安装，不执行 sudo、软件源配置或整机升级 |

```bash
chatup chatgpt --dry-run  # 只显示下载地址/路径或 Store 命令，不联网、不下载
chatup chatgpt            # 安装桌面应用
chatup chatgpt --yes      # Windows：明确接受 Microsoft Store 来源和包协议
```

macOS 的 Apple Silicon 使用 `https://persistent.oaistatic.com/codex-app-prod/Codex.dmg`，Intel 使用 `https://persistent.oaistatic.com/codex-app-prod/Codex-latest-x64.dmg`。下载并暂存官方 `ChatGPT.app`，复制时排除资源叉/Finder 元数据并保留 quarantine，验证 bundle ID `com.openai.codex`、可执行文件、版本、最低 macOS、OpenAI Developer ID Team `2DC432GLL2`、严格递归签名与 Gatekeeper 公证后才安装。优先使用可写的 `/Applications`，否则回退到 `~/Applications`。已有有效应用直接验证并复用，包括手动安装与更新版本；无效应用或 Classic 保留并报错。安装缓存暂存于 `~/.chatarch/cache/desktop`（遵循 `CHATARCH_HOME`），成功或失败后清理暂存并卸载 DMG。

Windows 使用非交互安装；首次安装若需要接受 Store 协议，请使用 `--yes`，macOS 上该标志不改变安装行为。缺少 WinGet 时返回安装指引。已有 Store 登记的安装会跳过，不自动升级（`--no-upgrade`）。

成功表示包管理器安装记录已经回读确认，不代表应用已启动或登录。应用目录、下载缓存和运行数据由 Homebrew/Microsoft Store 与官方应用管理，使用原生平台布局（macOS 通常为 `/Applications/ChatGPT.app`），而不是 ChatArch 服务目录。ChatUp 不写桌面应用登录态，不更改 Codex CLI 配置；安装后请手动打开 ChatGPT 并登录。

Python 调用不需要经由 CLI：

```python
from chatup.setup.chatgpt import plan_chatgpt_install, setup_chatgpt

plan = plan_chatgpt_install()  # 纯计划，不要求本机已有包管理器
result = setup_chatgpt(dry_run=True)
# 真正安装：setup_chatgpt(yes=True)
```

返回值含 `app`、`platform`、`manager`、`status`（`planned` / `already_installed` / `installed`）和 `verified`。macOS 计划另含 `url`、`path`、应用/开发者验证要求与 `method="macos"`，验证后包含 `version` 和 `binary`；Windows 保留 `package`、`command`、`verify_command`。失败或超时抛出 `RuntimeError`，CLI 非零退出；Windows 超时后先检查 Store 状态再重试。

来源：[OpenAI 下载页](https://chatgpt.com/download/)、[Codex 原生安装器](https://github.com/openai/codex/blob/main/codex-rs/cli/src/desktop_app/mac.rs)、[Windows 官方安装指引](https://learn.chatgpt.com/docs/windows/windows-app)。

## Codex 命令约定

`chatup codex` 配置 OpenAI Codex CLI（默认 `~/.codex/config.toml` 与 `~/.codex/auth.json`；设置 `CODEX_HOME` 时使用该原生配置目录）：

默认模型为 `gpt-5.6-terra`（GPT-5.6 Terra），仅在没有可用的模型配置时兜底。显式 `--model`、所选 OpenAI profile，以及未显式选择 profile 时的已有 Codex 配置、进程环境和 active profile 仍按原优先级生效；不会把用户已配置的模型强制覆盖成默认值。

- `-e, --env VALUE` 是凭据来源：`VALUE` 是文件路径时按 env 文件读取，否则按 ChatEnv `OpenAI` profile 名读取。
- 当 `-e PROFILE` 选择 ChatEnv profile 时，ChatUp 只读取这个显式 profile，不会从 active profile、既有 Codex 配置或进程环境变量回填缺失的 secret；profile 文件按无插值方式读取，包含 `${...}` 这类未解析变量会失败而不会回填进程环境。
- ChatEnv profile 名不能包含路径分隔符、`.` 或 `..`；如果要传文件路径，该路径必须真实存在。
- 如果显式 profile 缺少 `OPENAI_API_KEY`，非交互 setup 会失败，不会把另一个账号的 key 写进 Codex。
- 模型、provider 与 API 登录方式写入 `config.toml` 的 root-level `model`、`model_provider`、`forced_login_method = "api"`，provider 细节写入 `[model_providers.crs]`（包括 `requires_openai_auth = true`）；旧的 root-level `preferred_auth_method` 会被替换。API key 只更新 `auth.json` 的 root-level `OPENAI_API_KEY`。既有的其他配置表和认证 JSON 字段会保留，不会迁移或打印登录凭据。
- Codex CLI 0.144+ 要求 `wire_api = "responses"`；`chatup codex` 写出的 CRS/OpenAI-compatible provider 使用 responses wire API。
- 模型渠道要通过 Codex 本身验证，例如先 `chatup codex -e apple -I`，再 `codex exec ...`；只 curl API 成功不等于 Codex 路由可用。

常用形式：

```bash
chatup codex -e apple -I
chatup codex -e ~/.chatarch/envs/OpenAI/.env -I
chatup codex --api-key "$OPENAI_API_KEY" --base-url https://example.invalid/openai/v1 --model gpt-5.6-terra -I
```

## Windows 原生安装与边界

Windows 10/11 的独立 Python 环境准备请先使用 ChatUV bootstrap；`chatup` 本身需要 Python >=3.10。安装 ChatUp 后：

```powershell
chatup nodejs -I
chatup codex -e work -I
chatup opencode -e work -I
chatup cursor-agent --install-only -I
```

`chatup nodejs` 检测到已有 Node >=20/npm 时复用；缺少时下载官方 LTS Windows ZIP，校验 SHA-256，安全解压至有效 `CHATARCH_HOME` 下，并把受管 Node 与 npm prefix 写入当前用户 PATH（不改系统 PATH）。直接运行 Codex/OpenCode 等 npm 工具安装命令也会完成用户 PATH 写入，不必先执行 `chatup nodejs`。现有进程仅前置受管目录，保留 Python 和系统 PATH。运行时选择先排除无法调用 npm 的候选，再比较版本；新终端可读取持久化的用户 PATH。通过共享的 `node.exe + npm-cli.js` 运行 npm，避免直接执行 `npm.cmd` 造成路径/参数错误；Codex、OpenCode、Claude、CC Connect、Lark CLI、Playwright 和 Remotion 使用此共享能力。

Cursor Agent 使用官方 Windows PowerShell 安装器。该安装器会重建 `%LOCALAPPDATA%\cursor-agent`，因此目录已存在时 ChatUp 会拒绝执行安装器，保护原有数据。Hermes 使用 ChatArch fork 的 `install.ps1`，先检查主目录和安装路径，再非交互安装，默认不启动 gateway 或 WebUI。Windows 验收覆盖 CI 矩阵、受管 Node/Codex/OpenCode 安装和 Hermes 路径只读检查，不包括用户登录或模型请求。

`iterm`、`wetype`、`doubao` 和 `macos` 为 macOS-only，`zsh` 为 POSIX-only，`crs` 当前为 POSIX 服务路径；`glance` 当前只有 Linux amd64 release asset。Gitea、MySQL、Twikoo 和 NGINX 的 Windows 二进制/配置能力与 systemd service/start 分开，后者不宣称原生 Windows 可用。Discourse/Zulip 的 Docker 配置不是 Docker Desktop 服务验收。细分范围见 capability map。

## Cursor Agent 命令约定

`chatup cursor-agent` 面向 Cursor Agent CLI，而不是 Cursor IDE GUI：

- `--auth-json PATH` 复制包含 `accessToken` / `refreshToken` 的 Cursor `auth.json`；
- `--auth-env PATH` 从 env 文件读取 `CURSOR_ACCESS_TOKEN` 和 `CURSOR_REFRESH_TOKEN` 后写成 Cursor JSON；
- `-e, --env VALUE` 快速读取 Cursor 凭据：`VALUE` 是文件路径时按 env 文件读取，否则按 ChatEnv `CursorAgent` profile 名读取；
- `--env-profile NAME` 从 ChatEnv `CursorAgent` profile 读取 token 并写成 Cursor JSON；
- `--save-profile NAME` 把导入的 token 保存到 ChatEnv `CursorAgent` profile，不打印 secret 值；
- `--cli-config PATH` 复制 `~/.cursor/cli-config.json`；
- `--agent-state PATH` 复制 `~/.cursor/agent-cli-state.json`；
- `--api-key-env NAME` 仅把指定环境变量作为验证时的 `CURSOR_API_KEY`，不会把 secret 放进 argv；
- `--credential-store file-wrapper` 会写入不含 token 的 `cursor-agent` wrapper，在运行时从 `auth.json` 读取 token 并使用文件登录态，适合把 Linux `auth.json` 迁移到 macOS；
- 写入 Cursor 自身登录态/配置文件时会使用受限权限；ChatEnv `CursorAgent` profile 由 ChatEnv 自己的存储机制维护，ChatUp 不额外改 profile `.env` 权限。

常用形式：

```bash
chatup cursor-agent --install-only -I
chatup cursor-agent --auth-json ./auth.json --cli-config ./cli-config.json --agent-state ./agent-cli-state.json --credential-store file-wrapper -I
chatup cursor-agent -e ./cursor.env --credential-store file-wrapper -I
chatup cursor-agent --auth-env ./cursor.env --save-profile work --credential-store file-wrapper -I
chatup cursor-agent -e work --credential-store file-wrapper -I
```

## 本地服务

| 命令 | 当前能力 |
|---|---|
| `chatup gitea` | 从 `ChatArch/gitea` Release assets 安装 ChatArch Gitea；默认跟随 latest，可选生成 ChatTea-compatible `app.ini` 和 user-level systemd service。 |
| `chatup glance` | 安装并初始化已校验的 `ChatArch/glance` Linux amd64 本地运行时；不启动服务或写入凭据。 |
| `chatup discourse` | 准备 `~/.chatarch/discourse` 下的 Discourse Docker/app.yml 布局，并从 ChatEnv 读取 `DISCOURSE_ADMIN_USERNAME`、`DISCOURSE_ADMIN_EMAIL`、`DISCOURSE_ADMIN_PASSWORD` 写入受限权限的 `secrets/admin.env`。 |
| `chatup zulip` | 准备 `~/.chatarch/zulip` 下的 Zulip Docker Compose、bind-mount 数据目录和 secret files，并从 ChatEnv 读取 `ZULIP_ADMIN_USERNAME`、`ZULIP_ADMIN_EMAIL`/`ZULIP_ADMIN_MAIL`、`ZULIP_ADMIN_PASSWORD`。 |
| `chatup mysql` | 安装并准备 ChatData-compatible user-level MySQL runtime、实例目录、`my.cnf` 和可选 user-level systemd service。 |
| `chatup twikoo` | 从 `twikoojs/twikoo` Release assets 安装 Twikoo 二进制，并准备多实例目录、实例 env、实例级 `bin/twikoo` 和可选 user-level systemd service。 |
| `chatup nginx` | 准备 `~/.chatarch/nginx` 下的 user-level NGINX runtime/config/log/run/temp 布局，也可生成 reverse-proxy、HTTPS proxy、WebSocket proxy、static root 和 redirect 模板。 |
| `chatup crs` | 安装本地 Claude Relay Service，准备 Redis、配置、secret、admin SPA 和 smoke check。 |

## 工作区

| 命令 | 当前能力 |
|---|---|
| `chatup workspace` | 初始化 ChatArch 人类-AI 协作 workspace。 |

## 浏览器制品 backend 约定

`chatup chrome` 安装普通桌面浏览器。自动化制品仍由独立 backend 管理：

- `chatup chrome-for-testing` 管理真正可启动的 Google Chrome for Testing 浏览器，默认 home 为 `~/.chatarch/chrome-for-testing`；
- `chatup chromedriver` 管理 ChromeDriver WebDriver server，默认 home 为 `~/.chatarch/chromedriver`；
- `chatup playwright` 管理精确 Playwright package 与 Playwright Chromium，默认 home 为 `~/.chatarch/playwright`；
- Chrome for Testing 与 ChromeDriver 各自提供完整制品生命周期；Playwright 仅提供本任务实际使用的 `install/path/doctor`；
- `Chrome for Testing` 中的 Testing 是官方制品名，不是用户 CLI 的 `test` 操作；
- `chromium` 尚无已验证 provider，因此不注册命令；
- 安装使用官方 HTTPS manifest、可选 SHA-256、受限 ZIP 解压、`installation.json` 和原子目录替换；
- `remove` 需要 `--yes`，`gc` 默认 dry-run，apply 同时需要 `--yes`；
- 不修改系统 Chrome、不创建 Profile/Cookie，也不管理账号或扩展。

```bash
chatup chrome-for-testing install --channel stable -I
chatup chrome-for-testing path 145.0.7632.6 -I
chatup chromedriver install --match-cft-version 145.0.7632.6 -I
chatup chromedriver doctor 145.0.7632.6 --output json -I
chatup playwright install 1.61.1 --output json -I
chatup playwright path 1.61.1 -I
```

完整子命令、ChatStyle 行为和 Python contract 见 [CLI 树](cli-tree.md)。

## Gitea 命令约定

`chatup glance` 裸命令就是安装入口：默认解析 `ChatArch/glance` 最新稳定维护版，也可用 `--version chatarch-vMAJOR.MINOR.PATCH` 严格固定版本。当前发布矩阵仅含 Linux amd64；安装前会拒绝其他平台。安装器只下载对应归档、`SHA256SUMS`、`BUILDINFO.txt`，验证归档与 BUILDINFO 摘要、tag、source SHA、平台和二进制原始版本，再由 ChatGlance portable API 安全解包并初始化 loopback 配置。

```bash
chatup glance
chatup glance --version chatarch-v0.2.1 --runtime-home ~/.chatarch/glance -I
chatup glance --dry-run
```

结果会打印 binary、config 和精确原生启动命令。安装器不自动启动/启用服务或建立公网入口，不生成认证 fixture/明文密码。重复执行只复用精确 provenance；保留 config、pages、notes、data、accounts 和 timers。已有版本不匹配或来源不可验证时拒绝替换，请显式使用原生 `chatglance runtime update`。

`chatup gitea` 对齐 ChatTea 的本地 Gitea 布局：

- 默认 release：`latest`，从 `ChatArch/gitea` 最新 GitHub Release 解析。
- 默认 binary：`~/.chatarch/chattea/bin/gitea`。
- 默认 work path：`~/.chatarch/chattea/gitea`。
- 可选 `--init` 会生成 `custom/conf/app.ini`，权限为 `0600`。
- 可选 `--service` 会写入 user-level systemd service。
- Gitea 默认监听 `127.0.0.1:3000`，公网或本地域名入口交给 NGINX/public-entry 层。

常用形式：

```bash
chatup gitea --force
chatup gitea --init --service --base-url http://127.0.0.1:3000
chatup gitea --init --database-backend mysql --database-host ~/.chatarch/chatdata/instances/mysql/default/run/mysql.sock
```

## Discourse / Zulip 命令约定

`chatup discourse` 和 `chatup zulip` 面向 ChatArch 社区服务安装，不在命令输出中打印管理员密码。管理员凭据统一来自 ChatEnv：

```text
DISCOURSE_ADMIN_USERNAME
DISCOURSE_ADMIN_EMAIL
DISCOURSE_ADMIN_PASSWORD
ZULIP_ADMIN_USERNAME
ZULIP_ADMIN_EMAIL      # 或兼容 ZULIP_ADMIN_MAIL
ZULIP_ADMIN_PASSWORD
```

常用形式：

```bash
chatup discourse -e discourse-prod --hostname discourse.public.wzhecnu.cn
chatup discourse -e ./discourse-admin.env --clone --force
chatup zulip -e zulip-prod --external-host zulip.public.wzhecnu.cn --port 3095
chatup zulip -e ./zulip-admin.env --pull --start
```

默认行为：

- `chatup discourse` 准备 `~/.chatarch/discourse`、`docker/containers/app.yml`、`shared/standalone` 和 `secrets/admin.env`；`--clone` 才 clone/update `discourse_docker`。
- `chatup zulip` 准备 `~/.chatarch/zulip/compose/compose.yaml`、`data/` bind mounts、`secrets/` secret files 和 `secrets/admin.env`；`--start` 才执行 Docker Compose。
- Zulip Compose 默认只绑定 `127.0.0.1:3095:80`，不抢主机 `25/80/443`；public/local 入口仍交给外层 NGINX/public-entry。
- `ZULIP_ADMIN_MAIL` 只作为 `ZULIP_ADMIN_EMAIL` 的兼容别名；优先使用 `ZULIP_ADMIN_EMAIL`。

## MySQL 命令约定

`chatup mysql` 复用 ChatData 第一版 no-sudo runtime 模型：

- 默认 MySQL 版本：`8.4.6`。
- 默认 home：`~/.chatarch/chatdata`。
- 默认实例：`default`。
- 默认端口：`3307`。
- 默认绑定：`127.0.0.1`。
- 默认会下载 runtime、初始化实例目录、生成 `my.cnf` 并写入 user-level systemd service，但不会启动服务。
- `--smoke` 和 `--database` 需要 `--start`，避免在未启动服务时延迟失败。

常用形式：

```bash
chatup mysql
chatup mysql --start --smoke
chatup mysql --start --database gitea
chatup mysql --home ~/.chatarch/chatdata --name default --port 3307
```

## Twikoo 命令约定

`chatup twikoo` 面向 Twikoo 评论服务的 no-Docker、多实例安装：

- 默认 Twikoo 版本：`1.7.15`。
- 默认 repo：`twikoojs/twikoo`。
- 默认 home：`~/.chatarch/twikoo`。
- 默认实例：`chatblog`。
- 默认端口：`8892`。
- 默认绑定：`127.0.0.1`。
- 默认会下载 release 二进制、初始化实例目录、生成 `env/twikoo.env` 并写入 user-level systemd service，但不会启动服务。
- 每个实例都通过 `instances/<name>/bin/twikoo` 启动，并让 `bin/.env` 指向该实例自己的 `env/twikoo.env`；不要让多个实例直接共享 runtime 目录旁边的 `.env`。
- local/public 域名入口仍由 NGINX/public-entry 管理。

常用形式：

```bash
chatup twikoo --name chatblog --port 8892
chatup twikoo --name chatblog --port 8892 --start --smoke
chatup twikoo --home ~/.chatarch/twikoo --name another-blog --port 8893 --no-start
```

## NGINX 命令约定

`chatup nginx` 默认准备 user-level NGINX，而不是修改系统 NGINX：

- 默认 home：`~/.chatarch/nginx`。
- 默认 binary：复制已有 `nginx` 到 `~/.chatarch/nginx/bin/nginx`；如系统 PATH 中没有 `nginx`，可用 `--binary PATH` 指定已有二进制。
- 默认 config：`~/.chatarch/nginx/conf/nginx.conf`。
- 默认 logs/run/temp：`~/.chatarch/nginx/logs`、`~/.chatarch/nginx/run`、`~/.chatarch/nginx/temp`。
- 默认站点目录：`~/.chatarch/nginx/conf/sites-available` 和 `~/.chatarch/nginx/conf/sites-enabled`。
- 默认监听：`127.0.0.1:8080`。
- 默认写入 user-level systemd service；不会写 `/etc/nginx`，不会重载系统服务。

```bash
chatup nginx
chatup nginx --home ~/.chatarch/nginx --binary /usr/sbin/nginx --port 8080
chatup nginx --start --smoke
```

`chatup nginx` 也保留模板生成模式：

```bash
chatup nginx --list
chatup nginx proxy-pass ./gitea-local.conf --set SERVER_NAME=gitea.local.example.invalid --set PROXY_PASS=http://127.0.0.1:3000
chatup nginx websocket-proxy ./ws.conf --set SERVER_NAME=ws.local.example.invalid --set PROXY_PASS=http://127.0.0.1:3000
chatup nginx static-root ./site.conf --set SERVER_NAME=site.local.example.invalid --set ROOT_DIR=/srv/site
```

## CRS 命令约定

`chatup crs` 的默认目标是本地开发环境：

- 默认安装目录：`~/.chatarch/crs/local`
- 默认 CRS 端口：`12392`
- 默认 Redis 端口：`6379`
- secret 文件：写入安装目录下的 `.local-secrets.env`，并使用受限权限。
- 默认会启动服务并运行 smoke check。

常用形式：

```bash
chatup crs --install-dir ~/.chatarch/crs/local --port 12392 --redis-port 6379
chatup crs --no-start --no-smoke
```
