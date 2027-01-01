# ChatUp

ChatUp 是 ChatArch 的独立环境与工具安装 CLI。它承接原来 `chattool setup` 的职责，把常用开发环境、Agent CLI、工作区脚手架和本地服务安装整理成一级命令，例如 `chattool setup workspace` 对应 `chatup workspace`。

- 文档站：<https://arch.gh.wzhecnu.cn/ChatUp/>
- English README: [README.en.md](README.en.md)
- Source: <https://github.com/ChatArch/ChatUp>

按场景选择文档：

| 场景 | 文档 |
| --- | --- |
| 从空机器验证 ChatUp、Python runtime 和 workspace | `docs/quickstart.md` |
| 阅读完整顶层 CLI 树和独立 CFT/ChromeDriver/Playwright contract | `docs/cli-tree.md` |
| 查看命令分组、参数边界和服务默认路径 | `docs/commands.md` |
| 校对哪些 ChatArch setup 流程已经有一等命令 | `docs/capability-map.md` |
| 预览或配置 Linux X11 Computer Use 执行端 | `docs/computer-use.md` |
| 理解 `chatup workspace` 创建的目录和项目记录约定 | `docs/workspace.md` |
| 安装 ChatTea-compatible Gitea、Discourse/Zulip 社区服务配置、ChatData-compatible MySQL、user-level NGINX 和 CRS | `docs/commands.md` |

## 快速开始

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

`chatup setup` 沿用 `chatup uv` 的安装逻辑，默认准备带 pip 的 Python 3.12 环境，位置为 `$CHATARCH_HOME/venv`（默认 `~/.chatarch/venv`）。它会更新已有 `~/.bashrc` 和 `~/.zshrc` 中的自动激活块。使用 `chatup setup --no-activate` 可保留启动配置。Windows 跳过此步骤。

Linux Debian/Ubuntu x86_64 X11 执行端可运行 `chatup computer-use` 只读预览；明确使用 `chatup computer-use --sudo` 才应用。支持显式选择同用户桌面并复用普通 Chrome 默认 profile，生成独立 MCP/Chrome/terminal/status 入口。它不修改 Agent 配置，也不修复 Hermes 按话题 SSH 绑定的默认截图路由。详见 [Computer Use](docs/computer-use.md)。

常见安装命令：

```bash
chatup gitea --force
chatup glance --dry-run
chatup glance
chatup discourse -e discourse-prod --hostname discourse.public.wzhecnu.cn
chatup zulip -e zulip-prod --external-host zulip.public.wzhecnu.cn --port 3095
chatup mysql
chatup nginx
chatup nginx proxy-pass ./gitea-local.conf --set SERVER_NAME=gitea.local.example.invalid --set PROXY_PASS=http://127.0.0.1:3000
chatup crs --install-dir ~/.chatarch/crs/local --port 12392 --redis-port 6379
```

## Ubuntu 和 Debian 常用软件

```bash
chatup linux --list
chatup linux --dry-run
chatup linux --app git --app jq --sudo --yes -I
```

前两条命令可在任意平台查看清单和预览计划。第三条只在 Ubuntu 和 Debian 上安装 Git 和 jq。终端中运行 `chatup linux --sudo -i` 可更改默认勾选的 27 项。若需要包含 `nginx`、`openssh-server` 和 `network-manager` 的 30 项清单，先用 `chatup linux --profile quicksetup --dry-run` 检查可能影响服务和网络的变更。详见[命令参考](https://arch.gh.wzhecnu.cn/ChatUp/commands/#linux)。

## Windows 常用工具

```powershell
chatup windows --list
chatup windows --app git --app vscode --dry-run
```

在 Windows x64 或 ARM64 上运行 `chatup windows -i` 可勾选工具，默认选择 Git、7-Zip 和 Windows Terminal。确认后，WinGet 只安装缺失项。上面的清单和预览在任何平台都可离线查看。详见[Windows 工具](https://arch.gh.wzhecnu.cn/ChatUp/commands/#windows)。

## macOS 常用应用

```bash
chatup macos                       # 勾选安装，Apple Silicon 默认全选四项
chatup macos --app snipaste         # 只安装 Snipaste
chatup macos --app blender          # 安装 Blender 5.2.2 LTS（Apple Silicon）
chatup macos -I                    # 不询问，安装当前机器支持的全部选项
chatup macos --dry-run             # 只预览安装计划
chatup macos --app obs --dry-run  # 预览 OBS Studio 安装计划
```

仅限 macOS。Apple Silicon 默认勾选 Snipaste、iTerm2、Chrome、Blender；Intel 保持前三项。终端中用空格切换勾选，回车安装；取消全部勾选则直接退出。可重复传入 `--app snipaste|iterm|chrome|blender|obs` 选择多个应用。OBS Studio 默认不勾选。直接使用官方安装包，无需 Homebrew，已有应用验证后复用。详见[macOS 安装入口](https://arch.gh.wzhecnu.cn/ChatUp/commands/#macos)。

## 全命令复选入口

```bash
chatup all                                        # 当前系统支持的命令复选框；默认不勾选
chatup all --list                                 # 只读列出可选命令
chatup all --only uv --only chrome --dry-run -I  # 只预览选中的命令
chatup all --only 'playwright install' -i        # 命令组的子命令，按原命令补参数
```

`chatup all` 从注册的 CLI 命令树列出当前系统支持的**所有命令**，包括基础环境、桌面应用、Agent、工作区、本地服务及浏览器管理子命令；不再局限于 uv/Node.js/桌面。无交互时必须用 `--only` 显式选择；`--dry-run` 只显示会执行的命令。选择后沿用原命令的参数、权限与确认规则；需要额外必填参数或删除确认的命令不会由 `all` 自动补齐。详见[命令参考](docs/commands.md#all)。

## UU 远程

```bash
chatup uuremote --dry-run
chatup uuremote --sudo  # 仅首次安装需要；官方 pkg 会注册服务并启动客户端
```

支持 macOS 11+（Apple Silicon/Intel），固定官方 4.46.0 包并校验 SHA-256、Apple 安装包签名与公证；已有受信应用直接验证并复用。安装不会替你登录、授予屏幕录制/辅助功能权限或启用远程被控。详见[命令参考](docs/commands.md#uuremote)。

## Remotion 视频项目

```bash
chatup remotion ./my-video --dry-run -I
chatup remotion ./my-video -I
cd my-video
npm run studio
```

需要已有 Node.js >=18.12 和 npm >=9。创建带锁文件的 Remotion 4.0.530 项目，检测本机 Chrome 并输出渲染命令；不覆盖已有无关目录，也不替换 Node 或下载浏览器。项目放在指定目录，已有 Blender/Chrome 可通过 `chatup macos --app blender --app chrome` 验证或安装。详见[Remotion 安装约定](https://arch.gh.wzhecnu.cn/ChatUp/commands/#remotion)。

## Chrome、Snipaste 与 iTerm2

```bash
chatup chrome --dry-run
chatup chrome             # 按系统安装普通 Google Chrome
chatup snipaste           # 在 macOS 或 Windows 安装 Snipaste
chatup iterm              # 安装 iTerm2，仅限 macOS
chatup chrome --sudo --yes # Linux：允许提权并确认包安装
```

macOS 直接下载官方 DMG/ZIP 并校验开发者签名，无需 Homebrew；默认装到 `/Applications`，不可写时使用 `~/Applications`。Windows 使用 WinGet 精确包 `Google.Chrome.EXE`（当前用户安装）和 `liule.Snipaste`，需以 `--yes` 接受首次协议，Chrome 还会验证已安装程序的 Google 签名、产品身份和版本；Linux x86_64 支持 Chrome 的官方 DEB/RPM 与 apt/dnf/yum/zypper。已安装时验证并复用，不改默认浏览器、终端或用户配置。自动化浏览器仍使用 `chatup chrome-for-testing`。详见[安装约定](https://arch.gh.wzhecnu.cn/ChatUp/commands/#chrome-iterm)。

## 微信输入法

```bash
chatup wetype --dry-run
chatup wetype
```

安装官方签名的 macOS 微信输入法，验证并复用已有安装，并提示首次启用方式。默认按住 Fn 说话，Fn+空格开始连续输入；在「微信输入法设置 → 语音输入」中自定义。详见[微信输入法约定](https://arch.gh.wzhecnu.cn/ChatUp/commands/#wetype)。

## 豆包电脑版

```bash
chatup doubao --dry-run
chatup doubao
```

在 macOS 12+ 的 Apple Silicon 或 Intel Mac 安装官方豆包 2.34.6，校验开发者签名与公证，无需 Homebrew。验证并复用已有安装；不自动启动、登录、授权或加入 `chatup macos` 默认集合。详见[豆包安装约定](https://arch.gh.wzhecnu.cn/ChatUp/commands/#doubao)。

## CC Switch

```bash
chatup cc-switch --dry-run
chatup cc-switch
```

`chatup cc-switch` 验证并复用已有的 [CC Switch](https://github.com/farion1231/cc-switch)。首次安装时，Windows x64 / ARM64 使用对应架构的官方 `4.0.59` MSI，macOS 12+（Apple Silicon / Intel）使用官方 `4.0.58` Universal DMG。两者均校验 SHA-256，macOS 还校验 Developer ID 签名和 Apple 公证，无需 Homebrew。

可通过 `--dry-run` 离线预览。安装不会启动应用、登录账号或更改配置。`chatup windows` 和 `chatup macos` 均不默认安装 CC Switch。详见 [CC Switch 安装约定](https://arch.gh.wzhecnu.cn/ChatUp/commands/#cc-switch)。

## T3 Code

```sh
chatup t3code --dry-run
chatup t3code
```

macOS 和 Windows 默认安装桌面版。首次打开 T3 Code 后，在项目目录运行 `t3 app .` 即可打开项目。Linux 默认安装命令行。Apple 芯片 Mac 和 Linux 也可以用 `chatup t3code cli` 单独安装命令行。重复运行会验证并复用已有安装。

## Gemini CLI 与桌面应用

```bash
chatup gemini cli --dry-run
chatup gemini cli
chatup gemini desktop --dry-run
chatup gemini desktop
```

CLI 安装官方 npm 包 `@google/gemini-cli`，命令为 `gemini`，需要 Node.js 20+；Desktop 从 Google 官方地址安装 Gemini 原生应用，支持 macOS 15+ Apple Silicon。两项均支持离线预览与已有安装验证复用；登录由用户完成。Gemini 与下面的 Antigravity App / `agy` 分别安装、使用各自配置。详见 [Gemini 安装约定](https://arch.gh.wzhecnu.cn/ChatUp/commands/#gemini)。

## Antigravity CLI 与桌面应用

```bash
chatup antigravity cli --dry-run
chatup antigravity cli
chatup antigravity desktop --dry-run
chatup antigravity desktop
```

CLI 通过 Google 官方安装器安装 `agy`，支持 macOS、Linux、Windows 的 x64/arm64；可用 `--install-dir PATH` 自定义目录。Desktop 在 macOS 13+ 的 Apple Silicon 或 Intel Mac 安装 Antigravity App 2.36.0，验证 Google 签名与公证。两项均可离线预览、验证并复用已有安装；登录由用户完成。详见 [Antigravity 安装约定](https://arch.gh.wzhecnu.cn/ChatUp/commands/#antigravity)。

## ChatGPT / Codex 桌面应用

```bash
chatup chatgpt --dry-run
chatup chatgpt
chatup chatgpt --yes  # Windows 首次安装时接受 Store 协议
```

安装包含 Codex 的新版官方 ChatGPT 桌面应用。macOS 13+（Apple Silicon/Intel）直接下载与 `codex app` 相同的 OpenAI 官方 DMG，验证应用身份、签名与公证，无需 Homebrew；Windows 需要 WinGet。Linux preview 暂按[官方说明](https://learn.chatgpt.com/docs/linux/linux-app)手动安装。现有 `chatup codex` 仍安装/配置 Codex CLI。不会自动启动、登录或升级已有应用；[完整约定](https://arch.gh.wzhecnu.cn/ChatUp/commands/#chatgpt-desktop)。

`chatup codex`、`chatup hermes` 未配置模型时默认使用 `gpt-5.6-terra`；用户指定的模型和已有配置仍优先。

## 当前能力

| 能力组 | 命令 |
| --- | --- |
| 基础运行环境 | `doctor`、`setup`、`uv`、`linux`、`windows`、`nodejs`、`docker`、`zsh`、`chrome-for-testing`、`chromedriver`、`playwright`、`frp` |
| 工作区脚手架 | `workspace` |
| 全命令入口与桌面应用 | `all`（按系统筛选完整 CLI 树）、`macos`（Snipaste/iTerm2/Chrome/Blender 多选，OBS Studio 可选）、`chrome`、`snipaste` / `cc-switch`（macOS/Windows）、`iterm` / `wetype` / `doubao` / `uuremote`（仅 macOS）、`chatgpt`（含 Codex）、`antigravity desktop`（macOS）、`t3code desktop`（macOS/Windows）、`gemini desktop`（Apple Silicon macOS 15+） |
| Linux X11 Computer Use | `computer-use`（默认只读预览，`--sudo` 应用） |
| 视频项目 | `remotion` |
| 本地服务安装 | `gitea`、`glance`、`discourse`、`zulip`、`mysql`、`nginx`、`crs` |
| Agent 工具链 | `t3code cli`、`gemini cli`、`antigravity cli`、`cc-connect`、`claude`、`codex`、`cursor-agent`、`opencode`、`hermes`、`lark-cli` |

`chatup glance` 裸命令安装 `ChatArch/glance` 最新稳定维护版到有效 ChatArch home 下的 `glance`。当前仅支持 Linux amd64；严格验证归档、`SHA256SUMS`、`BUILDINFO.txt`、source SHA 和原始二进制版本，复用 ChatGlance portable API 初始化 loopback 配置。它不启动服务、不建立公网入口、不写密码；重复运行保留配置和数据，版本变更请使用 `chatglance runtime update`。

桌面应用使用系统原生应用目录；ChatArch 自管安装项默认目录收敛到 `~/.chatarch/...`，例如 `~/.chatarch/chrome-for-testing`、`~/.chatarch/chromedriver`、`~/.chatarch/playwright`、`~/.chatarch/chattea`、`~/.chatarch/discourse`、`~/.chatarch/zulip`、`~/.chatarch/chatdata`、`~/.chatarch/nginx` 和 `~/.chatarch/crs/local`。`cursor-agent` 额外注册 ChatEnv `CursorAgent` profile，`discourse`/`zulip` 注册管理员凭据 profile，并支持 `-e/--env` 从 env 文件或 profile 快速配置；显式选择 profile 时不会混入进程环境中的其他账号凭据。CLI 树由 ChatStyle 的注册表渲染。更完整的能力边界见 `docs/capability-map.md`。

## 开发

```bash
python -m pytest -q
python -m build
python -m twine check dist/*
mkdocs build --strict
chatup --version
chatup --tree
chatup --tree-brief
```

更多使用说明见文档站的 [快速开始](https://arch.gh.wzhecnu.cn/ChatUp/quickstart/)、[命令参考](https://arch.gh.wzhecnu.cn/ChatUp/commands/) 和 [CLI 能力地图](https://arch.gh.wzhecnu.cn/ChatUp/capability-map/)。

## 发布

发布由 tag 驱动。`vX.Y.Z` tag 必须与 `src/chatup/__init__.py::__version__` 一致；发布 workflow 会通过 PyPI Trusted Publishing/OIDC 构建并发布到 PyPI。
