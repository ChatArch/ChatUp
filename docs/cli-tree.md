# CLI 树

ChatUp 使用一等顶层命令，但不把不同浏览器制品和工具链强行统一成一个 `browser` 抽象。Chrome for Testing、ChromeDriver 和 Playwright 各自拥有独立命令集、Python API、metadata 和存储目录。

## 顶层命令

```text
chatup
├── --help              # 显示当前命令帮助
├── --version           # 输出当前包版本
├── --tree              # 输出带参数签名的真实已注册 CLI 树
├── --tree-brief        # 输出不带参数签名的同一棵 CLI 树
├── doctor              # 验证 ChatUp CLI 可调用
├── all                 # 按当前系统复选完整 CLI 命令树
├── zsh                 # 配置 zsh、插件和 alias
├── cc-connect          # 安装 ChatArch CC Connect
├── gitea               # 安装 ChatTea-compatible Gitea
├── glance              # 安装已校验的 ChatArch Glance 本地运行时（不启动）
├── discourse           # 准备 Discourse 配置和 ChatEnv 管理的管理员凭据
├── zulip               # 准备 Zulip Compose 和 ChatEnv 管理的管理员凭据
├── mysql               # 安装 ChatData-compatible MySQL
├── twikoo              # 安装多实例 Twikoo 评论服务
├── nginx               # 准备 user-level NGINX
├── crs                 # 安装本地 Claude Relay Service + Redis
├── t3code              # 安装 T3 Code 桌面版或 t3 命令行
├── gemini              # 安装官方 Gemini CLI / Desktop App
├── antigravity         # 安装 Google Antigravity CLI / Desktop App
├── claude              # 安装/配置 Claude Code
├── docker              # 检查 Docker 环境与权限
├── frp                 # 安装 FRP Client/Server
├── ffmpeg              # 安装独立 ffmpeg 与 ffprobe（无需 Homebrew）
├── git-lfs             # 安装官方 git-lfs（无需 Homebrew）
├── tmux                # 安装独立 tmux（macOS/Linux，无需 Homebrew）
├── ripgrep             # 安装官方 ripgrep（rg，无需 Homebrew）
├── aria2               # 安装独立 aria2c（Linux/Windows x64，无需 Homebrew）
├── pwgen               # 从官方源码编译安装 pwgen（macOS/Linux，无需 Homebrew）
├── nodejs              # 安装默认 LTS Node.js（POSIX 使用 nvm，Windows 使用 ChatArch 便携 ZIP）
├── setup               # 用 uv 准备带 pip 的 Python 环境，支持预览
├── uv                  # 安装 uv 并配置 ChatArch Python 环境
├── chatgpt              # 安装新版 ChatGPT 桌面应用（含 Codex）
├── codex               # 配置 Codex CLI 和配置文件（设置时使用 CODEX_HOME）
├── cursor-agent        # 安装/配置 Cursor Agent CLI
├── opencode            # 安装/配置 OpenCode
├── lark-cli            # 安装、验证 lark-cli 或复用 ChatEnv 飞书配置
├── hermes              # 安装 Hermes Agent 与可选 WebUI
├── workspace           # 初始化 ChatArch workspace
├── chrome              # 按当前系统安装普通 Google Chrome
├── snipaste            # 在 macOS 或 Windows 安装 Snipaste
├── iterm               # 安装 iTerm2（仅限 macOS）
├── wetype              # 安装微信输入法（仅限 macOS）
├── doubao              # 安装豆包电脑版（仅限 macOS）
├── uuremote            # 安装 UU 远程（仅限 macOS）
├── cc-switch           # 安装 CC Switch 官方 Windows MSI 或 macOS DMG
├── linux               # 用 APT 安装 Ubuntu 或 Debian 常用软件
├── macos               # 勾选 macOS 应用，Apple Silicon 可选 Blender，OBS Studio 可选
├── windows             # 用 WinGet 安装缺失的 Windows 工具（x64 或 ARM64）
├── remotion            # 初始化带锁定依赖的本地视频项目
├── chrome-for-testing  # 管理 Google Chrome for Testing 浏览器
├── computer-use        # 预览 Linux X11 Computer Use，--sudo 才应用
├── chromedriver        # 管理 ChromeDriver WebDriver server
└── playwright          # 管理 Playwright package 与 Chromium browser
```

运行 `chatup --tree` 可回读带参数签名和命令目的的真实注册树；`chatup --tree-brief` 保留相同节点和说明，但省略参数签名。完整参数见 [命令参考](commands.md)。

`chatup all [--list] [--only 'COMMAND PATH']... [--dry-run] [--sudo] [--yes] [-i|-I]` 从真实注册命令树列出本机支持的命令；嵌套管理命令以完整路径显示，例如 `chrome-for-testing install`。复选框默认空；非交互必须重复 `--only` 显式选择。`--list` 与 `--dry-run` 不执行安装；需要参数、提权或删除确认时沿用原命令规则，不自动代填。详见 [全命令入口](commands.md#all)。

`chatup uuremote [--dry-run] [--sudo] [--log-level LEVEL]` 支持 macOS 11+，首次安装需 `--sudo`；使用官方固定版本 pkg 并验证签名、公证和 SHA-256。详见 [UU 远程](commands.md#uuremote)。

## 独立 CLI 工具（无 Homebrew）

```text
chatup ffmpeg [--dry-run] [--install-dir PATH] [-f|--force] [-i|-I]
chatup git-lfs [--version latest|TAG] [--dry-run] [--install-dir PATH] [-f|--force] [-i|-I]
chatup tmux [--version latest|TAG] [--dry-run] [--install-dir PATH] [-f|--force] [-i|-I]
chatup ripgrep [--version latest|TAG] [--dry-run] [--install-dir PATH] [-f|--force] [-i|-I]
chatup aria2 [--version latest|TAG] [--dry-run] [--install-dir PATH] [-f|--force] [-i|-I]
chatup pwgen [--dry-run] [--install-dir PATH] [-f|--force] [-i|-I]
```

默认安装到 POSIX 的 `~/.local/bin`（Windows 为 `%LOCALAPPDATA%\chatup\bin`），全程 HTTPS + SHA-256 校验，并复用已通过版本检查的既有安装。`git-lfs` 不会自动改写 `~/.gitconfig`；`tmux` 仅支持 macOS/Linux；`aria2` 使用 `abcfy2/aria2-static-build` 覆盖 Linux 与 Windows x64（macOS 因上游无官方预编译包而拒绝执行）。`pwgen` 从固定 SHA-256 的官方 `2.08` 源码包在暂存目录编译安装（仅 macOS/Linux，需要 C 编译器与 `make`）。详见 [命令参考](commands.md#standalone-cli-tools)。

## T3 Code

```text
chatup t3code [--dry-run] [--yes]
├── cli [--dry-run]
└── desktop [--dry-run] [--yes] [--log-level LOG-LEVEL]
```

省略子命令时，[T3 Code](commands.md#t3code) 在 macOS 和 Windows 上默认安装桌面版，在 Linux 上默认安装命令行。

## Gemini CLI 与桌面应用

```text
chatup gemini
├── cli [--dry-run]
└── desktop [--dry-run] [--log-level LEVEL]
```

`cli` 安装官方 npm 包 `@google/gemini-cli`（命令为 `gemini`）；`desktop` 在 macOS 15+ Apple Silicon 安装官方 Gemini app。两者均可离线预览，通过 `chatup all` 分别选择。Gemini 与独立的 Antigravity App / `agy` 各自安装、使用各自配置。完整约定见 [Gemini](commands.md#gemini)。

## Antigravity CLI 与桌面应用

```text
chatup antigravity
├── cli [--dry-run] [--install-dir PATH]
└── desktop [--dry-run] [--log-level LEVEL]
```

`cli` 使用 Google 官方安装器安装 macOS/Linux/Windows 的 `agy`；`desktop` 在 macOS 13+ 安装按架构选择的 Antigravity App。两者均支持离线预览，并可通过 `chatup all` 分别选择。完整下载、校验和已有安装复用规则见 [Antigravity 约定](commands.md#antigravity)。

## Linux Computer Use

```text
chatup computer-use [--sudo] [--dry-run] [--display DISPLAY] [--xauthority XAUTHORITY] [--state STATE] [--home HOME]
```

裸命令只读规划；`--sudo --dry-run` 仍只读，只有 `--sudo` 应用。选择同用户 X11 桌面并生成独立侧入口；详见 [Computer Use](computer-use.md)。

## Glance 本地运行时

```text
chatup glance [--version latest|chatarch-vMAJOR.MINOR.PATCH] [--runtime-home PATH] [--dry-run] [-i|-I]
```

裸命令执行真实安装：仅支持当前发布矩阵中的 Linux amd64，下载 `ChatArch/glance` 的精确归档、`SHA256SUMS` 和 `BUILDINFO.txt`，完整校验后复用 ChatGlance portable API。默认目录为有效 ChatArch home 下的 `glance`；保留已有配置和数据，不启动服务。升级或更换已安装版本必须显式使用 `chatglance runtime update`。

## Python 运行环境

```text
chatup setup
├── --venv, --venv-path TEXT          # 环境路径
├── --python, --python-version TEXT   # 默认 3.12
├── --uv-path TEXT                    # 指定 uv 可执行文件
├── -f, --force                       # 清空并重建未使用的虚拟环境
├── --no-activate, --no-shell-activate
└── --dry-run                         # 仅预览

chatup uv
├── --venv, --venv-path TEXT
├── --python, --python-version TEXT
├── -f, --force
├── --activate / --no-activate
└── -l, --log-level TEXT
```

两个命令复用安装逻辑，默认环境为 `$CHATARCH_HOME/venv`（默认 `~/.chatarch/venv`）。`--no-activate` 保留现有启动配置。Windows 跳过此步骤。参见[环境选项](commands.md#setup)。

## Ubuntu 和 Debian 常用软件

```text
chatup linux
├── --profile common|quicksetup       # 预选 27 项或 30 项
├── --app, --package NAME             # 可重复，替代预选项
├── --list                            # 显示清单
├── --dry-run                         # 离线预览
├── --no-update                       # 跳过 apt-get update
├── --sudo                            # 允许普通用户通过 sudo 安装
├── -y, --yes                         # 确认安装
└── -i, --interactive / -I, --no-interactive
```

`chatup linux --list` 和 `chatup linux --dry-run` 支持跨平台预览。默认 `common` 不勾选 `nginx`、`openssh-server` 和 `network-manager`。详见[安装说明](commands.md#linux)。

## Windows 常用工具

```text
chatup windows [--app NAME | --package NAME]... [--list] [--dry-run] [--yes | -y] [-i | -I]
```

`chatup windows --list` 显示选择状态和 WinGet 包 ID。`chatup windows --dry-run` 在任意平台离线预览，Windows x64 和 ARM64 还可用 `chatup all --only windows --dry-run -I` 预览默认工具。详见[安装说明](commands.md#windows)。

## macOS 常用应用

```text
chatup macos [--app snipaste|iterm|chrome|blender|obs]... [--dry-run] [--log-level LEVEL] [-i|-I]
```

仅限 macOS，Apple Silicon 默认勾选 Snipaste、iTerm2、Chrome、Blender；Intel 保持前三项。OBS Studio 是 macOS 13+ 的可选项。空格切换、回车安装；可重复 `--app` 选择子集，`-I` 不询问，`--dry-run` 只预览。详见[macOS 安装约定](commands.md#macos)。

## Remotion 视频项目

```text
chatup remotion [PROJECT_DIR] [--browser-executable PATH] [--dry-run] [--log-level LEVEL] [-i|-I]
```

创建锁定依赖的本地视频项目。缺少目录时在终端中询问；不覆盖已有无关目录。项目安装、运行环境要求和浏览器策略见 [Remotion 约定](commands.md#remotion)。

## Chrome、Snipaste 与 iTerm2

```text
chatup chrome [--dry-run] [--sudo] [-y|--yes] [--log-level LEVEL]
chatup snipaste [--dry-run] [-y|--yes] [--log-level LEVEL]
chatup iterm [--dry-run] [--log-level LEVEL]
```

Chrome 安装普通系统浏览器；Snipaste 支持 macOS 和 Windows；iTerm2 仅限 macOS。详见[安装约定](commands.md#chrome-iterm)。

## 微信输入法

```text
chatup wetype [--dry-run] [--log-level LEVEL]
```

将官方签名的微信输入法安装到 Input Methods，验证并复用已有安装，提示启用方式与默认 Fn / Fn+空格语音快捷键。详见[微信输入法约定](commands.md#wetype)。

## 豆包电脑版

```text
chatup doubao [--dry-run] [--log-level LOG-LEVEL]
```

在 macOS 12+ 的 Apple Silicon 和 Intel Mac 安装官方 2.34.6，对应 Arm64 / X64 DMG；验证签名与公证并复用已有安装。预览不联网、不执行进程、不写目录。详见[豆包安装约定](commands.md#doubao)，包括原生目录、失败清理和 Python API。

## CC Switch

```text
chatup cc-switch [--dry-run] [--log-level LOG-LEVEL]
```

Windows x64 和 ARM64 使用对应的 `4.0.59` MSI。macOS 12+（Apple Silicon / Intel）使用 `4.0.58` Universal DMG，无需 Homebrew。两者均使用固定 SHA-256 校验下载文件，并复用有效安装。可运行 `chatup cc-switch --dry-run` 或 `chatup all --only cc-switch --dry-run -I` 离线预览。详见 [CC Switch 安装约定](commands.md#cc-switch)。

## ChatGPT 桌面应用

```text
chatup chatgpt
├── --dry-run   # 只显示安装计划，不执行
└── -y, --yes   # 接受 Windows Store 来源和包协议
```

安装含 Codex 的新版 ChatGPT 桌面应用，不是 Codex CLI 或 ChatGPT Classic。macOS 走 Homebrew，Windows 使用官方 Microsoft Store 精确 ID。前提、Linux preview 指引、原生目录和 Python 接口见[桌面安装约定](commands.md#chatgpt-desktop)。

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

`chatup twikoo` 使用 Twikoo GitHub Release 二进制，并按多实例布局准备 `~/.chatarch/twikoo/instances/<name>/`。每个实例都有自己的 `bin/twikoo` 和相邻 `bin/.env -> ../env/twikoo.env`，避免多个实例共享 runtime 旁边的 `.env` 导致端口或数据目录串扰。默认只绑定 `127.0.0.1`，外部 local/public 域名入口交给 NGINX/public-entry 层。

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

`cursor-agent` 管理 Cursor Agent CLI 的安装和登录态文件复制，并注册 ChatEnv `CursorAgent` 配置类型。它不在 argv 或输出中打印 token；`auth.json`、`cli-config.json`、`agent-cli-state.json` 这些 Cursor 自身文件会安全写入，ChatEnv profile `.env` 则交给 ChatEnv 自己维护。`-e/--env` 可快速读取 env 文件或 ChatEnv profile。在 macOS 上迁移 Linux 文件登录态时，可用 `--credential-store file-wrapper` 写入不含 token 的 wrapper。

常用迁移形式：

```bash
chatup cursor-agent --auth-json ./auth.json --cli-config ./cli-config.json --agent-state ./agent-cli-state.json --credential-store file-wrapper -I
chatup cursor-agent -e ./cursor.env --credential-store file-wrapper -I
chatup cursor-agent -e work --credential-store file-wrapper -I
```

## 制品身份

| Backend | 实际制品 | 角色 |
| --- | --- | --- |
| `chrome-for-testing` | Google Chrome for Testing | 可启动的浏览器；支持扩展和 CDP |
| `chromedriver` | ChromeDriver | WebDriver 协议 server；不是浏览器 |
| `playwright` | Playwright package + Playwright Chromium | 固定 package、revision、browser version 与 executable path |

`Chrome for Testing` 是 Google 官方发行名称。命令中的 `for-testing` 描述制品身份，不表示 ChatUp 暴露了一个 `test` 操作；三个 backend 都没有 `test` 子命令，健康检查统一叫 `doctor`。

当前不注册 `chatup chromium`。只有选定并验证真实 Chromium 下载源、revision contract、平台布局和验收方式后，才会新增独立 Chromium backend。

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

`install` 的 `--version` 与 `--channel` 互斥；都不提供时默认使用 stable。`resolve` 类操作只接受完整四段版本，不能使用 channel 或旧的 `chrome@...` / `cft@...` 引用。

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

四个安装选择器互斥。`--match-browser` 读取给定浏览器 binary 的 `--version`，先按 Google 官方 build manifest 匹配，找不到时退回 milestone manifest；浏览器 patch 与最终 Driver patch 不必相同。`--match-cft-version` 直接使用精确 CFT 版本。ChromeDriver 不参与 ChatPost 当前的扩展/CDP 知乎链路。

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

Playwright backend 接受精确三段 package 版本。`install` 使用可用的 Node.js/npm 安装该 package，并把它声明的 Chromium revision 下载到同一个 ChatArch-owned installation；`path` 返回 Playwright 自身解析出的 executable。它不创建 Profile、不启动浏览器，也不安装 ChromeDriver。

```bash
chatup nodejs -I
chatup playwright install 1.61.1 --output json -I
chatup playwright path 1.61.1 -I
chatup playwright doctor 1.61.1 --output json -I
```

## 独立存储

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

Chrome for Testing 与 ChromeDriver 使用官方 Google HTTPS 制品、可选 SHA-256、受限 ZIP 解压和原子目录替换。Playwright 使用 npm package 完整性与 Playwright 自身 browser manifest/download 流程，并同样采用原子安装目录。三个 backend 都不修改系统 Chrome，不创建 Profile，不保存 Cookie，也不管理账号或扩展。

`remove` 必须显式传 `--yes`。`gc` 默认 dry-run，只处理超过最小年龄的 backend 临时/backup 目录；实际清理同时需要 `--apply --yes`。

## ChatStyle 交互

可恢复缺参通过 ChatStyle `CommandSchema` 处理：

- `-i` 强制当前子命令的缺参补问；
- `-I` 禁止补问，缺少 required 值时快速失败；
- `CHATARCH_AUTO_PROMPT=0/false/no/off` 关闭默认自动补问；
- CLI 参数和 prompt 返回值使用相同校验；
- 删除/清理不会通过默认确认 prompt 放宽，仍需要 `--yes`。

## Python API

消费方选择精确 backend module，不经过通用 Browser base：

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

ChatPost 可以按任务选择 `chatup.chrome_for_testing` 或 `chatup.playwright` descriptor。它继续自己管理 isolated user-data-dir、Runner process、CDP/bridge、扩展、人工登录、账号映射和 publication ledger。
