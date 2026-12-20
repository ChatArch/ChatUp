from __future__ import annotations

import json
import os
import re
import shlex
import shutil
import subprocess
from pathlib import Path

import click

from chatenv.configs import FeishuConfig
from chatenv.fields import BaseEnvConfig
from chatenv.source_chain import split_config_sources
from chatup.const import CHATARCH_ENV_DIR
from chatup.interaction import (
    BACK_VALUE,
    abort_if_force_without_tty,
    abort_if_missing_without_tty,
    prompt_sensitive_value,
    prompt_text_value,
    resolve_interactive_mode,
    resolve_value,
)
from chatup.setup.nodejs import (
    _detect_nodejs_runtime,
    ensure_nodejs_requirement,
    managed_npm_launcher,
    run_npm_command,
    should_install_global_npm_package,
)
from chatup.utils.custom_logger import setup_logger
from chatup.utils.platforming import chmod_private, is_windows

logger = setup_logger("setup_lark_cli")


def _configure_logger(log_level="INFO"):
    global logger
    logger = setup_logger("setup_lark_cli", log_level=str(log_level).upper())
    return logger


def _mask_secret(value):
    if not value:
        return ""
    value = str(value)
    if len(value) <= 4:
        return "*" * len(value)
    if len(value) <= 8:
        return f"{value[0]}{'*' * (len(value) - 2)}{value[-1]}"
    return f"{value[:3]}{'*' * (len(value) - 7)}{value[-4:]}"


def _lark_workspace() -> str:
    """Follow lark-cli's agent workspace priority without loading credentials."""
    if os.getenv("OPENCLAW_CLI") == "1" or any(os.getenv(name) for name in (
        "OPENCLAW_HOME", "OPENCLAW_STATE_DIR", "OPENCLAW_CONFIG_PATH", "OPENCLAW_SERVICE_MARKER",
        "OPENCLAW_SERVICE_VERSION", "OPENCLAW_GATEWAY_PORT", "OPENCLAW_SHELL",
    )):
        return "openclaw"
    if (os.getenv("HERMES_HOME") or os.getenv("HERMES_QUIET") == "1" or os.getenv("HERMES_EXEC_ASK") == "1"
            or "HERMES_GATEWAY_TOKEN" in os.environ or "HERMES_SESSION_KEY" in os.environ):
        return "hermes"
    return "lark-channel" if os.getenv("LARK_CHANNEL") == "1" else ""


def _get_lark_cli_config_dir() -> Path:
    override = os.getenv("LARKSUITE_CLI_CONFIG_DIR")
    base = Path(override).expanduser() if override else Path.home() / ".lark-cli"
    return base / _lark_workspace() if is_windows() else base


def _get_lark_cli_config_path() -> Path:
    return _get_lark_cli_config_dir() / "config.json"


def _snapshot_feishu_values() -> dict[str, str | None]:
    return {
        "app_id": FeishuConfig.FEISHU_APP_ID.value,
        "app_secret": FeishuConfig.FEISHU_APP_SECRET.value,
        "api_base": FeishuConfig.FEISHU_API_BASE.value,
    }


def _load_saved_feishu_values() -> dict[str, str | None]:
    current_values = _snapshot_feishu_values()
    try:
        BaseEnvConfig.load_all(CHATARCH_ENV_DIR)
        return _snapshot_feishu_values()
    finally:
        _restore_feishu_values(current_values)


def _restore_feishu_values(values: dict[str, str | None]) -> None:
    FeishuConfig.FEISHU_APP_ID.value = values.get("app_id")
    FeishuConfig.FEISHU_APP_SECRET.value = values.get("app_secret")
    FeishuConfig.FEISHU_API_BASE.value = values.get("api_base")


def _resolve_feishu_env_path(env_ref: str) -> Path:
    candidate = Path(env_ref).expanduser()
    if candidate.is_file():
        return candidate

    profile_path = FeishuConfig.get_profile_env_file(CHATARCH_ENV_DIR, env_ref)
    if profile_path.exists():
        return profile_path

    raise click.ClickException(
        f"未找到 Feishu 配置: {env_ref}。可传入 .env 文件路径，或 Feishu 类型下保存的 profile 名称。"
    )


def _load_feishu_values_from_env_ref(env_ref: str) -> dict[str, str | None]:
    current_values = _snapshot_feishu_values()
    try:
        env_path = _resolve_feishu_env_path(env_ref)
        BaseEnvConfig.load_all_with_override(
            CHATARCH_ENV_DIR,
            override_env_file=env_path,
        )
        return _snapshot_feishu_values()
    finally:
        _restore_feishu_values(current_values)


def _infer_brand(api_base: str | None, explicit_brand: str | None = None) -> str:
    if explicit_brand:
        return explicit_brand
    normalized = (api_base or "").strip().lower()
    if "larksuite" in normalized:
        return "lark"
    return "feishu"


def _load_existing_lark_cli_config(config_path: Path) -> dict[str, str | None]:
    existing = {
        "app_id": None,
        "brand": None,
        "user_name": None,
        "user_open_id": None,
    }
    if not config_path.exists():
        return existing

    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
    except Exception:
        return existing

    apps = data.get("apps")
    if not isinstance(apps, list) or not apps:
        return existing

    app = apps[0]
    if not isinstance(app, dict):
        return existing

    existing["app_id"] = app.get("appId")
    existing["brand"] = app.get("brand")

    users = app.get("users")
    if isinstance(users, list) and users:
        user = users[0]
        if isinstance(user, dict):
            existing["user_name"] = user.get("userName")
            existing["user_open_id"] = user.get("userOpenId")
    return existing


def _load_existing_lark_cli_users(config_path: Path) -> list[dict]:
    if not config_path.exists():
        return []

    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
    except Exception:
        return []

    apps = data.get("apps")
    if not isinstance(apps, list) or not apps:
        return []

    app = apps[0]
    if not isinstance(app, dict):
        return []

    users = app.get("users")
    if not isinstance(users, list):
        return []

    return [user for user in users if isinstance(user, dict)]


def _write_lark_cli_file_secret_config(
    config_path: Path,
    app_id: str,
    app_secret: str,
    brand: str,
) -> Path:
    config_dir = config_path.parent
    config_dir.mkdir(parents=True, exist_ok=True)

    secret_path = config_dir / "app-secret.txt"
    secret_path.write_text(f"{app_secret}\n", encoding="utf-8")
    chmod_private(secret_path)

    config_payload = {
        "apps": [
            {
                "appId": app_id,
                "appSecret": {"source": "file", "id": str(secret_path)},
                "brand": brand,
                "users": _load_existing_lark_cli_users(config_path),
            }
        ]
    }
    config_path.write_text(
        json.dumps(config_payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    chmod_private(config_path)
    return secret_path


def _run_lark_cli_command(
    args: list[str], input_text: str | None = None, *, native: str | None = None
) -> subprocess.CompletedProcess[str]:
    runtime = {} if native else _detect_nodejs_runtime()
    if native:
        command = [native, *args]
    elif runtime.get("source") == "nvm":
        quoted = " ".join(shlex.quote(str(arg)) for arg in ["lark-cli", *args])
        script = (
            'export NVM_DIR="$HOME/.nvm" && '
            '[ -s "$NVM_DIR/nvm.sh" ] && . "$NVM_DIR/nvm.sh" && '
            f"{quoted}"
        )
        command = ["bash", "-c", script]
    else:
        launcher = managed_npm_launcher(runtime, "lark-cli")
        executable = str(launcher) if launcher is not None else (shutil.which("lark-cli") or "lark-cli")
        command = [executable, *args]
    try:
        return subprocess.run(
            command,
            input=input_text,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=15 if args == ["--version"] else 120,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise click.ClickException("Cannot run lark-cli. Check the launcher on PATH.") from exc


def _prepare_lark_cli(native, interactive, can_prompt, log_level):
    if not native:
        ensure_nodejs_requirement(
            interactive=interactive, can_prompt=can_prompt, log_level=log_level,
        )
        if should_install_global_npm_package(
            "@larksuite/cli", "lark-cli", interactive=interactive, can_prompt=can_prompt,
        ):
            logger.info("Installing lark-cli with npm")
            result = run_npm_command(["install", "-g", "@larksuite/cli@latest"])
            if result.returncode != 0:
                raise click.ClickException("Failed to install lark-cli with npm.")
    probe = _run_lark_cli_command(["--version"], native=native)
    output = (probe.stdout or probe.stderr or "").strip()
    version = re.search(r"(?im)^(?:lark-cli\s+(?:version\s+)?)?v?(\d+(?:\.\d+){0,3})\b", output)
    if probe.returncode != 0 or not version or (native and not version[0].lower().startswith("lark-cli")):
        raise click.ClickException("lark-cli --version failed. Check the launcher on PATH.")
    click.echo(f"lark-cli version {version[1]}")


def setup_lark_cli(
    app_id=None,
    app_secret=None,
    brand=None,
    env_ref=None,
    interactive=None,
    log_level="INFO",
    install_only=False,
    dry_run=False,
):
    native = shutil.which("lark-cli.exe") if is_windows() else None
    preserve_existing = is_windows() and not interactive and not any((app_id, app_secret, brand, env_ref))
    if dry_run:
        if native:
            click.echo(f"Would verify Windows launcher: {native}")
        else:
            click.echo("Would check Node.js and npm, then install @larksuite/cli if missing.")
        if not install_only:
            if preserve_existing:
                click.echo("Would preserve an existing configuration or initialize a missing one with the secret on stdin.")
            else:
                click.echo("Would initialize lark-cli with the app secret on stdin.")
            if _lark_workspace():
                click.echo(f"Agent context detected: {_lark_workspace()}. Use --install-only to skip configuration.")
        return
    _configure_logger(log_level)
    if install_only or (preserve_existing and _get_lark_cli_config_path().is_file()):
        mode, can_prompt, force, _, _ = resolve_interactive_mode(interactive, False)
        abort_if_force_without_tty(force, can_prompt, "Usage: chatup lark-cli --install-only [-i|-I]")
        _prepare_lark_cli(native, mode, can_prompt, log_level)
        if not install_only:
            click.echo("Existing lark-cli configuration preserved. Use -i to reconfigure.")
        return
    config_dir = _get_lark_cli_config_dir()
    config_path = _get_lark_cli_config_path()
    existing = _load_existing_lark_cli_config(config_path)
    saved_feishu = _load_saved_feishu_values()
    env_values, typed_env_values = split_config_sources(
        FeishuConfig,
        CHATARCH_ENV_DIR,
    )
    env_config = _load_feishu_values_from_env_ref(env_ref) if env_ref else {}
    logger.info("Start lark-cli setup")

    if isinstance(app_id, str) and not app_id.strip():
        app_id = None
    if isinstance(app_secret, str) and not app_secret.strip():
        app_secret = None
    if isinstance(brand, str):
        brand = brand.strip().lower() or None

    app_id = resolve_value(
        app_id,
        env_config.get("app_id"),
        existing.get("app_id"),
        saved_feishu.get("app_id"),
        env_values.get("FEISHU_APP_ID"),
        typed_env_values.get("FEISHU_APP_ID"),
    )
    app_secret = resolve_value(
        app_secret,
        env_config.get("app_secret"),
        existing.get("app_secret"),
        saved_feishu.get("app_secret"),
        env_values.get("FEISHU_APP_SECRET"),
        typed_env_values.get("FEISHU_APP_SECRET"),
    )
    if not brand:
        if env_config.get("api_base"):
            brand = _infer_brand(env_config.get("api_base"))
        elif existing.get("brand"):
            brand = existing.get("brand")
        elif saved_feishu.get("api_base"):
            brand = _infer_brand(saved_feishu.get("api_base"))
        elif env_values.get("FEISHU_API_BASE"):
            brand = _infer_brand(env_values.get("FEISHU_API_BASE"))
        elif typed_env_values.get("FEISHU_API_BASE"):
            brand = _infer_brand(typed_env_values.get("FEISHU_API_BASE"))
        else:
            brand = "feishu"

    missing_required = not (app_id and app_secret)
    has_existing_config = config_path.exists()
    usage = (
        "Usage: chatup lark-cli [--app-id <value>] [--app-secret <value>] "
        "[--brand feishu|lark] [-e <feishu-env>] [-i|-I]"
    )
    interactive, can_prompt, force_interactive, _, need_prompt = (
        resolve_interactive_mode(
            interactive=interactive,
            auto_prompt_condition=(missing_required or has_existing_config),
        )
    )

    try:
        abort_if_force_without_tty(force_interactive, can_prompt, usage)
    except click.Abort:
        logger.error("Interactive mode requested but no TTY is available")
        raise

    try:
        abort_if_missing_without_tty(
            missing_required=missing_required,
            interactive=interactive,
            can_prompt=can_prompt,
            message="Missing required arguments and no TTY is available for interactive prompts.",
            usage=usage,
        )
    except click.Abort:
        logger.error("Missing required arguments and no TTY available")
        raise

    if need_prompt:
        app_id = prompt_text_value("lark-cli app_id", app_id)
        if app_id == BACK_VALUE:
            return

        app_secret = prompt_sensitive_value(
            "lark-cli app_secret", app_secret, _mask_secret
        )
        if app_secret == BACK_VALUE:
            return

        brand = prompt_text_value(
            "lark-cli brand (feishu/lark)", brand, fallback="feishu"
        )
        if brand == BACK_VALUE:
            return

    if not (app_id and app_secret):
        logger.error("Missing app_id or app_secret")
        click.echo("Missing app_id or app_secret.", err=True)
        raise click.Abort()

    if brand not in {"feishu", "lark"}:
        logger.error("Invalid brand value")
        click.echo("Invalid brand. Expected `feishu` or `lark`.", err=True)
        raise click.Abort()

    _prepare_lark_cli(native, interactive, can_prompt, log_level)

    logger.info("Initializing lark-cli config")
    init_result = _run_lark_cli_command(
        [
            "config",
            "init",
            "--app-id",
            str(app_id),
            "--app-secret-stdin",
            "--brand",
            str(brand),
        ],
        input_text=f"{app_secret}\n",
        native=native,
    )
    if init_result.returncode != 0:
        stderr_text = (init_result.stderr or "").strip()
        stdout_text = (init_result.stdout or "").strip()
        combined_output = "\n".join(part for part in [stderr_text, stdout_text] if part)
        if "keychain unavailable" in combined_output and not is_windows():
            logger.warning(
                "lark-cli keychain unavailable, falling back to file secret reference"
            )
            secret_path = _write_lark_cli_file_secret_config(
                config_path=config_path,
                app_id=str(app_id),
                app_secret=str(app_secret),
                brand=str(brand),
            )
            click.echo(
                "lark-cli keychain unavailable; wrote config with file secret reference."
            )
            click.echo(f"Secret file: {secret_path}")
        else:
            logger.error("Failed to initialize lark-cli config")
            click.echo("Failed to initialize lark-cli config.", err=True)
            if _lark_workspace():
                click.echo("Agent context detected. Use --install-only or review lark-cli config bind --help.", err=True)
            elif "keychain unavailable" in combined_output:
                click.echo("Keychain unavailable. No plaintext fallback was written.", err=True)
            raise click.Abort()

    click.echo("lark-cli setup completed.")
    click.echo(f"Config dir: {config_dir}")
    click.echo(f"Config file: {config_path}")
    click.echo(
        f"ChatEnv Feishu env: {CHATARCH_ENV_DIR / FeishuConfig.get_storage_name() / '.env'}"
    )
    if env_ref:
        click.echo(f"Used ChatEnv Feishu config: {env_ref}")
    click.echo("Check the configured identity with lark-cli auth status.")
    click.echo("Optional Skills install: npx skills add larksuite/cli -y -g")
