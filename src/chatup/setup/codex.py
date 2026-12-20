from __future__ import annotations

import json
import os
from pathlib import Path
import re
import tempfile
import click
import tomlkit
from dotenv import dotenv_values

from chatenv.configs import OpenAIConfig
from chatenv.fields import BaseEnvConfig
from chatenv.source_chain import split_config_sources
from chatup.const import CHATARCH_ENV_DIR, CHATARCH_ENV_FILE
from chatup.interaction import (
    BACK_VALUE,
    abort_if_force_without_tty,
    abort_if_missing_without_tty,
    prompt_sensitive_value,
    prompt_text_value,
    resolve_interactive_mode,
    resolve_value,
)
from chatup.setup.mode_prompt import resolve_install_only_mode
from chatup.setup.nodejs import (
    ensure_nodejs_requirement,
    reuse_windows_agent_cli,
    run_npm_command,
    should_install_global_npm_package,
)
from chatup.utils.custom_logger import setup_logger
from chatup.utils.platforming import chmod_private

DEFAULT_MODEL = "gpt-5.6-terra"
DEFAULT_BASE_URL = "https://api.openai.com/v1"
DEFAULT_FORCED_LOGIN_METHOD = "api"
_ENV_VAR_REF_RE = re.compile(r"\$(?:\{[^}]+\}|[A-Za-z_][A-Za-z0-9_]*)")
logger = setup_logger("setup_codex")


def _configure_logger(log_level="INFO"):
    global logger
    logger = setup_logger("setup_codex", log_level=str(log_level).upper())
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


def resolve_codex_home() -> Path:
    """Return the native Codex configuration root without changing user defaults."""
    configured_home = os.getenv("CODEX_HOME")
    if configured_home and configured_home.strip():
        return Path(configured_home).expanduser()
    return Path.home() / ".codex"


def _load_existing_codex_config(codex_dir):
    existing = {
        "forced_login_method": None,
        "openai_api_key": None,
        "model": None,
        "base_url": None,
    }

    auth_path = codex_dir / "auth.json"
    if auth_path.exists():
        try:
            auth_data = json.loads(auth_path.read_text(encoding="utf-8"))
            existing["openai_api_key"] = auth_data.get("OPENAI_API_KEY")
        except Exception:
            pass

    config_path = codex_dir / "config.toml"
    if config_path.exists():
        try:
            content = config_path.read_text(encoding="utf-8")
        except Exception:
            content = ""
        section = None
        values = {}
        for raw_line in content.splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("[") and line.endswith("]"):
                section = line[1:-1].strip()
                continue
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip()
            if (value.startswith('"') and value.endswith('"')) or (
                value.startswith("'") and value.endswith("'")
            ):
                value = value[1:-1]
            values[(section, key)] = value

        existing["forced_login_method"] = values.get((None, "forced_login_method"))
        existing["model"] = values.get((None, "model"))
        provider_name = values.get((None, "model_provider"))
        if provider_name:
            existing["base_url"] = values.get(
                (f"model_providers.{provider_name}", "base_url")
            )
        if not existing["base_url"]:
            for (section_name, key), value in values.items():
                if (
                    key == "base_url"
                    and section_name
                    and section_name.startswith("model_providers.")
                ):
                    existing["base_url"] = value
                    break

    return existing


def _toml_value(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    return json.dumps(str(value), ensure_ascii=False)


def _upsert_toml_section(content: str, section: str | None, values: dict) -> tuple[str, list[str]]:
    lines = content.splitlines() if content else []
    output: list[str] = []
    changed: list[str] = []
    current_section: str | None = None
    in_target = section is None
    seen: set[str] = set()
    inserted_root = False

    def flush_missing() -> None:
        for key, value in values.items():
            if key not in seen:
                output.append(f"{key} = {_toml_value(value)}")
                changed.append(key if section is None else f"{section}.{key}")
                seen.add(key)

    for raw_line in lines:
        stripped = raw_line.strip()
        is_section = stripped.startswith("[") and stripped.endswith("]")
        if is_section:
            if section is None and not inserted_root:
                flush_missing()
                inserted_root = True
            elif in_target and section is not None:
                flush_missing()
            current_section = stripped[1:-1].strip()
            in_target = current_section == section
            if in_target:
                seen = set()
            output.append(raw_line)
            continue

        if in_target and "=" in stripped and not stripped.startswith("#"):
            key, old_value = stripped.split("=", 1)
            key = key.strip()
            if key in values:
                seen.add(key)
                new_value = values[key]
                normalized_old = old_value.strip().strip('"').strip("'")
                if normalized_old != str(new_value):
                    changed.append(key if section is None else f"{section}.{key}")
                indent = raw_line[: len(raw_line) - len(raw_line.lstrip())]
                output.append(f"{indent}{key} = {_toml_value(new_value)}")
                continue

        output.append(raw_line)

    if section is None:
        if not inserted_root:
            flush_missing()
    elif any(line.strip() == f"[{section}]" for line in output):
        if in_target:
            flush_missing()
    else:
        if output and output[-1].strip():
            output.append("")
        output.append(f"[{section}]")
        seen = set()
        flush_missing()

    return "\n".join(output).rstrip() + "\n", changed


def _remove_root_toml_keys(content: str, keys: set[str]) -> tuple[str, list[str]]:
    """Remove only obsolete root-level keys while retaining other TOML tables."""
    output: list[str] = []
    removed: list[str] = []
    section: str | None = None
    for raw_line in content.splitlines():
        stripped = raw_line.strip()
        if stripped.startswith("[") and stripped.endswith("]"):
            section = stripped[1:-1].strip()
        elif section is None and "=" in stripped and not stripped.startswith("#"):
            key = stripped.split("=", 1)[0].strip()
            if key in keys:
                removed.append(key)
                continue
        output.append(raw_line)
    return "\n".join(output).rstrip() + "\n", removed


def _write_codex_config(config_path: Path, *, model: str, base_url: str) -> list[str]:
    content = config_path.read_text(encoding="utf-8") if config_path.exists() else ""
    try:
        document = tomlkit.parse(content)
    except tomlkit.exceptions.ParseError:
        raise click.ClickException("Existing Codex config.toml is invalid; it was not modified.") from None
    changed = []
    if "preferred_auth_method" in document:
        del document["preferred_auth_method"]
        changed.append("preferred_auth_method")
    root_values = {
        "model_provider": "crs",
        "model": model,
        "forced_login_method": DEFAULT_FORCED_LOGIN_METHOD,
    }
    for key, value in root_values.items():
        if document.get(key) != value:
            changed.append(key)
        document[key] = value
    providers = document.setdefault("model_providers", tomlkit.table())
    if not isinstance(providers, (tomlkit.items.Table, tomlkit.items.InlineTable)):
        raise click.ClickException("Codex model_providers must be a TOML table; config was not modified.")
    provider = providers.setdefault("crs", tomlkit.table())
    if not isinstance(provider, (tomlkit.items.Table, tomlkit.items.InlineTable)):
        raise click.ClickException("Codex model_providers.crs must be a TOML table; config was not modified.")
    values = {
        "name": "crs",
        "base_url": base_url,
        "wire_api": "responses",
        "requires_openai_auth": True,
    }
    for key, value in values.items():
        if provider.get(key) != value:
            changed.append("model_providers.crs." + key)
        provider[key] = value
    _write_private_text(config_path, tomlkit.dumps(document))
    logger.info(f"Patched config file: {config_path}")
    return changed


def _write_private_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        chmod_private(Path(tmp_name))
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, path)
        chmod_private(path)
    except Exception:
        try:
            os.close(fd)
        except OSError:
            pass
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def _write_codex_auth(auth_path: Path, api_key: str) -> list[str]:
    auth_data = {}
    if auth_path.exists():
        try:
            loaded = json.loads(auth_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                auth_data = loaded
        except Exception:
            auth_data = {}
    old_value = auth_data.get("OPENAI_API_KEY")
    auth_data["OPENAI_API_KEY"] = api_key
    _write_private_text(
        auth_path, json.dumps(auth_data, ensure_ascii=False, indent=2) + "\n"
    )
    logger.info(f"Patched auth file: {auth_path}")
    return ["OPENAI_API_KEY"] if old_value != api_key else []


def _snapshot_openai_values() -> dict[str, str | None]:
    return {
        "openai_api_key": OpenAIConfig.OPENAI_API_KEY.value,
        "base_url": OpenAIConfig.OPENAI_API_BASE.value,
        "model": OpenAIConfig.OPENAI_API_MODEL.value,
    }


def _load_saved_openai_values() -> dict[str, str | None]:
    current_values = _snapshot_openai_values()
    try:
        BaseEnvConfig.load_all(CHATARCH_ENV_DIR)
        return _snapshot_openai_values()
    finally:
        _restore_openai_values(current_values)


def _restore_openai_values(values: dict[str, str | None]) -> None:
    OpenAIConfig.OPENAI_API_KEY.value = values.get("openai_api_key")
    OpenAIConfig.OPENAI_API_BASE.value = values.get("base_url")
    OpenAIConfig.OPENAI_API_MODEL.value = values.get("model")


def _env_ref_has_path_separator(env_ref: str) -> bool:
    return "/" in env_ref or "\\" in env_ref


def _invalid_profile_name(env_ref: str) -> bool:
    if env_ref == ".env":
        return False
    profile_name = env_ref.removesuffix(".env")
    return (
        not profile_name
        or profile_name in {".", ".."}
        or ".." in profile_name
        or _env_ref_has_path_separator(profile_name)
    )


def _resolve_openai_env_path(env_ref: str) -> Path:
    env_ref = str(env_ref).strip()
    if not env_ref:
        raise click.ClickException("OpenAI profile name cannot be empty.")

    candidate = Path(env_ref).expanduser()
    if candidate.is_file():
        return candidate

    if _invalid_profile_name(env_ref) or _env_ref_has_path_separator(env_ref):
        raise click.ClickException(
            "Invalid OpenAI profile name. Profile names cannot contain path separators, '.' or '..'; pass an existing .env file path for file-based config."
        )

    profile_path = OpenAIConfig.get_profile_env_file(CHATARCH_ENV_DIR, env_ref)
    if profile_path.exists():
        return profile_path

    raise click.ClickException(
        f"未找到 OpenAI 配置: {env_ref}。可传入 .env 文件路径，或 OpenAI 类型下保存的 profile 名称。"
    )


def _openai_values_from_mapping(values: dict[str, str]) -> dict[str, str | None]:
    return {
        "openai_api_key": values.get("OPENAI_API_KEY"),
        "base_url": values.get("OPENAI_API_BASE"),
        "model": values.get("OPENAI_API_MODEL"),
    }


def _load_dotenv_without_interpolation(env_path: Path) -> dict[str, str]:
    return {
        key: value
        for key, value in dotenv_values(env_path, interpolate=False).items()
        if value is not None
    }


def _reject_unresolved_env_references(values: dict[str, str | None]) -> None:
    for field, value in values.items():
        if isinstance(value, str) and _ENV_VAR_REF_RE.search(value):
            raise click.ClickException(
                f"OpenAI profile field {field} contains an unresolved variable reference; selected profiles are loaded without process-environment interpolation."
            )


def _load_openai_values_from_env_ref(env_ref: str) -> dict[str, str | None]:
    """Load only the explicitly selected OpenAI env file/profile.

    `chatup codex -e PROFILE` is an account-selection boundary. Do not merge
    the selected profile with the active/default ChatEnv profile or process
    environment, otherwise a profile missing `OPENAI_API_KEY` can silently write
    a different account's key into `~/.codex/auth.json`.
    """
    env_path = _resolve_openai_env_path(env_ref)
    values = _openai_values_from_mapping(_load_dotenv_without_interpolation(env_path))
    _reject_unresolved_env_references(values)
    return values


def setup_codex(
    api_key=None,
    base_url=None,
    model=None,
    env_ref=None,
    install_only=False,
    interactive=None,
    log_level="INFO",
):
    _configure_logger(log_level)
    codex_dir = resolve_codex_home()
    if install_only:
        existing, env_values, typed_env_values, env_config = {}, {}, {}, {}
    else:
        existing = _load_existing_codex_config(codex_dir)
        env_values, typed_env_values = split_config_sources(OpenAIConfig, CHATARCH_ENV_DIR)
        env_config = _load_openai_values_from_env_ref(env_ref) if env_ref else {}
    existing_api_key = existing.get("openai_api_key")
    logger.info("Start codex setup")

    if isinstance(base_url, str) and not base_url.strip():
        base_url = None
    if isinstance(model, str) and not model.strip():
        model = None

    if env_ref:
        api_key = resolve_value(
            api_key,
            env_config.get("openai_api_key"),
        )
    else:
        api_key = resolve_value(
            api_key,
            env_config.get("openai_api_key"),
            existing_api_key,
            env_values.get("OPENAI_API_KEY"),
            typed_env_values.get("OPENAI_API_KEY"),
        )
    missing_required = not install_only and not api_key
    has_existing_config = any(
        value for key, value in existing.items() if key != "openai_api_key"
    ) or bool(existing.get("openai_api_key"))
    usage = "Usage: chatup codex [--api-key <openai-api-key>] [--base-url <value>] [--model <value>] [-e <openai-env>] [-i|-I]"
    interactive, can_prompt, force_interactive, auto_interactive, need_prompt = (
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
            message="Missing required OpenAI API key and no TTY is available for interactive prompts.",
            usage=usage,
        )
    except click.Abort:
        logger.error("Missing required OpenAI API key and no TTY available")
        raise

    if install_only and interactive is False and reuse_windows_agent_cli("codex"):
        return
    ensure_nodejs_requirement(
        interactive=interactive,
        can_prompt=can_prompt,
        log_level=log_level,
    )

    install_only, aborted = resolve_install_only_mode(
        need_prompt=need_prompt,
        install_only=install_only,
        can_prompt=can_prompt,
    )
    if aborted:
        return

    if install_only:
        if should_install_global_npm_package(
            "@openai/codex",
            "Codex CLI",
            interactive=interactive,
            can_prompt=can_prompt,
            default_update=True,
        ):
            logger.info("Installing codex cli with npm")
            result = run_npm_command(["install", "-g", "@openai/codex@latest"])
            if result.returncode != 0:
                logger.error("Failed to install codex cli")
                click.echo("Failed to install codex.", err=True)
                if result.stderr:
                    click.echo(result.stderr.strip(), err=True)
                raise click.Abort()
        click.echo("Codex CLI install completed.")
        return

    if need_prompt:
        api_key = prompt_sensitive_value("OPENAI_API_KEY", api_key, _mask_secret)
        if api_key == BACK_VALUE:
            return

        if env_ref:
            base_url = prompt_text_value(
                "base_url (optional)",
                base_url,
                env_config.get("base_url"),
                fallback=DEFAULT_BASE_URL,
            )
        else:
            base_url = prompt_text_value(
                "base_url (optional)",
                base_url,
                env_config.get("base_url"),
                existing.get("base_url"),
                env_values.get("OPENAI_API_BASE"),
                typed_env_values.get("OPENAI_API_BASE"),
                fallback=DEFAULT_BASE_URL,
            )
        if base_url == BACK_VALUE:
            return

        if env_ref:
            model = prompt_text_value(
                "default model (optional)",
                model,
                env_config.get("model"),
                fallback=DEFAULT_MODEL,
            )
        else:
            model = prompt_text_value(
                "default model (optional)",
                model,
                env_config.get("model"),
                existing.get("model"),
                env_values.get("OPENAI_API_MODEL"),
                typed_env_values.get("OPENAI_API_MODEL"),
                fallback=DEFAULT_MODEL,
            )
        if model == BACK_VALUE:
            return

    if not api_key:
        logger.error("Missing OpenAI API key")
        click.echo("Missing OpenAI API key.", err=True)
        raise click.Abort()

    if should_install_global_npm_package(
        "@openai/codex",
        "Codex CLI",
        interactive=interactive,
        can_prompt=can_prompt,
    ):
        logger.info("Installing codex cli with npm")
        result = run_npm_command(["install", "-g", "@openai/codex@latest"])
        if result.returncode != 0:
            logger.error("Failed to install codex cli")
            click.echo("Failed to install codex.", err=True)
            if result.stderr:
                click.echo(result.stderr.strip(), err=True)
            raise click.Abort()

    if env_ref:
        base_url = resolve_value(
            base_url,
            env_config.get("base_url"),
            DEFAULT_BASE_URL,
        )
        model = resolve_value(
            model,
            env_config.get("model"),
            DEFAULT_MODEL,
        )
    else:
        base_url = resolve_value(
            base_url,
            env_config.get("base_url"),
            existing.get("base_url"),
            env_values.get("OPENAI_API_BASE"),
            typed_env_values.get("OPENAI_API_BASE"),
            DEFAULT_BASE_URL,
        )
        model = resolve_value(
            model,
            env_config.get("model"),
            existing.get("model"),
            env_values.get("OPENAI_API_MODEL"),
            typed_env_values.get("OPENAI_API_MODEL"),
            DEFAULT_MODEL,
        )

    codex_dir.mkdir(parents=True, exist_ok=True)

    config_path = codex_dir / "config.toml"
    changed_config = _write_codex_config(config_path, model=model, base_url=base_url)
    auth_path = codex_dir / "auth.json"
    changed_auth = _write_codex_auth(auth_path, api_key)

    click.echo("Codex setup completed.")
    click.echo(f"Config: {config_path}")
    click.echo(f"Auth: {auth_path}")
    if changed_config:
        click.echo("Updated Codex config keys: " + ", ".join(sorted(changed_config)))
    if changed_auth:
        click.echo("Updated Codex secret keys: " + ", ".join(sorted(changed_auth)))
