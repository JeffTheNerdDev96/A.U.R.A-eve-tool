# A.U.R.A. — Native Linux Setup (`linux/`) *(Experimental)*

Native Linux support for **Adaptive Underworld Recon Array (A.U.R.A.)** now lives directly inside this unified repository — sharing the exact same `A.U.R.A. Source/` codebase as Windows and Steam Proton.

> [!NOTE]
> Native Linux installs and GPU acceleration backends are currently marked **Experimental** until verified on real target distro hardware (see the verification matrix below). For production stability today, Windows and **Steam Proton 11+** remain the primary verified beta targets.

---

## Supported Distributions

| Distro Family | Package Manager | Status |
|---|---|---|
| **Ubuntu (22.04 / 24.04 LTS) & Debian (12 / 13)** | `apt-get` | *Experimental* |
| **Fedora (41 / 42 / 43) & RHEL derivatives** | `dnf` | *Experimental* |
| **Arch Linux / Manjaro / EndeavourOS** | `pacman` | *Experimental* |
| **openSUSE Tumbleweed / Leap** | `zypper` | *Experimental* |

> [!WARNING]
> **Immutable / Atomic Distros (SteamOS, Bazzite, Fedora Silverblue/Kinoite, Universal Blue, openSUSE MicroOS):**
> `linux/install.sh` detects read-only base images and exits cleanly instead of attempting system package installs. On those systems, run A.U.R.A. via **Steam Proton 11+** or inside a mutable **Distrobox / Toolbox** container.

---

## Quick Install

From the repository root:

```bash
chmod +x linux/install.sh linux/run_aura.sh
./linux/install.sh
```

Useful CLI flags:

```bash
./linux/install.sh --backend cpu --with-model       # Portable CPU + download Phi-4 Mini (~2.5 GB)
./linux/install.sh --backend vulkan --no-model      # Vulkan compute, skip model download
./linux/install.sh --backend cuda                   # NVIDIA CUDA (auto-matches host CUDA version)
./linux/install.sh --openvino                       # Optional Intel OpenVINO probe (Experimental; NPU inference currently non-functional)
./linux/install.sh --no-voip                        # Skip Mumble VOIP client
```

What `linux/install.sh` handles automatically:
- Installs Qt6 X11/Wayland runtime deps (`libxcb-cursor0` / `xcb-util-cursor`), `libopus`, `tesseract-ocr`, and GPU-specific Vulkan ICD drivers (`vulkan-radeon` / `vulkan-intel` on Arch, `libvulkan_radeon` / `libvulkan_intel` on openSUSE, `mesa-vulkan-drivers` on Debian/Ubuntu/Fedora).
- Resolves Python 3.12 / 3.13 — or provisions an isolated Python 3.12 venv via `uv venv --python 3.12 --seed` (prompting before installing `uv` if absent) on distros whose system Python is `< 3.12` (Ubuntu 22.04, Debian 12) or `>= 3.14`.
- Installs shared base dependencies from `A.U.R.A. Source/requirements/requirements-base.txt` + `linux/requirements/requirements-linux.txt` + `pymumble` via `--no-deps`.
- Enforces `llama-cpp-python>=0.3.36` (trying prebuilt wheels first, matching host CUDA version, and falling back to CMake/C++ source build when no matching wheel exists).
- Prompts (`[Y/n]`) to download **Microsoft Phi-4 Mini GGUF (~2.5 GB)** into `~/.local/share/aura/models/phi-4-mini/model_q4.gguf`.
- Registers `~/.local/share/applications/aura.desktop` and symlinks `~/.local/bin/aura` → `linux/run_aura.sh`.

---

## Launching & Verifying

```bash
./linux/run_aura.sh     # or 'aura' if ~/.local/bin is in your PATH
```

Override Wayland/X11 explicitly if needed:
```bash
QT_QPA_PLATFORM=wayland ./linux/run_aura.sh
QT_QPA_PLATFORM=xcb ./linux/run_aura.sh
```

Verify your local `llama-cpp-python` backend with a real Phi-4 Mini model load:
```bash
"A.U.R.A. Source/.venv/bin/python" linux/verify_backend.py --backend cpu
```

---

## EVE Online Log Auto-Discovery on Linux

A.U.R.A. automatically discovers EVE Online Chatlogs and Gamelogs across:
- **Steam Proton:** `~/.steam/steam/steamapps/compatdata/8500/pfx/drive_c/users/steamuser/Documents/EVE/logs/`
- **Flatpak Steam:** `~/.var/app/com.valvesoftware.Steam/.steam/steam/steamapps/compatdata/8500/pfx/drive_c/users/steamuser/Documents/EVE/logs/`
- **Lutris:** `~/Games/eve-online/drive_c/users/<user>/Documents/EVE/logs/`
- **Wine:** `~/.wine/drive_c/users/<user>/Documents/EVE/logs/`

---

## Distro & Backend Verification Matrix

| Target | Status | Notes |
|---|---|---|
| Ubuntu 22.04 / 24.04 LTS | Untested *(Experimental)* | Pending real-host verification |
| Debian 12 / 13 | Untested *(Experimental)* | Pending real-host verification |
| Fedora 41 / 42 / 43 | Untested *(Experimental)* | Pending real-host verification |
| Arch Linux | Untested *(Experimental)* | Pending real-host verification |
| openSUSE Tumbleweed / Leap | Untested *(Experimental)* | Pending real-host verification |
| Backends (`cpu` / `vulkan` / `cuda` / `openvino`) | Untested on native Linux *(Experimental)* | Pending `linux/verify_backend.py` runs. **Known Issue:** OpenVINO/NPU acceleration is currently non-functional (100% of real inference runs on `llama.cpp`) and will be resolved at a later date. |
