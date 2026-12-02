# Contributing to A.U.R.A.

Thank you for your interest in **Adaptive Underworld Recon Array (A.U.R.A.)**! We appreciate the community's enthusiasm and support for building an all-in-one, offline-first tactical companion for EVE Online.

---

## Current Project Status: `v1.0-beta`

> [!NOTE]
> **Feature-Complete Beta (`v1.0-beta`)**
>
> A.U.R.A. is now in **`v1.0-beta`** on the `v1.0-beta` branch with its full 11-tab offline-first feature set, refreshed 2026 EVE SDE/market/faction module catalog, hardened security & concurrency architecture, **Microsoft Phi-4 Mini** local copilot companion (`llama.cpp` on CPU, NVIDIA CUDA, or Vulkan), and unified Windows/Proton + *Experimental* native Linux (`linux/`) codebase.
>
> Looking for a pure deterministic Rust version without AI or LLM integration? See our active companion edition: **[Adaptive-Underworld-Recon-Array](https://github.com/JeffTheNerdDev96/Adaptive-Underworld-Recon-Array)**.
>
> While `v1.0-beta` undergoes stabilization prior to merging to `main`, **direct pull requests (PRs) to `main` remain paused**.

---

## How You Can Help & Contribute Right Now

### 1. Forking & Personal Experimentation
You are encouraged to **fork the repository**, experiment with custom features, test hardware acceleration configs, and explore the codebase.

### 2. Testing & Hardware Reports
Test A.U.R.A. across diverse Windows, Steam Proton 11+, and native Linux configurations:
- **Windows 10/11 & Steam Proton 11+** (primary verified beta targets)
- **Native Linux *(Experimental)*:** Ubuntu 22.04/24.04, Debian 12/13, Fedora 41–43, Arch Linux, openSUSE Tumbleweed/Leap via `./linux/install.sh` and `linux/verify_backend.py`
- **Local `llama.cpp` Backends:** NVIDIA CUDA (12.4+), Vulkan (AMD Radeon / Intel Arc & iGPUs), and multi-core CPU execution

If you encounter driver anomalies, startup crashes, or hardware detection issues, please open an issue with your diagnostic log (`%LOCALAPPDATA%\aura\logs\crash.log` on Windows or `~/.local/share/aura/logs/crash.log` on Linux) and system specifications.

### 3. Edge-Case Data & Parsing Samples
Help keep our offline parsers bulletproof by submitting:
- Complex multi-doctrine Directional Scan (D-Scan) text
- Unique or edge-case EFT ship fittings and faction/deadspace modules
- Obscure intel channel reporting syntax and alliance shorthand
- Multi-language or custom-format EVE chat and combat log excerpts

### 4. Bug Reports & UX Feedback
Report UI rendering glitches, layout bugs, pathfinding routing errors, or suggestions via the [GitHub Issues](https://github.com/JeffTheNerdDev96/A.U.R.A-eve-tool/issues) tracker.

---

## License Grant

By contributing to **Adaptive Underworld Recon Array (A.U.R.A.)**, you agree that all submitted source code, documentation, heuristics, and assets will be licensed under the terms of the **[GNU Affero General Public License Version 3 (AGPL-3.0)](LICENSE.txt)**.

Thank you for helping test and harden A.U.R.A. `v1.0-beta`!
