#!/usr/bin/env bash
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
# Native Linux Launcher for Adaptive Underworld Recon Array (A.U.R.A.)
# Resolves symlinks (e.g. ~/.local/bin/aura) and safely handles spaces in paths.
# ==============================================================================

set -euo pipefail

SCRIPT_PATH="$(readlink -f "${BASH_SOURCE[0]}")"
LINUX_DIR="$(dirname "${SCRIPT_PATH}")"
REPO_ROOT="$(cd "${LINUX_DIR}/.." && pwd)"
SOURCE_DIR="${REPO_ROOT}/A.U.R.A. Source"

AURA_VERSION="$(sed -nE 's/^VERSION[[:space:]]*=[[:space:]]*"([^"]+)".*/\1/p' "${SOURCE_DIR}/core/version.py" 2>/dev/null | head -n 1 || true)"
AURA_VERSION="${AURA_VERSION:-v1.0-beta}"

export PYTHONUTF8=1
export PYTHONIOENCODING=utf-8
export PYTHONDONTWRITEBYTECODE=1
export PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION="${PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION:-python}"

echo "==================================================================="
echo "  [+] Adaptive Underworld Recon Array (A.U.R.A.) - ${AURA_VERSION}"
echo "  Angel Cartel Cybernetics Division — Native Linux Launcher"
echo "==================================================================="
echo ""

# 1. Resolve Python 3.12+ interpreter from unified venv
PYTHON_BIN=""
for CAND in \
    "${SOURCE_DIR}/.venv/bin/python" \
    "${SOURCE_DIR}/requirements/venv/bin/python" \
    "${SOURCE_DIR}/venv/bin/python"; do
    if [ -x "${CAND}" ]; then
        PYTHON_BIN="${CAND}"
        break
    fi
done

if [ -z "${PYTHON_BIN}" ] && command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN="$(command -v python3)"
fi

if [ -z "${PYTHON_BIN}" ]; then
    echo "[X] Error: Python 3.12+ was not found." >&2
    echo "[!] Run '\"${LINUX_DIR}/install.sh\"' to set up A.U.R.A. for your distribution." >&2
    exit 1
fi

# 2. Configure Wayland / XCB display server fallback
if [ "${XDG_SESSION_TYPE:-}" = "wayland" ] || [ -n "${WAYLAND_DISPLAY:-}" ]; then
    export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-wayland;xcb}"
else
    export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-xcb}"
fi

# 3. Configure shared libraries for llama_cpp native extension
for VENV_CAND in "${SOURCE_DIR}/.venv" "${SOURCE_DIR}/requirements/venv" "${SOURCE_DIR}/venv"; do
    if [ -d "${VENV_CAND}/lib" ]; then
        FOUND_LIB="$(find "${VENV_CAND}/lib" -type d -path '*llama_cpp*' -name lib -print -quit 2>/dev/null || true)"
        if [ -n "${FOUND_LIB}" ]; then
            export LD_LIBRARY_PATH="${FOUND_LIB}${LD_LIBRARY_PATH:+:${LD_LIBRARY_PATH}}"
            break
        fi
    fi
done

echo "[+] Launching A.U.R.A. Interface..."
exec "${PYTHON_BIN}" "${SOURCE_DIR}/entry/app.py" "$@"
