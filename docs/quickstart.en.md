# Quick Start

## Recommended Paths

<div class="grid cards" markdown>

- **Base Runtime**

    Install ChatUp, then run `chatup doctor` and `chatup setup` to verify the CLI and Python runtime; select an exact Chrome for Testing or Playwright backend according to the consumer.

- **Workspace**

    Use `chatup workspace ~/Playground` to initialize the ChatArch collaboration layout.

- **Local Services**

    Prepare `gitea`, `mysql`, `nginx`, and `crs` as needed; defaults stay under `~/.chatarch/...`.

</div>

## Install

```bash
python -m pip install chatup
```

For source development or local validation, use an editable install:

```bash
python -m pip install -e .
chatup --version
chatup doctor
```

In the default ChatArch runtime, ChatUp is often installed into `~/.chatarch/venv`:

```bash
~/.chatarch/venv/bin/python -m pip install -e .
~/.chatarch/venv/bin/chatup --help
```

## Prepare the Python Runtime

```bash
chatup setup --dry-run
chatup setup
```

The preview only prints the plan. Running `chatup setup` uses the same installation steps as `chatup uv`.

On Windows, when `UV_PYTHON_PREFERENCE` is `system` or `only-system`, or when `UV_PYTHON_DOWNLOADS=never`, `setup` and `uv` skip the explicit `uv python install` step and let `uv venv` select the interpreter according to your settings.

- Install or reuse `uv`.
- Create or reuse a virtual environment with pip in `$CHATARCH_HOME/venv` (default `~/.chatarch/venv`).
- Use Python 3.12 by default.
- Auto-activation is enabled by default. After creating or reusing the environment, update the auto-activation block in existing `~/.bashrc` and `~/.zshrc`. It takes effect in the next matching shell; the current shell still needs `source <venv>/bin/activate`.
- Do not create missing rc files. Reuse ChatUV markers without duplicate blocks and preserve user content outside them. Write and sync before atomically replacing each file, preserving permissions and symlinks; failed writes leave the original file intact. Windows does not modify Bash/Zsh configuration.

To prepare the environment without changing startup configuration:

```bash
chatup setup --no-activate
```

`--no-activate` does not remove a previously configured activation block. To stop existing auto-activation, manually remove the block between `# >>> chatuv activate >>>` and `# <<< chatuv activate <<<` in the corresponding rc file.

Python callers can use `setup_uv(shell_activate=False)`. Call `chatup.setup.uv.configure_shell_activation(venv_path, home=...)` to update existing rc files separately; it returns `updated`, `unchanged`, `missing`, and `skipped`.

To customize the target:

```bash
chatup setup --venv-path ~/.chatarch/venvs/example --python-version 3.12 --no-shell-activate --dry-run
```

## Windows tools

```powershell
chatup windows --list
chatup windows --app git --app vscode --dry-run
```

The second command previews Git and VS Code only. On Windows x64 or ARM64 with WinGet installed, run `chatup windows --app git --app vscode` and confirm the source and package agreements to install them. To choose from the [full catalog](commands.en.md#windows), run `chatup windows -i`.

## Install common Ubuntu or Debian packages

```bash
chatup linux --list
chatup linux --app git --app jq --dry-run
chatup linux --app git --app jq --sudo --yes -I
```

The final command installs the selected packages and their dependencies through APT. Run `chatup linux --sudo -i` in a terminal to select packages interactively. Compare the default selection with the [full QuickSetup profile](commands.en.md#linux) before installing.

## Install the Chrome for Testing Browser

```bash
chatup chrome-for-testing install --channel stable -I
```

This installs Google Chrome for Testing under `~/.chatarch/chrome-for-testing` without modifying system Chrome. Use JSON when handing the result to another program:

```bash
chatup chrome-for-testing install --version 145.0.7632.6 --output json -I
```

When a proven task depends on a Playwright-managed browser, install an exact Playwright version:

```bash
chatup nodejs -I
chatup playwright install 1.61.1 --output json -I
chatup playwright path 1.61.1 -I
```

The Playwright package and browser cache stay under `~/.chatarch/playwright`; Docker is not required. Profiles, extensions, and accounts remain consumer-owned.

Only Selenium/WebDriver consumers need the independent ChromeDriver backend:

```bash
chatup chromedriver install --match-cft-version 145.0.7632.6 -I
```

See [CLI Tree](cli-tree.md) for all options and the Python API.

## Initialize a Workspace

```bash
chatup workspace ~/Playground
```

This creates the base ChatArch workspace structure:

```text
AGENTS.md
projects/
archive/
core/
skills/
public/
.trash/
```

## Install Local Services

Install ChatArch Gitea:

```bash
chatup gitea --force
chatup gitea --init --service --base-url http://127.0.0.1:3000
```

Prepare a ChatData-compatible MySQL runtime:

```bash
chatup mysql
chatup mysql --start --smoke
```

Prepare user-level NGINX:

```bash
chatup nginx
```

Generate an NGINX reverse-proxy config:

```bash
chatup nginx proxy-pass ./gitea-local.conf \
  --set SERVER_NAME=gitea.local.example.invalid \
  --set PROXY_PASS=http://127.0.0.1:3000
```

Install a local Claude Relay Service:

```bash
chatup crs --install-dir ~/.chatarch/crs/local --port 12392 --redis-port 6379
```

`chatup crs` prepares the local Redis component and CRS configuration. The default smoke check expects the service to start. To prepare files without starting the service, pass both flags:

```bash
chatup crs --no-start --no-smoke
```

## Interactive Mode

ChatUp uses the shared interaction convention:

- `-i`: force prompts.
- `-I`: disable prompts, suitable for CI, scripts, and automation.
- `CHATARCH_AUTO_PROMPT=0/false/no/off`: disable automatic prompts.
- Commands may prompt for recoverable missing values; unrecoverable missing values should fail fast.
