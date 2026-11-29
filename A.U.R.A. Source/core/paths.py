# -*- coding: utf-8 -*-
# ==============================================================================
# Adaptive Underworld Recon Array (A.U.R.A.)
# Copyright (C) 2026 JeffTheNerdDev96
#
# SPDX-License-Identifier: AGPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 JeffTheNerdDev96
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU Affero General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU Affero General Public License for more details.
#
# You should have received a copy of the GNU Affero General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.
# ==============================================================================
"""
Canonical Path Resolver for Adaptive Underworld Recon Array (A.U.R.A.) — Cross-Platform.
Provides single-source-of-truth, frozen-aware (PyInstaller), and symlink-safe path resolution
for app root, models, map data, logs, assets, and runtime dependencies.
  - Windows: Local source/install hierarchy, %LOCALAPPDATA% / %APPDATA%, and Program Files.
  - Linux / POSIX: FreeDesktop XDG Base Directory (XDG_DATA_HOME / XDG_CONFIG_HOME / XDG_CACHE_HOME)
    plus native hierarchies (/opt/aura, /usr/share/aura, /usr/local/share/aura).
Environment overrides: AURA_DATA_DIR, AURA_CONFIG_DIR, AURA_CACHE_DIR, AURA_LOG_DIR, AURA_MODEL_DIR.
"""
from __future__ import annotations

import os
import sys
from typing import Optional


def _is_win() -> bool:
    return sys.platform == "win32"


def _ensure_dir(path: str) -> str:
    try:
        os.makedirs(path, exist_ok=True)
    except OSError:
        pass
    return path


def _env_override(name: str) -> Optional[str]:
    value = (os.environ.get(name) or "").strip()
    return value or None


def get_xdg_data_home() -> str:
    """Per-user data directory (~/.local/share/aura on POSIX or %LOCALAPPDATA%\\aura on Windows)."""
    override = _env_override("AURA_DATA_DIR")
    if override:
        return _ensure_dir(override)
    if _is_win():
        base = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local")
    else:
        base = os.environ.get("XDG_DATA_HOME") or os.path.expanduser("~/.local/share")
    return _ensure_dir(os.path.join(base, "aura"))


def get_xdg_config_home() -> str:
    """Per-user configuration directory (~/.config/aura on POSIX or %APPDATA%\\aura on Windows)."""
    override = _env_override("AURA_CONFIG_DIR")
    if override:
        return _ensure_dir(override)
    if _is_win():
        base = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Roaming")
    else:
        base = os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")
    return _ensure_dir(os.path.join(base, "aura"))


def get_xdg_cache_home() -> str:
    """Per-user cache directory (~/.cache/aura on POSIX or %LOCALAPPDATA%\\aura\\cache on Windows)."""
    override = _env_override("AURA_CACHE_DIR")
    if override:
        return _ensure_dir(override)
    if _is_win():
        base = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Local")
        return _ensure_dir(os.path.join(base, "aura", "cache"))
    base = os.environ.get("XDG_CACHE_HOME") or os.path.expanduser("~/.cache")
    return _ensure_dir(os.path.join(base, "aura"))


def get_app_root() -> str:
    """
    Returns the absolute path to the root directory of the application.
    - If running under PyInstaller bundle: returns sys._MEIPASS or executable directory.
    - If running from source: returns the 'A.U.R.A. Source' root directory.
    """
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass and os.path.isdir(meipass):
        return os.path.abspath(meipass)

    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))

    this_file = os.path.abspath(__file__)
    core_dir = os.path.dirname(this_file)
    return os.path.dirname(core_dir)


def get_config_dir() -> str:
    """Returns the per-user configuration directory."""
    return get_xdg_config_home()


def get_models_dir(model_folder: str = "phi-4-mini") -> str:
    """Returns the models directory path, preferring an app-local copy if present or on Windows."""
    override = _env_override("AURA_MODEL_DIR")
    if override:
        return override
    local_models = os.path.join(get_app_root(), "models", model_folder)
    if _is_win() or os.path.isdir(local_models):
        return local_models
    return _ensure_dir(os.path.join(get_xdg_data_home(), "models", model_folder))


def get_data_dir() -> str:
    """Returns the bundled data directory path."""
    return os.path.join(get_app_root(), "data")


def get_logs_dir() -> str:
    """Returns the logs directory path and ensures it exists.

    Defaults to per-user writable data dir (%LOCALAPPDATA%\\aura\\logs on Windows,
    ~/.local/share/aura/logs on POSIX) so Program Files / read-only installs never fail (PLT-01).
    Set AURA_PORTABLE=1 or AURA_LOG_DIR to override.
    """
    override = _env_override("AURA_LOG_DIR")
    if override:
        return _ensure_dir(override)
    if _env_override("AURA_PORTABLE") in ("1", "true", "TRUE", "yes"):
        return _ensure_dir(os.path.join(get_app_root(), "logs"))
    xdg_logs = os.path.join(get_xdg_data_home(), "logs")
    if _ensure_dir(xdg_logs) and os.path.isdir(xdg_logs):
        return xdg_logs
    return _ensure_dir(os.path.join(get_app_root(), "logs"))


def get_assets_dir() -> str:
    """Returns the assets directory path."""
    return os.path.join(get_app_root(), "assets")


def get_app_icon_path() -> str:
    """Returns the application icon path (.png on POSIX, .ico on Windows)."""
    if not _is_win():
        png_path = os.path.join(get_assets_dir(), "brand", "app_icon.png")
        if os.path.isfile(png_path):
            return png_path
    return os.path.join(get_assets_dir(), "brand", "app_icon.ico")


def get_checksum_path() -> str:
    """Returns the payload checksum manifest path."""
    return os.path.join(get_data_dir(), "checksums.sha256")


def get_bootstrap_dir() -> str:
    """Returns the bootstrap directory path."""
    return os.path.join(get_app_root(), "bootstrap")


def find_model_path(model_folder: str = "phi-4-mini", model_file: str = "model_q4.gguf") -> Optional[str]:
    """
    Scans candidate directories to locate the GGUF model weights file.
    Supports source tree, PyInstaller bundles, XDG data home, Linux system installs,
    and Windows user/system install paths.
    """
    app_root = get_app_root()
    home = os.path.expanduser("~")
    exe_dir = os.path.dirname(sys.executable)
    local_app_data = os.environ.get("LOCALAPPDATA", "")
    user_prof = os.environ.get("USERPROFILE", "")
    override = _env_override("AURA_MODEL_DIR")

    candidates = []
    meipass = getattr(sys, "_MEIPASS", None)
    if meipass:
        candidates.append(os.path.join(meipass, "models", model_folder, model_file))
    if override:
        candidates.append(os.path.join(override, model_folder, model_file))
        candidates.append(os.path.join(override, model_file))

    candidates.extend([
        os.path.join(app_root, "models", model_folder, model_file),
        os.path.join(exe_dir, "models", model_folder, model_file),
        os.path.join(os.path.dirname(exe_dir), "models", model_folder, model_file),
        os.path.join(app_root, "..", "models", model_folder, model_file),
    ])

    if _is_win():
        candidates.extend([
            os.path.join(local_app_data, "Programs", "A.U.R.A.", "models", model_folder, model_file),
            os.path.join(user_prof, "AppData", "Local", "Programs", "A.U.R.A.", "models", model_folder, model_file),
            os.path.join(r"C:\Program Files", "A.U.R.A.", "models", model_folder, model_file),
        ])
    else:
        data_home = get_xdg_data_home()
        candidates.extend([
            os.path.join(data_home, "models", model_folder, model_file),
            os.path.join(home, ".local", "share", "aura", "models", model_folder, model_file),
            os.path.join("/opt", "aura", "models", model_folder, model_file),
            os.path.join("/usr", "share", "aura", "models", model_folder, model_file),
            os.path.join("/usr", "local", "share", "aura", "models", model_folder, model_file),
        ])

    for path in candidates:
        if path and os.path.isfile(path) and os.path.getsize(path) > 1_000_000:
            return os.path.abspath(path)

    return None
