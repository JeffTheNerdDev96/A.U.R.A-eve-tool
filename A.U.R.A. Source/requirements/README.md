# A.U.R.A. v1.0-beta — Multi-Vendor Hardware Acceleration Ecosystem

Feature documentation: [USER_GUIDE.md](../../USER_GUIDE.md) in the repository root.

Adaptive Underworld Recon Array (A.U.R.A.) features dynamic, vendor-agnostic hardware routing for local **Microsoft Phi-4 Mini** GGUF inference via `llama.cpp` (**NVIDIA CUDA**, **Vulkan** on AMD/Intel GPUs, and **CPU Vector Mesh**), plus optional device-probing packages for Intel OpenVINO and AMD DirectML. Shared cross-platform dependencies live in `requirements-base.txt` (used by both Windows scripts and `linux/install.sh`).

Setup writes `hardware_profile.json` in this folder. At runtime, the engine **masks live PnP devices to that profile** so routing matches what you installed.

Recommended: run `install_auto.bat` to detect hardware and compose stacks. Named scripts overwrite the profile (they do not merge).

OS GPU/NPU drivers are **checked and linked**, never silently installed.

> **Inference Backend Note:** All local **Microsoft Phi-4 Mini** GGUF inference runs directly via `llama.cpp` (**CPU**, **NVIDIA CUDA**, or **Vulkan** on AMD/Intel GPUs). OpenVINO and DirectML packages in the NPU profiles are optional hardware-probing dependencies only — A.U.R.A. does not run LLM inference on Intel/AMD NPUs.

---

## 1. Intel AI Boost NPU *(Detection / Probing Profile)*
* **Hardware**: `Intel(R) AI Boost` (Meteor Lake, Lunar Lake, Arrow Lake).
* **Backend**: Optional OpenVINO runtime for device probing. All chat GGUF inference runs via `llama.cpp` on CPU (or Vulkan if an Intel GPU script/auto compose also installed Vulkan).
* **Setup**: `install_intel_npu.bat`

---

## 2. AMD Ryzen AI (XDNA NPUs) *(Detection / Probing Profile)*
* **Hardware**: Ryzen AI 300 / 8040 / 7040 (XDNA / XDNA 2).
* **Backend**: Optional ONNX Runtime DirectML package for device probing. All chat GGUF inference runs via `llama.cpp` on CPU (or Vulkan via `install_amd_igpu.bat` / `install_auto.bat`).
* **Setup**: `install_amd_npu.bat`

---

## 3. AMD Radeon Integrated GPU
* **Hardware**: Radeon 890M / 780M / 680M / Vega iGPU.
* **Backend**: Vulkan llama-cpp (falls back to CPU wheel if the Vulkan build is unavailable).
* **Setup**: `install_amd_igpu.bat`

---

## 4. Intel Integrated GPU
* **Hardware**: Arc 140V / 130V, Iris Xe, UHD Graphics.
* **Backend**: Vulkan llama-cpp + OpenVINO GPU plugin.
* **Setup**: `install_intel_igpu.bat`

---

## 5. NVIDIA Dedicated GPUs (CUDA)
* **Hardware**: GeForce RTX/GTX, Quadro, Titan, RTX Ada.
* **Backend**: CUDA 12.4+ / cuBLAS layer offload.
* **Setup**: `install_nvidia_cuda.bat` (alias `install_nvidia_dgpu.bat`)

---

## 6. AMD Radeon Dedicated GPU
* **Hardware**: Radeon RX 8000 / 7000 / 6000, Radeon Pro, Vega 64 / 56.
* **Backend**: Vulkan llama-cpp (CPU fallback if no wheel).
* **Setup**: `install_amd_dgpu.bat` (`install_amd_vulkan.bat` still calls this)

---

## 7. Intel Dedicated GPU
* **Hardware**: Arc Battlemage / Alchemist dGPUs.
* **Backend**: Vulkan llama-cpp + OpenVINO GPU plugin.
* **Setup**: `install_intel_dgpu.bat`

---

## 8. CPU Multi-Threading & Vector Mesh
* **Hardware**: Any supported Intel/AMD CPU.
* **Backend**: CPU llama-cpp only (masks GPU/NPU routing even if silicon is present).
* **Setup**: `install_cpu.bat`

---

## Automatic compose

`install_auto.bat` picks one GGUF wheel (CUDA > Vulkan dGPU > Vulkan iGPU > CPU) and adds NPU extras when an Intel or AMD NPU is present. Typical Intel Core Ultra: Vulkan llama **plus** OpenVINO NPU.

---

## License

This software and its installation modules are distributed under the **[GNU Affero General Public License Version 3 (AGPL-3.0)](../../LICENSE.txt)**.

