"""Read-only Windows discovery and release selection for CC Switch."""
from __future__ import annotations

import os
from pathlib import Path
import re
from typing import Any


# https://github.com/farion1231/cc-switch/releases/expanded_assets/v4.0.59
VERSION = "4.0.59"
MSI_SHA256 = {
    "x64": "e02dcbd7bdc820192f054edbd049ef1facf28a4549e18eda3cd0623d4680b193",
    "arm64": "6cccd9d550c606a131c43685ff2af0a1b2600ae0e77e8609780c4c1eab01439c",
}


def plan_msi(machine: str) -> dict[str, Any]:
    if machine.lower() in {"amd64", "x86_64", "x64"}:
        arch = "x64"
    elif machine.lower() in {"arm64", "aarch64"}:
        arch = "arm64"
    else:
        raise RuntimeError(f"CC Switch requires Windows x64 or ARM64, got {machine}.")
    suffix = "-arm64" if arch == "arm64" else ""
    filename = f"CC-Switch-v{VERSION}-Windows{suffix}.msi"
    local = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local")
    return {
        "method": "windows_msi", "download_version": VERSION, "filename": filename,
        "url": f"https://github.com/farion1231/cc-switch/releases/download/v{VERSION}/{filename}",
        "sha256": MSI_SHA256[arch],
        "path": str(local / "Programs/CC Switch/cc-switch.exe"),
        "command": ["msiexec.exe", "/i", filename, "/qn", "/norestart"],
    }


def _registered_directory() -> Path | None:
    """Match the upstream WiX InstallDir searches, including the legacy value."""
    import winreg

    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\ccswitch\CC Switch") as key:
            for name in ("InstallDir", ""):
                try:
                    value, kind = winreg.QueryValueEx(key, name)
                except FileNotFoundError:
                    continue
                if (kind != winreg.REG_SZ or not value or not Path(value).is_absolute()
                        or value.startswith(("\\\\", "//"))):
                    raise RuntimeError("Invalid CC Switch installation directory in the registry.")
                return Path(value)
    except FileNotFoundError:
        pass
    return None


def _product_info(binary: Path) -> tuple[str, str, str]:
    """Read PE version resources without loading or running the application."""
    import ctypes

    version = ctypes.WinDLL("version.dll", winmode=0x800)  # LOAD_LIBRARY_SEARCH_SYSTEM32
    size = version.GetFileVersionInfoSizeW(str(binary), None)
    if not size:
        raise RuntimeError(f"Missing CC Switch version information: {binary}.")
    data = ctypes.create_string_buffer(size)
    if not version.GetFileVersionInfoW(str(binary), 0, size, data):
        raise RuntimeError(f"Cannot read CC Switch version information: {binary}.")

    def query(field: str, unit_size: int) -> tuple[int, int]:
        pointer = ctypes.c_void_p()
        length = ctypes.c_uint()
        ok = version.VerQueryValueW(data, field, ctypes.byref(pointer), ctypes.byref(length))
        start = ctypes.addressof(data)
        if (not ok or not pointer.value or not length.value
                or not start <= pointer.value <= start + size - length.value * unit_size):
            raise RuntimeError(f"Missing CC Switch product metadata: {binary}.")
        return pointer.value, length.value

    translation, length = query(r"\VarFileInfo\Translation", 1)
    if length < 4:
        raise RuntimeError(f"Missing CC Switch language information: {binary}.")
    language, codepage = (ctypes.c_ushort * 2).from_address(translation)
    table = f"\\StringFileInfo\\{language:04x}{codepage:04x}\\"

    def string(name: str) -> str:
        address, count = query(table + name, ctypes.sizeof(ctypes.c_wchar))
        return ctypes.wstring_at(address, count).rstrip("\0")

    return string("ProductName"), string("CompanyName"), string("ProductVersion")


def detect(default: Path) -> dict[str, str] | None:
    registered = _registered_directory()
    directories = [registered] if registered else []
    directories.extend([default.parent, default.parents[2] / "CC Switch"])
    for variable in ("ProgramW6432", "ProgramFiles", "ProgramFiles(x86)"):
        if root := os.environ.get(variable):
            directories.append(Path(root) / "CC Switch")
    conflict = None
    for directory in dict.fromkeys(directories):
        binary = directory / "cc-switch.exe"
        if directory.is_symlink() or binary.is_symlink():
            conflict = f"Refusing to replace a linked CC Switch installation: {directory}."
            continue
        if binary.is_file():
            try:
                product, company, release = _product_info(binary)
            except RuntimeError as exc:
                conflict = str(exc)
                continue
            if (product != "CC Switch" or company != "CC Switch"
                    or not re.fullmatch(r"\d+\.\d+\.\d+(?:\.\d+)?", release)):
                conflict = f"Cannot verify CC Switch product or version: {binary}."
                continue
            return {"path": str(binary), "binary": str(binary), "version": release}
        if directory == registered or directory.exists():
            conflict = f"CC Switch executable missing at {binary}. Refusing to overwrite existing files."
    if conflict:
        raise RuntimeError(conflict)
    return None
