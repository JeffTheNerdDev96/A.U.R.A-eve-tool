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
"""Bootstrap Qt6 DLL and plugin paths for venv and frozen PyInstaller installs."""
from __future__ import annotations

import os
import sys
import site
from typing import List, Optional

from core.error_handler import log_soft_failure

_QT_PRELOAD_DLLS = (
    "Qt6Core.dll",
    "Qt6Gui.dll",
    "Qt6Widgets.dll",
)
_WINE_PRELOAD_DLLS = (
    "ucrtbase.dll",
    "msvcp_win.dll",
    "msvcp140.dll",
    "msvcp140_1.dll",
    "msvcp140_2.dll",
    "vcruntime140.dll",
    "vcruntime140_1.dll",
    "concrt140.dll",
    "vccorlib140.dll",
    "icu.dll",
    "icuuc.dll",
    "icuin.dll",
    "d3dcompiler_47.dll",
    "opengl32sw.dll",
    "Qt6Core.dll",
    "Qt6Gui.dll",
    "Qt6Widgets.dll",
)
# Retain os.add_dll_directory() handles so GC does not unregister them.
_DLL_DIR_HANDLES: list = []


def is_wine_or_proton() -> bool:
    """Detect if running under Wine or Proton compatibility layer on Linux."""
    if sys.platform != "win32":
        return False
    try:
        import ctypes
        if hasattr(ctypes.cdll.ntdll, "wine_get_version"):
            return True
    except (OSError, AttributeError) as exc:
        log_soft_failure("bootstrap_runtime.is_wine_or_proton", exc)
    for var in ("WINEPREFIX", "PROTON_VERSION", "STEAM_COMPAT_DATA_PATH", "WINEDLLOVERRIDES"):
        if os.environ.get(var):
            return True
    return False


def _add_dll_dir(path: str) -> None:
    if path and os.path.isdir(path) and hasattr(os, "add_dll_directory"):
        try:
            handle = os.add_dll_directory(path)
            if handle is not None:
                _DLL_DIR_HANDLES.append(handle)
        except OSError:
            pass


def _win_isolate_dll_search(qt_bin: str, meipass: Optional[str] = None) -> None:
    """Restrict kernel DLL search order on native Windows (skipped under Wine/Proton)."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        kernel32 = ctypes.windll.kernel32
        if not is_wine_or_proton():
            # LOAD_LIBRARY_SEARCH_DEFAULT_DIRS | LOAD_LIBRARY_SEARCH_USER_DIRS | LOAD_LIBRARY_SEARCH_SYSTEM32
            try:
                kernel32.SetDefaultDllDirectories(0x1000 | 0x400 | 0x800)
            except OSError:
                pass
        target_dir = qt_bin if (qt_bin and os.path.isdir(qt_bin)) else (meipass if (meipass and os.path.isdir(meipass)) else None)
        if target_dir and not is_wine_or_proton():
            try:
                kernel32.SetDllDirectoryW(target_dir)
            except OSError:
                pass
    except Exception as exc:
        log_soft_failure("bootstrap_runtime._win_isolate_dll_search", exc)


def _sanitize_path_for_qt(qt_bin: str, meipass: Optional[str] = None) -> None:
    """Ensure bundled Qt6 DLLs and _MEIPASS take precedence on PATH."""
    system_root = os.environ.get("SystemRoot", "C:\\Windows")
    system32 = os.path.join(system_root, "System32")

    prepend_dirs: List[str] = []
    if meipass and os.path.isdir(meipass):
        prepend_dirs.append(meipass)
        pyqt6_dir = os.path.join(meipass, "PyQt6")
        if os.path.isdir(pyqt6_dir):
            prepend_dirs.append(pyqt6_dir)
        wine_meipass = os.path.join(meipass, "wine_dlls")
        if is_wine_or_proton() and os.path.isdir(wine_meipass):
            prepend_dirs.append(wine_meipass)
    if qt_bin and os.path.isdir(qt_bin) and qt_bin not in prepend_dirs:
        prepend_dirs.append(qt_bin)

    current_path = os.environ.get("PATH", "")

    if is_wine_or_proton():
        # In Wine / Proton, prepend bundled directories without rewriting system paths
        parts = [d for d in prepend_dirs if d not in current_path]
        if parts:
            os.environ["PATH"] = os.pathsep.join(parts) + os.pathsep + current_path
    else:
        # On native Windows, place bundled paths first, then System32 and existing PATH
        safe_parts = list(prepend_dirs)
        if system32 not in safe_parts:
            safe_parts.append(system32)
        if system_root not in safe_parts:
            safe_parts.append(system_root)
        for p in current_path.split(os.pathsep):
            if p and p not in safe_parts:
                safe_parts.append(p)
        os.environ["PATH"] = os.pathsep.join(safe_parts)


def _preload_qt_dlls(qt_bin: str, meipass: Optional[str] = None) -> List[str]:
    """Load bundled Qt6 DLLs by absolute path before PyQt extension import."""
    if sys.platform != "win32":
        return []
    errors: List[str] = []
    import ctypes

    search_dirs: List[str] = []
    if meipass and os.path.isdir(meipass):
        pyqt6_dir = os.path.join(meipass, "PyQt6")
        if os.path.isdir(pyqt6_dir):
            search_dirs.append(pyqt6_dir)
        wine_meipass = os.path.join(meipass, "wine_dlls")
        if is_wine_or_proton() and os.path.isdir(wine_meipass):
            search_dirs.append(wine_meipass)
        search_dirs.append(meipass)

    _this_dir = os.path.dirname(os.path.abspath(__file__))
    app_root = os.path.dirname(_this_dir) if os.path.basename(_this_dir) == "bootstrap" else _this_dir
    wine_dlls = os.path.join(app_root, "bootstrap", "wine_dlls")

    # In Wine / Proton, include fallback DLLs directory in preload search
    if is_wine_or_proton() and os.path.isdir(wine_dlls):
        search_dirs.append(wine_dlls)

    if qt_bin and os.path.isdir(qt_bin) and qt_bin not in search_dirs:
        search_dirs.append(qt_bin)

    preload_list = _WINE_PRELOAD_DLLS if is_wine_or_proton() else _QT_PRELOAD_DLLS
    loaded: set[str] = set()
    for name in preload_list:
        for sdir in search_dirs:
            path = os.path.join(sdir, name)
            if os.path.isfile(path) and name not in loaded:
                try:
                    # 0x00000008 = LOAD_WITH_ALTERED_SEARCH_PATH
                    ctypes.WinDLL(path, mode=0x00000008)
                    loaded.add(name)
                except OSError as exc:
                    errors.append(f"{name}: {exc} ({path})")
                break

    return errors


def _apply_qt_dirs(
    qt_bin: str,
    qt_plugins: str,
    qt_platforms: str,
    meipass: Optional[str] = None,
    sanitize_path: bool = False,
) -> List[str]:
    if meipass:
        _add_dll_dir(meipass)
        _add_dll_dir(os.path.join(meipass, "PyQt6"))
        wine_meipass = os.path.join(meipass, "wine_dlls")
        if is_wine_or_proton() and os.path.isdir(wine_meipass):
            _add_dll_dir(wine_meipass)

    _this_dir = os.path.dirname(os.path.abspath(__file__))
    app_root = os.path.dirname(_this_dir) if os.path.basename(_this_dir) == "bootstrap" else _this_dir
    wine_dlls = os.path.join(app_root, "bootstrap", "wine_dlls")

    # In Wine / Proton, register fallback DLL directory and prepend to PATH
    if is_wine_or_proton() and os.path.isdir(wine_dlls):
        _add_dll_dir(wine_dlls)
        path_env = os.environ.get("PATH", "")
        if wine_dlls not in path_env:
            os.environ["PATH"] = wine_dlls + os.pathsep + path_env

    for path in (qt_bin, qt_plugins, qt_platforms):
        _add_dll_dir(path)

    if qt_plugins and os.path.isdir(qt_plugins):
        os.environ["QT_PLUGIN_PATH"] = qt_plugins
        if qt_platforms and os.path.isdir(qt_platforms):
            os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = qt_platforms

    _win_isolate_dll_search(qt_bin, meipass=meipass)
    if sanitize_path:
        _sanitize_path_for_qt(qt_bin, meipass=meipass)
    elif qt_bin and os.path.isdir(qt_bin):
        path_env = os.environ.get("PATH", "")
        if qt_bin not in path_env:
            os.environ["PATH"] = qt_bin + os.pathsep + path_env

    return _preload_qt_dlls(qt_bin, meipass=meipass)


def _find_pyqt6_qt6_dirs() -> tuple:
    candidates: List[str] = []
    try:
        candidates.extend(site.getsitepackages())
    except Exception as exc:
        log_soft_failure("bootstrap_runtime._find_pyqt6_qt6_dirs.getsitepackages", exc)
    try:
        user_site = site.getusersitepackages()
        if user_site:
            candidates.append(user_site)
    except Exception as exc:
        log_soft_failure("bootstrap_runtime._find_pyqt6_qt6_dirs.getusersitepackages", exc)

    _this_dir = os.path.dirname(os.path.abspath(__file__))
    app_root = os.path.dirname(_this_dir) if os.path.basename(_this_dir) == "bootstrap" else _this_dir
    candidates.append(os.path.join(app_root, "requirements", "venv", "Lib", "site-packages"))
    candidates.append(os.path.join(app_root, "venv", "Lib", "site-packages"))

    seen: set[str] = set()
    for sp in candidates:
        if not sp:
            continue
        norm = os.path.normcase(os.path.abspath(sp))
        if norm in seen or not os.path.isdir(sp):
            continue
        seen.add(norm)
        qt_root = os.path.join(sp, "PyQt6", "Qt6")
        qt_bin = os.path.join(qt_root, "bin")
        qt_plugins = os.path.join(qt_root, "plugins")
        if os.path.isdir(qt_bin):
            return qt_bin, qt_plugins, os.path.join(qt_plugins, "platforms")

    for sp in candidates:
        if not sp or not os.path.isdir(sp):
            continue
        for root, dirs, _ in os.walk(sp):
            if "PyQt6" in dirs:
                qt_root = os.path.join(root, "PyQt6", "Qt6")
                qt_bin = os.path.join(qt_root, "bin")
                if os.path.isdir(qt_bin):
                    qt_plugins = os.path.join(qt_root, "plugins")
                    return qt_bin, qt_plugins, os.path.join(qt_plugins, "platforms")
            dirs[:] = [d for d in dirs if d != "__pycache__"]

    return None, None, None


def configure_frozen_qt_paths() -> List[str]:
    """Configure Qt6 DLL paths for PyInstaller onefile (_MEIPASS) installs."""
    diagnostics: List[str] = []
    meipass = getattr(sys, "_MEIPASS", None)
    if not meipass:
        diagnostics.append("_MEIPASS not set")
        return diagnostics

    diagnostics.append(f"_MEIPASS={meipass}")
    diagnostics.append(f"is_wine_or_proton={is_wine_or_proton()}")
    _add_dll_dir(meipass)
    _add_dll_dir(os.path.join(meipass, "PyQt6"))

    qt_root = os.path.join(meipass, "PyQt6", "Qt6")
    qt_bin = os.path.join(qt_root, "bin")
    qt_plugins = os.path.join(qt_root, "plugins")
    qt_platforms = os.path.join(qt_plugins, "platforms")
    diagnostics.append(f"qt_bin exists={os.path.isdir(qt_bin)} path={qt_bin}")

    if not os.path.isdir(qt_bin):
        diagnostics.append("PyQt6/Qt6/bin missing in frozen bundle")
        return diagnostics

    preload_errors = _apply_qt_dirs(
        qt_bin, qt_plugins, qt_platforms, meipass=meipass, sanitize_path=True
    )
    diagnostics.append(f"PATH={os.environ.get('PATH', '')[:500]}")
    diagnostics.extend(preload_errors)
    return diagnostics


def configure_linux_display_server() -> str:
    """Configure Qt6 display server on Linux (native Wayland with XCB fallback)."""
    session_type = os.environ.get("XDG_SESSION_TYPE", "").lower()
    wayland_display = os.environ.get("WAYLAND_DISPLAY", "")
    if session_type == "wayland" or wayland_display:
        os.environ.setdefault("QT_QPA_PLATFORM", "wayland;xcb")
        return os.environ["QT_QPA_PLATFORM"]
    os.environ.setdefault("QT_QPA_PLATFORM", "xcb")
    return os.environ["QT_QPA_PLATFORM"]


def _find_pyqt6_plugin_dirs_posix() -> List[str]:
    """Find candidate PyQt6 plugin directories on POSIX / Linux hosts."""
    candidates: List[str] = []
    for prefix in (sys.prefix, sys.base_prefix):
        py_ver = f"python{sys.version_info.major}.{sys.version_info.minor}"
        candidates.append(os.path.join(prefix, "lib", py_ver, "site-packages", "PyQt6", "Qt6", "plugins"))
        candidates.append(os.path.join(prefix, "lib", "site-packages", "PyQt6", "Qt6", "plugins"))
    try:
        user_site = site.getusersitepackages()
        if isinstance(user_site, str):
            candidates.append(os.path.join(user_site, "PyQt6", "Qt6", "plugins"))
    except Exception:
        pass
    candidates.extend([
        "/usr/lib/x86_64-linux-gnu/qt6/plugins",
        "/usr/lib64/qt6/plugins",
        "/usr/lib/qt6/plugins",
    ])
    return [c for c in candidates if os.path.isdir(c)]


def configure_qt_plugin_paths() -> Optional[str]:
    """Configure Qt6 platform and plugin paths on POSIX / Linux hosts."""
    configure_linux_display_server()
    os.environ.setdefault("QT_ENABLE_HIGHDPI_SCALING", "1")
    os.environ.setdefault("QT_AUTO_SCREEN_SCALE_FACTOR", "1")
    plugin_dirs = _find_pyqt6_plugin_dirs_posix()
    if not plugin_dirs:
        return None
    primary = plugin_dirs[0]
    existing = os.environ.get("QT_PLUGIN_PATH", "")
    if existing:
        if primary not in existing.split(os.pathsep):
            os.environ["QT_PLUGIN_PATH"] = f"{primary}{os.pathsep}{existing}"
    else:
        os.environ["QT_PLUGIN_PATH"] = primary
    platforms_dir = os.path.join(primary, "platforms")
    if os.path.isdir(platforms_dir):
        os.environ.setdefault("QT_QPA_PLATFORM_PLUGIN_PATH", platforms_dir)
    return primary


def bootstrap_qt_runtime() -> None:
    """Canonical cross-platform entrypoint to bootstrap Qt6 before importing PyQt6."""
    configure_qt_paths()


def configure_qt_paths() -> None:
    """Configure PyQt6 DLL/plugin paths on Windows/Proton or Wayland/XCB plugin paths on Linux."""
    if sys.platform != "win32":
        configure_linux_display_server()
        if not getattr(sys, "frozen", False):
            configure_qt_plugin_paths()
        return

    if getattr(sys, "frozen", False):
        configure_frozen_qt_paths()
        return

    qt_bin, qt_plugins, qt_platforms = _find_pyqt6_qt6_dirs()
    if not qt_bin:
        return
    _apply_qt_dirs(qt_bin, qt_plugins, qt_platforms, sanitize_path=False)


