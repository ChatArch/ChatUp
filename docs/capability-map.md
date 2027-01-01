# ChatUp CLI 能力地图

这篇文档是当前 ChatUp CLI 的简明能力地图，用来校对哪些机器初始化、本地服务和 Agent 工具链流程已经有一等命令，哪些边界仍应交给对应项目或系统运维层。

更完整的参数、默认路径和命令约定见 [命令参考](commands.md)。从空机器开始的操作路径见 [快速开始](quickstart.md)。

## 顶层命令

```text
chatup
|-- doctor      # 检查 ChatUp 是否可调用
|-- setup       # 安装或复用 uv，准备带 pip 的 Python 环境
|-- uv          # 安装 uv，并创建默认 ChatArch Python 运行环境
|-- workspace   # 初始化 ChatArch workspace scaffold
|-- nodejs      # 安装默认 LTS Node.js（POSIX 用 nvm，Windows 用 ChatArch 便携 ZIP）
|-- docker      # 检查 Docker 环境，并提示 sudo 配置
|-- zsh         # 配置 zsh / oh-my-zsh / 插件 / alias
|-- chrome              # 按当前系统安装普通 Google Chrome
|-- snipaste            # 在 macOS 或 Windows 安装 Snipaste
|-- iterm               # 安装 iTerm2（仅限 macOS）
|-- wetype              # 安装微信输入法（仅限 macOS）
|-- doubao              # 安装豆包电脑版（仅限 macOS）
|-- uuremote            # 安装 UU 远程（仅限 macOS）
|-- cc-switch           # 安装 CC Switch 官方 Windows MSI 或 macOS DMG
|-- all                 # 按系统筛选并复选完整命令树
|-- linux               # 通过 APT 选择并安装 Ubuntu 或 Debian 常用软件
|-- macos               # 勾选 macOS 应用，Apple Silicon 可选 Blender，OBS Studio 可选
|-- windows             # 用 WinGet 安装缺失的 Windows 工具（x64 或 ARM64）
|-- remotion            # 初始化带锁定依赖的本地视频项目
|-- chrome-for-testing # 管理 Google Chrome for Testing 浏览器
|-- computer-use       # 预览/应用同用户 Linux X11 Computer Use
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
|-- glance      # 安装已校验的 ChatArch Glance loopback runtime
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

## 能力分组

<div class="grid cards" markdown>

- **基础运行环境**

    `setup`、`uv`、`linux`、`windows`、`nodejs`、`docker`、`zsh`、`chrome-for-testing`、`chromedriver`、`playwright`、`frp`、`ffmpeg`、`git-lfs`、`tmux`、`ripgrep`、`aria2`、`pwgen` 面向一台新机器的基础依赖准备。`doctor` 用来做最小健康检查。

- **Linux X11 Computer Use**

    `computer-use` 只读规划同用户桌面复用、受管 driver 和独立入口；仅 `--sudo` 应用。参见 [Computer Use](computer-use.md)。

- **本地服务安装**

    `gitea`、`glance`、`discourse`、`zulip`、`mysql`、`twikoo`、`nginx`、`crs` 负责 ChatArch 常用本地服务的 user-level/ChatArch-contained 安装和初始化，默认路径收敛到 `~/.chatarch/...`。Discourse/Zulip 的管理员凭据由 ChatEnv profile 或 env 文件提供。

- **Agent 工具链**

    `claude`、`codex`、`cursor-agent`、`opencode`、`hermes`、`cc-connect`、`lark-cli` 负责模型 CLI、Agent runtime 和飞书工具链配置。

- **工作区脚手架**

    `workspace` 负责创建 `AGENTS.md`、`projects/`、`core/`、`skills/`、`public/` 等 ChatArch workspace 约定目录。

</div>

## 基础运行环境

```text
chatup doctor              # 检查 CLI 当前是否可调用
chatup setup --dry-run     # 预览 Python 3.12、pip 和 uv 的安装
chatup uv                  # 准备相同的 Python 环境
chatup linux --list        # 查看 Ubuntu 和 Debian 常用软件清单
chatup windows --list      # 查看 Windows 工具和 WinGet 包 ID
chatup nodejs              # 安装默认 LTS Node.js（POSIX 用 nvm，Windows 用 ChatArch 便携 ZIP）
chatup docker              # 检查 Docker daemon 和当前用户权限
chatup zsh                 # 配置 zsh / oh-my-zsh / 插件 / alias
chatup chrome-for-testing  # 管理 versioned Google Chrome for Testing 浏览器
chatup chromedriver        # 管理 ChromeDriver WebDriver server
chatup playwright          # 管理 Playwright package 与 Chromium browser
chatup frp                 # 安装 FRP Client/Server
```

[`chatup setup`](commands.md#setup) 默认在 `$CHATARCH_HOME/venv`（未设置时为 `~/.chatarch/venv`）准备 Python 环境。[`chatup linux`](commands.md#linux) 使用系统 APT 安装缺失包。默认 `common` 预选 27 项，`quicksetup` 再加入 `nginx`、`openssh-server` 和 `network-manager`。使用 `chatup linux --dry-run` 可在任何平台预览。

[`chatup windows`](commands.md#windows) 用 WinGet 安装缺失的工具，默认选择 Git、7-Zip 和 Windows Terminal。可在任意平台用 `chatup windows --dry-run` 查看计划。

这些命令只承诺把 ChatArch 常用基础依赖准备好；它们不是通用系统包管理器，也不替代发行版的软件源策略。Windows 上，`chatup nodejs` 优先回读当前 PATH 中合格的 Node/npm；否则会把经 Node.js 官方 SHA-256 清单校验的便携 LTS ZIP 安装到 `$CHATARCH_HOME/nodejs`，并通过检测到的 `node.exe` 与 `npm-cli.js` 的 argv 列表运行 npm。由该受管 runtime 全局安装的 npm 包放在 `$CHATARCH_HOME/nodejs/npm`，不会写入系统 npm prefix。运行 `chatup nodejs` 或直接安装 Codex/OpenCode 等 npm 工具时，还会把受管 Node 和 npm prefix 去重保存到当前用户 PATH，读回注册环境，并在当前进程保留既有 Python/系统路径的同时前置受管目录；不会修改系统 PATH。新开终端后可直接使用相应命令；若已有合格 Node 则复用，不强制替换。`chatup chrome-for-testing` 提供机器可读浏览器 descriptor，供 ChatPost 等扩展/CDP 消费方复用；`chatup chromedriver` 为 WebDriver 消费方独立提供 driver descriptor。`chatup playwright` 则固定 Playwright package、browser revision/version 和 executable path。Profile、账号和 Cookie 始终由消费方管理。

## 本地服务安装

```text
chatup gitea               # 对齐 ChatTea 的 Gitea binary/work path/config/service
chatup glance              # 校验并初始化 loopback Glance runtime，不启动服务
chatup discourse           # 准备 Discourse app.yml、shared 数据目录和 ChatEnv 管理的 admin.env
chatup zulip               # 准备 Zulip Compose、bind-mount 数据目录和 ChatEnv 管理的 admin.env
chatup mysql               # 对齐 ChatData 的 MySQL runtime/instance/service
chatup nginx               # 准备 ~/.chatarch/nginx runtime/config/log/run/temp
chatup crs                 # 准备本地 CRS、Redis、secret、admin SPA 和 smoke check
```

本地服务命令默认使用 user-level 布局：

| 命令 | 默认目录 | 运行边界 |
| --- | --- | --- |
| `chatup gitea` | `~/.chatarch/chattea` | Gitea 默认监听 `127.0.0.1:3000`，公网入口交给 NGINX/public-entry。 |
| `chatup glance` | `~/.chatarch/glance` | 仅安装已校验的维护版并保留运行数据；启动、升级和公网入口均为显式运维操作。 |
| `chatup discourse` | `~/.chatarch/discourse` | 生成 Discourse Docker app.yml 和 admin env；默认不改系统 NGINX，不打印密码。 |
| `chatup zulip` | `~/.chatarch/zulip` | 生成 Zulip Compose/bind mounts/secrets；默认不启动，`--start` 才执行 Compose。 |
| `chatup mysql` | `~/.chatarch/chatdata` | MySQL 默认监听 `127.0.0.1:3307`，可创建 user-level service。 |
| `chatup nginx` | `~/.chatarch/nginx` | 不写 `/etc/nginx`，不重载系统服务；可生成入口模板。 |
| `chatup crs` | `~/.chatarch/crs/local` | 本地 CRS + Redis + smoke check；secret 文件权限受限。 |

## 桌面应用

`chatup macos` 在 Apple Silicon 上默认勾选 Snipaste、iTerm2、Chrome、Blender，在 Intel 上默认勾选前三项。OBS Studio 在 macOS 13+ 可选且默认不勾选。支持 `--app` 子集、`-I` 非交互和 `--dry-run` 预览；使用官方安装包并验证签名，Blender 和 OBS Studio 另校验固定版本的 SHA-256 与公证，无需 Homebrew。详见[macOS 安装入口](commands.md#macos)。

`chatup remotion PROJECT_DIR` 创建带锁定依赖和可渲染示例的视频项目，要求已有 Node/npm，保护已有目录并检测本机浏览器。它使用项目目录，可配合 macOS 的 Chrome/Blender 安装入口。详见[Remotion 约定](commands.md#remotion)。

`chatup chrome` 按系统安装普通 Google Chrome；`chatup snipaste` 在 macOS 或 Windows 安装 Snipaste；`chatup iterm` 在 macOS 安装 iTerm2。三个命令支持 `--dry-run`，验证并复用已有安装，macOS 无需 Homebrew。Windows 通过 WinGet 的精确包 ID 验证。详见[安装约定](commands.md#chrome-iterm)。

`chatup wetype` 将官方签名的微信输入法安装到 macOS Input Methods，验证并复用已有安装，显示启用与语音快捷键提示。支持 `--dry-run`，Windows/Linux 当前不支持。详见[微信输入法约定](commands.md#wetype)。

[`chatup t3code`](commands.md#t3code) 在 macOS 和 Windows 上安装桌面版，在 Linux 上安装独立命令行。两项均支持离线预览，可在 `chatup all` 中分别选择。

`chatup gemini cli` 安装官方 npm 包 `@google/gemini-cli`（命令 `gemini`，需要 Node.js 20+）；`chatup gemini desktop` 在 macOS 15+ Apple Silicon 安装 Google 官方原生 Gemini app，验证 bundle 身份、Google 签名与公证。两项可离线预览并复用有效已有安装，与独立的 Antigravity App / `agy` 各自配置。详见 [Gemini 约定](commands.md#gemini)。

`chatup antigravity cli` 通过官方安装器安装并验证 macOS/Linux/Windows x64/arm64 的 `agy`；`chatup antigravity desktop` 在 macOS 13+ 安装官方 Antigravity App 2.36.0，验证 Google 签名与公证。两项都支持离线 `--dry-run`、已有安装复用和 `chatup all` 分别选择。详见 [Antigravity 约定](commands.md#antigravity)。

`chatup chatgpt` 在 macOS 13+ 直接下载按架构选择的 OpenAI 官方 DMG，无需 Homebrew；Windows 使用官方 Microsoft Store 精确 ID，安装含 Codex 的新版 ChatGPT 桌面应用。`--dry-run` 无副作用。macOS 校验应用身份、OpenAI 签名与公证，复用已有有效应用，并清理 ChatArch 缓存中的临时下载；Windows 回读 Store 登记。不启动应用、不登录、不改 Codex CLI 配置，也不自动安装 Linux preview。详见[桌面安装约定](commands.md#chatgpt-desktop)。

`chatup doubao` 在 macOS 12+ Apple Silicon 或 Intel Mac 安装官方豆包 2.34.6，无需 Homebrew。支持无副作用的 `--dry-run`，校验签名与公证后复用已有安装；不覆盖无效应用、不启动、不登录、不授权，不加入 `chatup macos` 默认集合。详见[豆包安装约定](commands.md#doubao)。

`chatup all` 从注册命令树列出当前系统/架构支持的全部可执行命令（Agent、工作区、服务、浏览器管理也在内），默认不勾选；无交互必须明确 `--only`，`--list` 与 `--dry-run` 无写入。原命令的必填参数和确认规则不被绕过。`chatup uuremote` 在 macOS 11+ 安装经过 SHA-256、Apple 签名和公证验证的官方 pkg，首次安装需 `--sudo`；安装包会启动客户端，但不自动登录或授权。详见[全命令入口](commands.md#all)和[UU 远程](commands.md#uuremote)。

`chatup cc-switch` 在 Windows x64 和 ARM64 上使用官方 `4.0.59` MSI，在 macOS 12+（Apple Silicon / Intel）上使用 `4.0.58` Universal DMG。两者均支持离线预览，下载时校验 SHA-256，并复用验证通过的已有安装。可在 `chatup all` 中单独选择 CC Switch，`windows` 和 `macos` 均不默认安装。安装保留已有账号与代理设置。详见 [CC Switch 安装约定](commands.md#cc-switch)。

## Agent 工具链

```text
chatup claude              # 配置 Claude Code CLI 和配置文件
chatup codex               # 配置 Codex CLI 和配置文件（设置时使用 CODEX_HOME）
chatup opencode            # 配置 OpenCode CLI 和配置文件
chatup hermes              # 安装 Hermes Agent 和可选 WebUI
chatup cc-connect          # 安装 CC Connect CLI 和运行依赖
chatup lark-cli            # 配置官方 lark-cli，并复用 ChatEnv 飞书配置
```

这些命令负责本机 CLI 与配置文件准备；具体模型供应商账号、token、工作流权限和平台策略仍由对应工具自身或 ChatEnv 管理。

## 工作区

```text
chatup workspace ~/Playground  # 初始化 ChatArch workspace
```

`workspace` 只创建和同步目录/规范，不替代项目本身的 repo 初始化、任务 PRD、progress 记录和 review 流程。工作区规范见 [工作区脚手架](workspace.md)。

## 当前不负责的边界

- 不做系统级服务编排；默认不写 `/etc`、不修改系统 NGINX、不创建 root-level service。
- 不作为通用包管理器；只收敛 ChatArch 常用环境和工具链。
- 不打印 secret、token、连接串或 Authorization header。
- 不把计划中的命令写进正式 CLI 树；未来能力应先放在 roadmap 或 PRD，再在实现后进入命令参考。
