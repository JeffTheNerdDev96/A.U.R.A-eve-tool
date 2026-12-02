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
# Unified Native Linux Installer for Adaptive Underworld Recon Array (A.U.R.A.)
# Supports: Debian/Ubuntu, Fedora, Arch Linux, and openSUSE (Experimental).
#
# Usage:
#   ./linux/install.sh [options]
#
# Options:
#   --backend <cpu|vulkan|cuda>   Select llama-cpp-python backend (default: prompt)
#   --with-model                  Download Microsoft Phi-4 Mini GGUF (~2.5 GB)
#   --no-model                    Skip Microsoft Phi-4 Mini GGUF download
#   --no-voip                     Skip Mumble VOIP (pymumble) installation
#   --openvino                    Install optional OpenVINO runtime (EXPERIMENTAL)
#   --install-uv                  Allow automatic uv install if Python != 3.12/3.13
#   --skip-sys-pkgs               Skip sudo system package installation
#   -h, --help                    Show this help message
# ==============================================================================

set -euo pipefail

SCRIPT_PATH="$(readlink -f "${BASH_SOURCE[0]}")"
LINUX_DIR="$(dirname "${SCRIPT_PATH}")"
REPO_ROOT="$(cd "${LINUX_DIR}/.." && pwd)"
SOURCE_DIR="${REPO_ROOT}/A.U.R.A. Source"
VENV_DIR="${SOURCE_DIR}/.venv"

AURA_VERSION="$(sed -nE 's/^VERSION[[:space:]]*=[[:space:]]*"([^"]+)".*/\1/p' "${SOURCE_DIR}/core/version.py" 2>/dev/null | head -n 1 || true)"
AURA_VERSION="${AURA_VERSION:-v1.0-beta}"
LLAMA_MIN_VER="0.3.36"
UV_VERSION="0.13.12"
UV_INSTALLER_URL="https://github.com/astral-sh/uv/releases/download/${UV_VERSION}/uv-installer.sh"
UV_INSTALLER_SHA256="7652f135d4710dcc40f4b243598d94a72b4f13bad3115ce560d66240fb6681a5"

BACKEND=""
MODEL_CHOICE="prompt"
INSTALL_VOIP=1
INSTALL_OPENVINO=0
ALLOW_UV_INSTALL=0
SKIP_SYS_PKGS=0

while [ $# -gt 0 ]; do
    case "$1" in
        --backend)
            BACKEND="${2:-}"
            shift 2
            ;;
        --backend=*)
            BACKEND="${1#*=}"
            shift
            ;;
        --with-model)
            MODEL_CHOICE="yes"
            shift
            ;;
        --no-model)
            MODEL_CHOICE="no"
            shift
            ;;
        --no-voip)
            INSTALL_VOIP=0
            shift
            ;;
        --openvino)
            INSTALL_OPENVINO=1
            shift
            ;;
        --install-uv)
            ALLOW_UV_INSTALL=1
            shift
            ;;
        --skip-sys-pkgs)
            SKIP_SYS_PKGS=1
            shift
            ;;
        -h|--help)
            sed -n '/^# Usage:/,/^# ====/p' "${SCRIPT_PATH}" | sed 's/^# \{0,1\}//'
            exit 0
            ;;
        *)
            echo "[X] Unknown option: $1 (use --help for usage)" >&2
            exit 1
            ;;
    esac
done

echo "==================================================================="
echo "  [+] Adaptive Underworld Recon Array (A.U.R.A.) - ${AURA_VERSION}"
echo "  Unified Native Linux Installer (Debian/Ubuntu, Fedora, Arch, openSUSE)"
echo "==================================================================="
echo ""

# ------------------------------------------------------------------------------
# 1. Detect Distro & Guard Immutable / Atomic OSes BEFORE ID_LIKE fallback
# ------------------------------------------------------------------------------
OS_ID=""
OS_ID_LIKE=""
OS_VARIANT_ID=""
OS_PRETTY="Unknown Linux"

if [ -r /etc/os-release ]; then
    # shellcheck disable=SC1091
    . /etc/os-release
    OS_ID="${ID:-}"
    OS_ID_LIKE="${ID_LIKE:-}"
    OS_VARIANT_ID="${VARIANT_ID:-}"
    OS_PRETTY="${PRETTY_NAME:-${NAME:-Linux}}"
fi

OS_ID_LOWER="$(echo "${OS_ID}" | tr '[:upper:]' '[:lower:]')"
OS_LIKE_LOWER="$(echo "${OS_ID_LIKE}" | tr '[:upper:]' '[:lower:]')"
OS_VAR_LOWER="$(echo "${OS_VARIANT_ID}" | tr '[:upper:]' '[:lower:]')"

IS_IMMUTABLE=0
case "${OS_ID_LOWER}" in
    steamos|bazzite|bluefin|aurora|opensuse-microos|opensuse-aeon|microos)
        IS_IMMUTABLE=1
        ;;
esac
case "${OS_VAR_LOWER}" in
    silverblue|kinoite|sericea|onyx|bazzite|bluefin|aurora)
        IS_IMMUTABLE=1
        ;;
esac
if [ -e /run/ostree-booted ]; then
    IS_IMMUTABLE=1
fi

if [ "${IS_IMMUTABLE}" -eq 1 ]; then
    echo "[!] Immutable / atomic Linux distribution detected: ${OS_PRETTY}"
    echo ""
    echo "    This installer uses system package managers (apt/dnf/pacman/zypper), which"
    echo "    are not supported on read-only base images such as SteamOS, Bazzite, or"
    echo "    Fedora Silverblue/Kinoite."
    echo ""
    echo "    Recommended alternatives:"
    echo "      1. Run the Windows build of A.U.R.A. under Steam Proton 11+ (primary beta target)."
    echo "      2. Or run './linux/install.sh' inside a mutable Distrobox / Toolbox container"
    echo "         (Ubuntu, Fedora, or Arch container)."
    exit 1
fi

DISTRO_FAMILY=""
case "${OS_ID_LOWER}" in
    ubuntu|debian|linuxmint|pop|elementary|zorin|kali)
        DISTRO_FAMILY="debian"
        ;;
    fedora|rhel|rocky|almalinux|nobara|centos)
        DISTRO_FAMILY="fedora"
        ;;
    arch|manjaro|endeavouros|garuda|cachyos|artix)
        DISTRO_FAMILY="arch"
        ;;
    opensuse*|suse|sles)
        DISTRO_FAMILY="suse"
        ;;
    *)
        if [[ "${OS_LIKE_LOWER}" == *debian* || "${OS_LIKE_LOWER}" == *ubuntu* ]]; then
            DISTRO_FAMILY="debian"
        elif [[ "${OS_LIKE_LOWER}" == *fedora* || "${OS_LIKE_LOWER}" == *rhel* ]]; then
            DISTRO_FAMILY="fedora"
        elif [[ "${OS_LIKE_LOWER}" == *arch* ]]; then
            DISTRO_FAMILY="arch"
        elif [[ "${OS_LIKE_LOWER}" == *suse* ]]; then
            DISTRO_FAMILY="suse"
        fi
        ;;
esac

if [ -z "${DISTRO_FAMILY}" ]; then
    echo "[X] Unsupported Linux distribution: ${OS_PRETTY} (ID=${OS_ID}, ID_LIKE=${OS_ID_LIKE})" >&2
    echo "    Supported families: Debian/Ubuntu, Fedora, Arch Linux, openSUSE." >&2
    exit 1
fi

echo "[+] Detected host: ${OS_PRETTY} (family: ${DISTRO_FAMILY})"

# ------------------------------------------------------------------------------
# 2. Detect GPU Vendor (for GPU-specific Vulkan ICDs & backend defaults)
# ------------------------------------------------------------------------------
HAS_AMD_GPU=0
HAS_INTEL_GPU=0
HAS_NVIDIA_GPU=0

for vfile in /sys/class/drm/card[0-9]/device/vendor; do
    [ -r "${vfile}" ] || continue
    vh="$(tr '[:upper:]' '[:lower:]' < "${vfile}" 2>/dev/null || true)"
    case "${vh}" in
        *0x1002*) HAS_AMD_GPU=1 ;;
        *0x8086*) HAS_INTEL_GPU=1 ;;
        *0x10de*) HAS_NVIDIA_GPU=1 ;;
    esac
done

if [ "${HAS_AMD_GPU}" -eq 0 ] && [ "${HAS_INTEL_GPU}" -eq 0 ] && [ "${HAS_NVIDIA_GPU}" -eq 0 ]; then
    if command -v lspci >/dev/null 2>&1; then
        LSPCI_GPU="$(lspci -nn 2>/dev/null | grep -iE 'vga|3d|display' || true)"
        echo "${LSPCI_GPU}" | grep -qiE 'amd|radeon|1002:' && HAS_AMD_GPU=1
        echo "${LSPCI_GPU}" | grep -qiE 'intel|8086:' && HAS_INTEL_GPU=1
        echo "${LSPCI_GPU}" | grep -qiE 'nvidia|10de:' && HAS_NVIDIA_GPU=1
    fi
fi

# ------------------------------------------------------------------------------
# 3. Select llama-cpp-python Acceleration Backend
# ------------------------------------------------------------------------------
if [ -z "${BACKEND}" ]; then
    echo ""
    echo "Select local Phi-4 Mini acceleration backend:"
    echo "  1) CPU Vector Mesh (most portable; AVX2 / AVX-512)"
    echo "  2) Vulkan Compute (AMD RADV / Intel ANV / NVIDIA — Experimental on Linux)"
    echo "  3) NVIDIA CUDA (requires NVIDIA proprietary driver + CUDA toolkit — Experimental)"
    echo ""
    read -r -p "Select acceleration profile [1-3] (Default 1): " bchoice
    case "${bchoice:-1}" in
        2) BACKEND="vulkan" ;;
        3) BACKEND="cuda" ;;
        *) BACKEND="cpu" ;;
    esac
fi

case "${BACKEND}" in
    cpu|vulkan|cuda) ;;
    *)
        echo "[X] Invalid backend '${BACKEND}'. Use cpu, vulkan, or cuda." >&2
        exit 1
        ;;
esac
echo "[+] Selected backend: ${BACKEND}"

# ------------------------------------------------------------------------------
# 4. System Package Installation Helpers (Base + GPU-Specific Vulkan + Build Tools)
# ------------------------------------------------------------------------------
BUILD_TOOLS_INSTALLED=0

install_base_sys_packages() {
    [ "${SKIP_SYS_PKGS}" -eq 1 ] && return 0
    echo ""
    echo "[1/6] Installing system packages for ${DISTRO_FAMILY}..."

    case "${DISTRO_FAMILY}" in
        debian)
            sudo apt-get update
            local pkgs=(
                python3 python3-venv python3-pip
                libgl1 libegl1 libxcb-cursor0 libxkbcommon0
                libvulkan1 vulkan-tools
                libopus0 tesseract-ocr tesseract-ocr-eng curl
            )
            if [ "${HAS_AMD_GPU}" -eq 1 ] || [ "${HAS_INTEL_GPU}" -eq 1 ]; then
                pkgs+=(mesa-vulkan-drivers)
            fi
            sudo apt-get install -y "${pkgs[@]}"
            ;;
        fedora)
            local pkgs=(
                python3 python3-pip
                mesa-libGL mesa-libEGL xcb-util-cursor libxkbcommon
                vulkan-loader vulkan-tools
                opus tesseract tesseract-langpack-eng curl
            )
            if [ "${HAS_AMD_GPU}" -eq 1 ] || [ "${HAS_INTEL_GPU}" -eq 1 ]; then
                pkgs+=(mesa-vulkan-drivers)
            fi
            sudo dnf install -y "${pkgs[@]}"
            ;;
        arch)
            local pkgs=(
                python python-pip
                mesa xcb-util-cursor libxkbcommon
                vulkan-icd-loader vulkan-tools
                opus tesseract tesseract-data-eng curl
            )
            [ "${HAS_AMD_GPU}" -eq 1 ] && pkgs+=(vulkan-radeon)
            [ "${HAS_INTEL_GPU}" -eq 1 ] && pkgs+=(vulkan-intel)
            if [ "${HAS_NVIDIA_GPU}" -eq 1 ] && ! pacman -Qi nvidia-utils >/dev/null 2>&1; then
                echo "[!] NVIDIA GPU detected: ensure 'nvidia-utils' (proprietary driver) is installed for Vulkan/CUDA."
            fi
            sudo pacman -S --needed --noconfirm "${pkgs[@]}"
            ;;
        suse)
            local pkgs=(
                python312 python312-pip
                Mesa-libGL1 Mesa-libEGL1 libxcb-cursor0 libxkbcommon0
                libvulkan1 vulkan-tools
                libopus0 tesseract-ocr tesseract-ocr-traineddata-english curl
            )
            [ "${HAS_AMD_GPU}" -eq 1 ] && pkgs+=(libvulkan_radeon)
            [ "${HAS_INTEL_GPU}" -eq 1 ] && pkgs+=(libvulkan_intel)
            sudo zypper --non-interactive install "${pkgs[@]}"
            ;;
    esac
}

install_build_tools() {
    [ "${SKIP_SYS_PKGS}" -eq 1 ] && return 0
    [ "${BUILD_TOOLS_INSTALLED}" -eq 1 ] && return 0
    echo "[+] Installing C/C++ compiler & CMake build toolchain for llama-cpp-python source build..."
    case "${DISTRO_FAMILY}" in
        debian)
            local bpkgs=(build-essential cmake)
            [ "${BACKEND}" = "vulkan" ] && bpkgs+=(libvulkan-dev glslc)
            sudo apt-get install -y "${bpkgs[@]}"
            ;;
        fedora)
            local bpkgs=(gcc-c++ cmake)
            [ "${BACKEND}" = "vulkan" ] && bpkgs+=(vulkan-headers glslc)
            sudo dnf install -y "${bpkgs[@]}"
            ;;
        arch)
            local bpkgs=(base-devel cmake)
            [ "${BACKEND}" = "vulkan" ] && bpkgs+=(vulkan-headers shaderc)
            sudo pacman -S --needed --noconfirm "${bpkgs[@]}"
            ;;
        suse)
            local bpkgs=(gcc-c++ cmake)
            [ "${BACKEND}" = "vulkan" ] && bpkgs+=(vulkan-headers shaderc)
            sudo zypper --non-interactive install "${bpkgs[@]}"
            ;;
    esac
    BUILD_TOOLS_INSTALLED=1
}

install_base_sys_packages

# ------------------------------------------------------------------------------
# 5. Python 3.12 / 3.13 Resolution & Venv Creation (with uv --seed fallback)
# ------------------------------------------------------------------------------
echo ""
echo "[2/6] Configuring Python 3.12+ virtual environment at '${VENV_DIR}'..."

py_minor_ok() {
    local py="$1"
    "${py}" -c 'import sys; sys.exit(0 if (3, 12) <= sys.version_info[:2] <= (3, 13) else 1)' >/dev/null 2>&1
}

SELECTED_PY=""
for cand in python3.12 python3.13 python3; do
    if command -v "${cand}" >/dev/null 2>&1; then
        cand_path="$(command -v "${cand}")"
        if py_minor_ok "${cand_path}"; then
            SELECTED_PY="${cand_path}"
            break
        fi
    fi
done

if [ -d "${VENV_DIR}" ]; then
    if [ -x "${VENV_DIR}/bin/python" ] && py_minor_ok "${VENV_DIR}/bin/python"; then
        echo "[+] Reusing existing compatible virtual environment at ${VENV_DIR}"
    else
        echo "[!] Existing virtual environment at ${VENV_DIR} is broken or outside Python 3.12-3.13."
        VENV_BAK="${VENV_DIR}.bak.$(date +%Y%m%d%H%M%S)"
        echo "[!] Moving incompatible venv to ${VENV_BAK} before creating a fresh environment..."
        mv "${VENV_DIR}" "${VENV_BAK}"
    fi
fi

if [ ! -x "${VENV_DIR}/bin/python" ]; then
    if [ -n "${SELECTED_PY}" ]; then
        echo "[+] Using host Python: ${SELECTED_PY} ($("${SELECTED_PY}" --version 2>&1))"
        "${SELECTED_PY}" -m venv "${VENV_DIR}"
    else
        SYS_PY_VER="$(python3 --version 2>&1 || echo 'not found')"
        echo "[!] Host python3 (${SYS_PY_VER}) is outside the tested Python 3.12–3.13 range."
        echo "    A.U.R.A. requires Python 3.12+ and prebuilt wheels are best supported on Python 3.12."

        UV_BIN="$(command -v uv || true)"
        if [ -z "${UV_BIN}" ] && [ -x "${HOME}/.local/bin/uv" ]; then
            UV_BIN="${HOME}/.local/bin/uv"
        fi

        if [ -z "${UV_BIN}" ]; then
            if [ "${ALLOW_UV_INSTALL}" -eq 0 ]; then
                read -r -p "Install 'uv' (https://astral.sh/uv) to provision an isolated Python 3.12 venv? [y/N]: " uv_ans
                case "${uv_ans:-n}" in
                    [Yy]|[Yy][Ee][Ss]) ALLOW_UV_INSTALL=1 ;;
                    *)
                        echo "[X] Cannot continue without Python 3.12 or 3.13." >&2
                        echo "    Install Python 3.12 or 'uv' via your distro package manager, or re-run with --install-uv." >&2
                        exit 1
                        ;;
                esac
            fi
            if ! command -v sha256sum >/dev/null 2>&1; then
                echo "[X] 'sha256sum' is required to verify the uv installer before execution." >&2
                echo "    Install coreutils or install Python 3.12 / 'uv' via your distro package manager." >&2
                exit 1
            fi
            echo "[+] Downloading pinned uv ${UV_VERSION} installer script (TLS >= 1.2)..."
            UV_TMP="$(mktemp)"
            trap 'rm -f "${UV_TMP}"' EXIT
            curl --proto '=https' --tlsv1.2 -LsSf -o "${UV_TMP}" "${UV_INSTALLER_URL}"
            if [ ! -s "${UV_TMP}" ] || ! head -n 1 "${UV_TMP}" | grep -q '^#!'; then
                echo "[X] Downloaded uv installer failed header check (empty or invalid script header)." >&2
                rm -f "${UV_TMP}"
                exit 1
            fi
            UV_ACTUAL_SHA="$(sha256sum "${UV_TMP}" | awk '{print tolower($1)}')"
            if [ "${UV_ACTUAL_SHA}" != "${UV_INSTALLER_SHA256}" ]; then
                echo "[X] uv installer SHA-256 mismatch! Expected ${UV_INSTALLER_SHA256}, got ${UV_ACTUAL_SHA}." >&2
                rm -f "${UV_TMP}"
                exit 1
            fi
            echo "[+] Verified uv ${UV_VERSION} installer SHA-256."
            sh "${UV_TMP}"
            rm -f "${UV_TMP}"
            trap - EXIT
            export PATH="${HOME}/.local/bin:${PATH}"
            UV_BIN="$(command -v uv || echo "${HOME}/.local/bin/uv")"
        fi

        echo "[+] Provisioning Python 3.12 virtual environment with pip seeded (uv venv --seed)..."
        "${UV_BIN}" venv --python 3.12 --seed "${VENV_DIR}"
    fi
fi

VENV_PY="${VENV_DIR}/bin/python"
VENV_PIP="${VENV_DIR}/bin/pip"

if [ ! -x "${VENV_PIP}" ]; then
    echo "[+] Seeding pip into virtual environment..."
    "${VENV_PY}" -m ensurepip --upgrade
fi

# ------------------------------------------------------------------------------
# 6. Install Shared Base + Linux Requirements + Optional VOIP / OpenVINO
# ------------------------------------------------------------------------------
echo ""
echo "[3/6] Installing shared base & Linux Python dependencies..."
"${VENV_PY}" -m pip install --upgrade pip setuptools wheel
"${VENV_PY}" -m pip install \
    -r "${SOURCE_DIR}/requirements/requirements-base.txt" \
    -r "${LINUX_DIR}/requirements/requirements-linux.txt"

if [ "${INSTALL_VOIP}" -eq 1 ]; then
    echo "[+] Installing Mumble VOIP client (pymumble via --no-deps)..."
    "${VENV_PY}" -m pip install --no-deps -r "${SOURCE_DIR}/requirements/requirements-nodeps.txt"
fi

if [ "${INSTALL_OPENVINO}" -eq 1 ]; then
    echo ""
    echo "[+] Installing optional OpenVINO runtime (EXPERIMENTAL on Linux)..."
    "${VENV_PY}" -m pip install -r "${LINUX_DIR}/requirements/requirements-openvino.txt"
    echo "[+] Probing OpenVINO accelerator devices (verifying host Level Zero / OpenCL drivers)..."
    "${VENV_PY}" -c "
import openvino as ov
devs = list(ov.Core().available_devices)
print('    OpenVINO available_devices:', devs)
accel = [d for d in devs if d.startswith('GPU') or d == 'NPU']
if not accel:
    print('    [!] WARNING: Only CPU detected by OpenVINO. Installing the pip package alone is')
    print('        not enough for Intel GPU/NPU acceleration — install Intel Level Zero GPU/NPU')
    print('        drivers (e.g. intel-level-zero-gpu / intel-npu-driver) for your distribution.')
" || echo "[!] OpenVINO probe failed; Intel GPU/NPU drivers may be missing."
fi

# ------------------------------------------------------------------------------
# 7. Install llama-cpp-python >= 0.3.36 (Wheel First, Matched CUDA, Source Fallback)
# ------------------------------------------------------------------------------
echo ""
echo "[4/6] Installing llama-cpp-python>=${LLAMA_MIN_VER} (backend: ${BACKEND})..."

detect_cuda_wheel_tag() {
    local ver=""
    if command -v nvcc >/dev/null 2>&1; then
        ver="$(nvcc --version 2>/dev/null | sed -nE 's/.*release ([0-9]+\.[0-9]+).*/\1/p' | head -n 1 || true)"
    fi
    if [ -z "${ver}" ] && command -v nvidia-smi >/dev/null 2>&1; then
        ver="$(nvidia-smi 2>/dev/null | sed -nE 's/.*CUDA Version: ([0-9]+\.[0-9]+).*/\1/p' | head -n 1 || true)"
    fi
    case "${ver}" in
        12.1) echo "cu121" ;;
        12.2) echo "cu122" ;;
        12.3) echo "cu123" ;;
        12.4) echo "cu124" ;;
        *) echo "" ;;
    esac
}

LLAMA_SPEC="llama-cpp-python>=${LLAMA_MIN_VER}"

case "${BACKEND}" in
    cpu)
        if ! "${VENV_PY}" -m pip install --upgrade --only-binary=:all: \
            --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/cpu \
            "${LLAMA_SPEC}"; then
            echo "[!] No matching prebuilt CPU wheel for ${LLAMA_SPEC}; building from source..."
            install_build_tools
            "${VENV_PY}" -m pip install --upgrade --no-binary llama-cpp-python "${LLAMA_SPEC}"
        fi
        ;;
    cuda)
        CUDA_TAG="$(detect_cuda_wheel_tag)"
        INSTALLED_CUDA=0
        if [ -n "${CUDA_TAG}" ]; then
            echo "[+] Detected host CUDA matching wheel tag '${CUDA_TAG}'; trying prebuilt binary wheel..."
            if "${VENV_PY}" -m pip install --upgrade --only-binary=:all: \
                --extra-index-url "https://abetlen.github.io/llama-cpp-python/whl/${CUDA_TAG}" \
                "${LLAMA_SPEC}"; then
                INSTALLED_CUDA=1
            fi
        else
            echo "[!] Host CUDA version did not map to a standard prebuilt cu121–cu124 wheel index."
        fi
        if [ "${INSTALLED_CUDA}" -eq 0 ]; then
            echo "[+] Building ${LLAMA_SPEC} from source with GGML_CUDA=on..."
            install_build_tools
            CMAKE_ARGS="-DGGML_CUDA=on" "${VENV_PY}" -m pip install --upgrade --no-binary llama-cpp-python "${LLAMA_SPEC}"
        fi
        ;;
    vulkan)
        echo "[+] Trying prebuilt Vulkan wheel for ${LLAMA_SPEC}..."
        if ! "${VENV_PY}" -m pip install --upgrade --only-binary=:all: \
            --extra-index-url https://abetlen.github.io/llama-cpp-python/whl/vulkan \
            "${LLAMA_SPEC}"; then
            echo "[!] Prebuilt Linux Vulkan wheel unavailable for ${LLAMA_SPEC}; building from source (GGML_VULKAN=on)..."
            install_build_tools
            CMAKE_ARGS="-DGGML_VULKAN=on" "${VENV_PY}" -m pip install --upgrade --no-binary llama-cpp-python "${LLAMA_SPEC}"
        fi
        ;;
esac

# ------------------------------------------------------------------------------
# 8. Optional Microsoft Phi-4 Mini GGUF Download (Default [Y/n], ~2.5 GB)
# ------------------------------------------------------------------------------
echo ""
echo "[5/6] Microsoft Phi-4 Mini Local Copilot Model Check..."

MODEL_URL="$(AURA_SOURCE_DIR="${SOURCE_DIR}" "${VENV_PY}" -c "import os, sys; sys.path.insert(0, os.environ['AURA_SOURCE_DIR']); from core.version import MODEL_DOWNLOAD_URL; print(MODEL_DOWNLOAD_URL)")"
DEFAULT_MODEL_SHA256="$(AURA_SOURCE_DIR="${SOURCE_DIR}" "${VENV_PY}" -c "import os, sys; sys.path.insert(0, os.environ['AURA_SOURCE_DIR']); from core.version import MODEL_SHA256; print(MODEL_SHA256)")"
EXPECTED_MODEL_SHA256="$(printf '%s' "${AURA_MODEL_SHA256:-${DEFAULT_MODEL_SHA256}}" | tr '[:upper:]' '[:lower:]')"
XDG_DATA="${XDG_DATA_HOME:-${HOME}/.local/share}"
MODEL_DEST_DIR="${XDG_DATA}/aura/models/phi-4-mini"
MODEL_DEST_FILE="${MODEL_DEST_DIR}/model_q4.gguf"
LOCAL_MODEL_FILE="${SOURCE_DIR}/models/phi-4-mini/model_q4.gguf"

if [ -f "${MODEL_DEST_FILE}" ] && [ "$(wc -c < "${MODEL_DEST_FILE}")" -gt 1000000 ]; then
    echo "[+] Phi-4 Mini model already present: ${MODEL_DEST_FILE}"
elif [ -f "${LOCAL_MODEL_FILE}" ] && [ "$(wc -c < "${LOCAL_MODEL_FILE}")" -gt 1000000 ]; then
    echo "[+] Phi-4 Mini model already present in repo checkout: ${LOCAL_MODEL_FILE}"
else
    DO_DOWNLOAD=0
    case "${MODEL_CHOICE}" in
        yes) DO_DOWNLOAD=1 ;;
        no) DO_DOWNLOAD=0 ;;
        prompt)
            read -r -p "Download Microsoft Phi-4 Mini GGUF (~2.5 GB) for local A.U.R.A. Chat? [Y/n]: " m_ans
            case "${m_ans:-Y}" in
                [Nn]|[Nn][Oo]) DO_DOWNLOAD=0 ;;
                *) DO_DOWNLOAD=1 ;;
            esac
            ;;
    esac

    if [ "${DO_DOWNLOAD}" -eq 1 ]; then
        mkdir -p "${MODEL_DEST_DIR}"
        echo "[+] Downloading Microsoft Phi-4 Mini (~2.5 GB) to '${MODEL_DEST_FILE}'..."
        curl --proto '=https' --tlsv1.2 -fL -C - --progress-bar -o "${MODEL_DEST_FILE}.part" "${MODEL_URL}"
        # Verify GGUF magic header ('GGUF') and minimum weight size (> 100 MB) before promoting
        if ! "${VENV_PY}" -c "import sys; p=sys.argv[1]; f=open(p,'rb'); h=f.read(4); f.seek(0,2); sz=f.tell(); f.close(); sys.exit(0 if h==b'GGUF' and sz>100_000_000 else 1)" "${MODEL_DEST_FILE}.part"; then
            echo "[X] Downloaded GGUF failed header/size validation. Removing corrupted .part file." >&2
            rm -f "${MODEL_DEST_FILE}.part"
            exit 1
        fi
        if [ -z "${EXPECTED_MODEL_SHA256}" ]; then
            echo "[X] Expected model SHA-256 digest is missing. Refusing unverified model installation." >&2
            rm -f "${MODEL_DEST_FILE}.part"
            exit 1
        fi
        if ! command -v sha256sum >/dev/null 2>&1; then
            echo "[X] 'sha256sum' is required to verify the downloaded GGUF model digest." >&2
            rm -f "${MODEL_DEST_FILE}.part"
            exit 1
        fi
        echo "[+] Verifying SHA-256 digest of downloaded GGUF model..."
        ACTUAL_SHA="$(sha256sum "${MODEL_DEST_FILE}.part" | awk '{print tolower($1)}')"
        if [ "${ACTUAL_SHA}" != "${EXPECTED_MODEL_SHA256}" ]; then
            echo "[X] Model SHA-256 mismatch! Expected ${EXPECTED_MODEL_SHA256}, got ${ACTUAL_SHA}." >&2
            rm -f "${MODEL_DEST_FILE}.part"
            exit 1
        fi
        mv "${MODEL_DEST_FILE}.part" "${MODEL_DEST_FILE}"
        echo "[+] Model downloaded and verified successfully."
    else
        echo "[!] Skipping model download. You can re-run with '--with-model' later."
    fi
fi

# ------------------------------------------------------------------------------
# 9. Desktop Entry & ~/.local/bin/aura Symlink Registration
# ------------------------------------------------------------------------------
echo ""
echo "[6/6] Registering FreeDesktop launcher & CLI symlink..."
chmod +x "${LINUX_DIR}/run_aura.sh" "${LINUX_DIR}/install.sh"

DESKTOP_DIR="${HOME}/.local/share/applications"
BIN_DIR="${HOME}/.local/bin"
mkdir -p "${DESKTOP_DIR}" "${BIN_DIR}"

# Use Python literal replacement instead of sed to safely handle |, &, \, and quotes in paths
AURA_LINUX_DIR="${LINUX_DIR}" AURA_SOURCE_DIR="${SOURCE_DIR}" "${VENV_PY}" -c "
import os, pathlib
src = pathlib.Path(os.environ['AURA_LINUX_DIR']) / 'aura.desktop'
dst = pathlib.Path(os.path.expanduser('~')) / '.local/share/applications/aura.desktop'
txt = src.read_text(encoding='utf-8')
txt = txt.replace('{{LINUX_DIR}}', os.environ['AURA_LINUX_DIR'])
txt = txt.replace('{{SOURCE_DIR}}', os.environ['AURA_SOURCE_DIR'])
dst.write_text(txt, encoding='utf-8')
"

ln -sfn "${LINUX_DIR}/run_aura.sh" "${BIN_DIR}/aura"

echo ""
echo "==================================================================="
echo "  [SUCCESS] A.U.R.A. ${AURA_VERSION} Linux Setup Complete!"
echo "  Launch via:  \"${LINUX_DIR}/run_aura.sh\""
echo "  Or CLI:      aura   (ensure ~/.local/bin is in your PATH)"
echo "  Verify core: \"${VENV_PY}\" \"${LINUX_DIR}/verify_backend.py\" --backend ${BACKEND}"
echo "==================================================================="
