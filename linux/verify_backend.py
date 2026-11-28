#!/usr/bin/env python3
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
Real Backend & Model-Load Verification Script for A.U.R.A. (Linux / Cross-Platform).

Verifies:
  1. Installed llama-cpp-python version >= 0.3.36 and active backend (cpu/vulkan/cuda).
  2. Real Phi-4 Mini GGUF model load + 4-token smoke generation when model_q4.gguf is present.
  3. Optional OpenVINO live device driver check (--openvino) for GPU / NPU visibility.
"""
from __future__ import annotations

import argparse
import os
import sys
from importlib.metadata import version as pkg_version

_LINUX_DIR = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(_LINUX_DIR)
_SOURCE_DIR = os.path.join(_REPO_ROOT, "A.U.R.A. Source")
if _SOURCE_DIR not in sys.path:
    sys.path.insert(0, _SOURCE_DIR)

from bootstrap.bootstrap_llama import configure_llama_dll_paths, probe_llama_backend
from core.paths import find_model_path


def _parse_ver_tuple(ver_str: str) -> tuple[int, ...]:
    parts = []
    for tok in ver_str.split("."):
        digits = "".join(ch for ch in tok if ch.isdigit())
        if digits:
            parts.append(int(digits))
    return tuple(parts)


def verify_llama(backend: str, skip_model_load: bool = False) -> bool:
    print(f"[+] Verifying llama-cpp-python backend: {backend}")
    configure_llama_dll_paths()

    try:
        installed = pkg_version("llama-cpp-python")
    except Exception as exc:
        print(f"[X] llama-cpp-python is not installed: {exc}")
        return False

    print(f"    Installed llama-cpp-python version: {installed}")
    if _parse_ver_tuple(installed) < (0, 3, 36):
        print(f"[X] llama-cpp-python {installed} is below required minimum >=0.3.36.")
        return False

    ok, detail = probe_llama_backend(
        require_cuda=(backend == "cuda"),
        require_vulkan=(backend == "vulkan"),
    )
    if not ok:
        print(f"[X] Backend probe failed for '{backend}': {detail}")
        return False
    print(f"    Backend probe passed: {detail.splitlines()[0] if detail else 'ok'}")

    model_path = find_model_path("phi-4-mini", "model_q4.gguf")
    if skip_model_load:
        print("    Skipping model load (--skip-model-load).")
        return True

    if not model_path:
        print("[!] model_q4.gguf not found — skipping real model-load test.")
        print("    Download Phi-4 Mini via './linux/install.sh --with-model' to run full inference verification.")
        return True

    print(f"[+] Loading Phi-4 Mini GGUF from: {model_path}")
    import llama_cpp

    n_gpu_layers = -1 if backend in ("vulkan", "cuda") else 0
    llm = None
    try:
        llm = llama_cpp.Llama(
            model_path=model_path,
            n_ctx=256,
            n_gpu_layers=n_gpu_layers,
            verbose=False,
        )
        out = llm.create_chat_completion(
            messages=[{"role": "user", "content": "Reply with one word: Online"}],
            max_tokens=4,
            temperature=0.0,
        )
        reply = (out["choices"][0]["message"]["content"] or "").strip()
        print(f"    [OK] Model loaded & generated on '{backend}' (n_gpu_layers={n_gpu_layers}): {reply!r}")
        return True
    except Exception as exc:
        print(f"[X] Real model load / inference failed on '{backend}': {exc}")
        return False
    finally:
        if llm is not None:
            try:
                llm.close()
            except Exception:
                pass


def verify_openvino() -> bool:
    print("[+] Verifying OpenVINO device drivers (EXPERIMENTAL)...")
    try:
        import openvino as ov
        devices = list(ov.Core().available_devices)
    except Exception as exc:
        print(f"[X] OpenVINO import/init failed: {exc}")
        return False

    print(f"    OpenVINO available_devices: {devices}")
    accel = [d for d in devices if d.startswith("GPU") or d == "NPU"]
    if not accel:
        print("[X] No Intel GPU or NPU device exposed to OpenVINO (only CPU found).")
        print("    Install host Intel Level Zero GPU/NPU drivers before enabling OpenVINO acceleration.")
        return False
    print(f"    [OK] OpenVINO hardware accelerator(s) verified: {accel}")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Verify A.U.R.A. Linux LLM/OpenVINO backend")
    parser.add_argument("--backend", choices=("cpu", "vulkan", "cuda"), default="cpu")
    parser.add_argument("--openvino", action="store_true", help="Also verify OpenVINO GPU/NPU drivers")
    parser.add_argument("--skip-model-load", action="store_true", help="Skip loading model_q4.gguf")
    args = parser.parse_args()

    ok = verify_llama(args.backend, skip_model_load=args.skip_model_load)
    if args.openvino:
        ok = verify_openvino() and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
