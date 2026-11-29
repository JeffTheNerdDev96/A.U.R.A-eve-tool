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
Input sanitization helpers for untrusted text (chat, EVE logs, attachments, paste).
"""
from __future__ import annotations

import html
import os
import re
import threading
import time
from typing import Any

# Default caps (overridden by config at runtime where applicable)
MAX_CHAT_CHARS = 16_000
MAX_ATTACHMENT_BYTES = 8 * 1024 * 1024
MAX_LOG_READ_BYTES = 512 * 1024
MAX_LLM_CONTEXT_CHARS = 24_000
MAX_LINE_CHARS = 8_192
MAX_IMAGE_PIXELS = 25_000_000
MAX_PDF_PAGES = 200
MAX_DOCX_PARAGRAPHS = 2_000

_CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def escape_html(text: str) -> str:
    """Escape text for safe insertion into Qt rich-text HTML."""
    if not text:
        return ""
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")
    return html.escape(normalized, quote=True)


def strip_control_chars(text: str) -> str:
    """Remove C0 control characters except newline and tab."""
    if not text:
        return ""
    return _CONTROL_RE.sub("", text)


def clamp_text(text: str, max_chars: int, suffix: str = "…") -> str:
    """Truncate text to max_chars, appending suffix when clipped."""
    if max_chars <= 0:
        return ""
    if not text or len(text) <= max_chars:
        return text
    if len(suffix) >= max_chars:
        return text[:max_chars]
    return text[: max_chars - len(suffix)] + suffix


def safe_display_text(text: str, max_chars: int = MAX_CHAT_CHARS) -> str:
    """Plain display string: strip controls and clamp length."""
    return clamp_text(strip_control_chars(text or ""), max_chars)


_REALPATH_CACHE: dict[str, tuple[str, float]] = {}
_REALPATH_CACHE_MAX = 512
_REALPATH_CACHE_TTL_SEC = 5.0
_REALPATH_LOCK = threading.Lock()


def _cached_realpath(path: str) -> str:
    """
    Thread-safe realpath() with a bounded, short-TTL memo.

    LiveChatMonitor revalidates every tailed log file against every allowed root
    on each 400 ms poll; the 5s TTL prevents stale symlink resolution.
    """
    now = time.monotonic()
    with _REALPATH_LOCK:
        entry = _REALPATH_CACHE.get(path)
        if entry is not None and (now - entry[1]) < _REALPATH_CACHE_TTL_SEC:
            return entry[0]
    resolved = os.path.realpath(os.path.abspath(path))
    with _REALPATH_LOCK:
        if len(_REALPATH_CACHE) >= _REALPATH_CACHE_MAX:
            _REALPATH_CACHE.clear()
        _REALPATH_CACHE[path] = (resolved, now)
    return resolved


def is_path_under(base: str, path: str) -> bool:
    """True when path resolves to a location under base (symlink-safe)."""
    if not base or not path:
        return False
    try:
        base_real = _cached_realpath(base)
        path_real = _cached_realpath(path)
        common = os.path.commonpath([base_real, path_real])
        return common == base_real
    except (OSError, ValueError):
        return False


def is_safe_log_file(base_dir: str, filepath: str) -> bool:
    """Regular file under base_dir (not a symlink)."""
    if not is_path_under(base_dir, filepath):
        return False
    try:
        if not os.path.isfile(filepath):
            return False
        if os.path.islink(filepath):
            return False
        return True
    except OSError:
        return False


_CHATML_TOKEN_RE = re.compile(r"<\|[^|\r\n]{1,40}\|>")


def wrap_untrusted(label: str, content: str, max_chars: int | None = None) -> str:
    """Delimit untrusted content for LLM prompts, neutralizing delimiter breakouts and ChatML tokens."""
    body = strip_control_chars(content or "")
    # Neutralize ChatML / special control tokens (e.g. <|im_start|>, <|im_end|>, <|system|>)
    body = _CHATML_TOKEN_RE.sub("[redacted-token]", body)
    # Neutralize any embedded closing/opening tags for this delimiter label
    safe_label = re.escape(label)
    body = re.sub(rf"\[/?{safe_label}\]", f"(/{label})", body, flags=re.IGNORECASE)
    if max_chars is not None:
        body = clamp_text(body, max_chars)
    return f"[{label}]\n{body}\n[/{label}]"


def parse_float_safe(val_str: Any) -> float:
    """
    Safely parses floating-point strings across international locales (English and European),
    accounting for comma or dot decimals, thousands separators (comma, dot, space, NBSP),
    and invalid tokens without throwing ValueError.
    """
    if val_str is None:
        return 0.0
    if isinstance(val_str, (int, float)):
        return float(val_str)
    s = str(val_str).strip().replace(" ", "").replace("\u00a0", "").replace("\u202f", "")
    if not s:
        return 0.0
    if "," in s and "." in s:
        if s.rfind(",") < s.rfind("."):
            s = s.replace(",", "")
        else:
            s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        parts = s.split(",")
        if len(parts) == 2 and (len(parts[1]) in (1, 2) or parts[0].lstrip("-+0") == ""):
            s = s.replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "." in s:
        parts = s.split(".")
        # Only treat dots as thousands separators when multi-group (e.g. "1.250.000").
        # Single-dot values like "1.250" or "1.500" are standard English decimal floats (COR-01).
        if len(parts) > 2:
            s = s.replace(".", "")
    try:
        return float(s)
    except (ValueError, OverflowError):
        return 0.0

