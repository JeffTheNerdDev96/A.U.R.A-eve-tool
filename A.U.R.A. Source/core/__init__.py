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
A.U.R.A. Core Infrastructure Package.
Provides the async EventBus, typed event definitions, subsystem base contracts, configuration, lifecycle, and safety utilities.
"""

from .events import BaseEvent
from .base_subsystem import BaseSubsystem
from .config import config, AppConfig
from .error_handler import AURAErrorCode, AURAException, log_diagnostic_error, log_soft_failure, format_error_html
from .input_safety import (
    escape_html, strip_control_chars, clamp_text, safe_display_text,
    is_path_under, is_safe_log_file, wrap_untrusted
)
from .lifecycle import cleanup_temp_files, shutdown_application, install_thread_excepthook
from .paths import (
    get_app_root, get_models_dir, get_data_dir, get_logs_dir,
    get_assets_dir, get_app_icon_path, get_checksum_path, get_bootstrap_dir, find_model_path
)
from .version import (
    VERSION, __version__, APP_VERSION, PUBLISHER, LICENSE,
    COMPANY_URL, PRODUCT_NAME, INSTALL_DIR_NAME, INSTALLER_EXE_NAME,
    APP_EXE_NAME, MODEL_FOLDER, MODEL_FILE, MODEL_DOWNLOAD_REVISION,
    MODEL_DOWNLOAD_URL, MODEL_SHA256
)

__all__ = [
    "BaseEvent", "get_event_bus", "EventBus", "BaseSubsystem",
    "config", "AppConfig",
    "AURAErrorCode", "AURAException", "log_diagnostic_error", "log_soft_failure", "format_error_html",
    "escape_html", "strip_control_chars", "clamp_text", "safe_display_text",
    "is_path_under", "is_safe_log_file", "wrap_untrusted",
    "cleanup_temp_files", "shutdown_application", "install_thread_excepthook",
    "lookup_ship", "get_tactical_grounding", "SHIP_DATABASE",
    "get_app_root", "get_models_dir", "get_data_dir", "get_logs_dir",
    "get_assets_dir", "get_app_icon_path", "get_checksum_path", "get_bootstrap_dir", "find_model_path",
    "VERSION", "__version__", "APP_VERSION", "PUBLISHER", "LICENSE",
    "COMPANY_URL", "PRODUCT_NAME", "INSTALL_DIR_NAME", "INSTALLER_EXE_NAME",
    "APP_EXE_NAME", "MODEL_FOLDER", "MODEL_FILE", "MODEL_DOWNLOAD_REVISION",
    "MODEL_DOWNLOAD_URL", "MODEL_SHA256",
]


def __getattr__(name: str):
    # Lazy-load EventBus to avoid importing PyQt6 during headless core imports.
    if name in ("get_event_bus", "EventBus"):
        from .event_bus import get_event_bus, EventBus
        globals()["get_event_bus"] = get_event_bus
        globals()["EventBus"] = EventBus
        return globals()[name]
    # Lazy-load eve_data to avoid requiring data/eve_dogma.sqlite in frozen launcher/setup stubs.
    if name in ("lookup_ship", "get_tactical_grounding", "SHIP_DATABASE"):
        from .eve_data import lookup_ship, get_tactical_grounding, SHIP_DATABASE
        globals()["lookup_ship"] = lookup_ship
        globals()["get_tactical_grounding"] = get_tactical_grounding
        globals()["SHIP_DATABASE"] = SHIP_DATABASE
        return globals()[name]
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")

