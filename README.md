> **V1.0 Beta Official Launch: Week of December 6th, 2026**
>
> Big thanks to everyone who has been testing, using, and giving feedback through this almost 6 month alpha process. The v1.0 beta release has been adjusted to the week of December 6th, 2026 while wrapping up a few remaining bug fixes. The release installer, SHA checksums, and full merged source code will be up on GitHub soon, with the full Rust rework without AI planned to follow shortly after.

# Adaptive Underworld Recon Array (A.U.R.A.)

**v1.0-beta** — unofficial New Eden all-in-one tactical companion. Designed with a 100% No-ESI, offline-first architecture: A.U.R.A. operates with local log tailing, clipboard parsing, offline SDE Dogma & market datasets, and a local **Microsoft Phi-4 Mini** EVE Online copilot companion, with optional opt-in network connectivity for Alliance XMPP communications and Mumble voice comms. No cloud telemetry. Zero ESI calls.

**EVE Online**, the **EVE logo**, and related marks are trademarks of **Fenris Creations** (FC Games / formerly CCP Games / CCP hf). All rights are reserved worldwide. All other trademarks are the property of their respective owners. EVE Online, the EVE logo, and all associated logos, designs, artwork, screenshots, character models, hulls, storylines, world lore, and game mechanics are the intellectual property of Fenris Creations.

A.U.R.A. is an unofficial, community-developed, fan-made tactical companion. It is **not** affiliated with, endorsed by, sponsored by, or operated in partnership with **Fenris Creations**, **FC Games**, or their affiliates.

---

Windows & Proton support: Verified on native Windows 10/11 and **Steam Proton 11+** (Ubuntu 24.04 / Fedora 43).

Native Linux support *(Experimental)*: Unified directly in this repository under [`linux/`](linux/README.md) (`./linux/install.sh` for Debian/Ubuntu, Fedora, Arch, and openSUSE — sharing the same `A.U.R.A. Source/` codebase).

**Other Active Supported Edition (Rust, No-AI / No-LLM):** [Adaptive-Underworld-Recon-Array](https://github.com/JeffTheNerdDev96/Adaptive-Underworld-Recon-Array) — a Rust implementation based on this repository, built **without AI and without LLM integration** for pilots who want a pure deterministic local EVE Online tactical companion.

---

## Tabs/Features

A.U.R.A. organizes its tactical suite into eleven specialized desktop tabs:

1. **Live Intel Radar** — Real-time chat log and game log tailer featuring heuristic threat classification (CLEAR to CRITICAL), hop-range proximity rings, and automated Windows alerts.
2. **Combat & Threat HUD** — Real-time combat telemetry tailing active gamelogs: 10s/30s/60s rolling incoming and outgoing DPS, 4-tier damage profiles (EM, Thermal, Kinetic, Explosive), active hostile tackle & EWAR tracking, live event stream, and one-click neural handover.
3. **D-Scan** — Dedicated Directional Scan analyzer with automatic ship class grouping, itemized vessel quantities (`Class : Count : Specific Ships xQty`), snapshot diffing (`DScanSnapshotDiff`), and on-demand "Ask A.U.R.A." tactical handovers.
4. **Composition** — Friendly fleet composition vs. hostile fleet analyzer. Includes multi-role breakdowns (Logistics, Interdictors/Tackle, Strategic Cruisers, Mainline DPS, T2 Recons / EAS, Covert Ops) and local matchup heuristics.
5. **Map** — Interactive stargate bubble graph centered on your current solar system, complete with intel threat overlays, BFS route planning, and custom system avoidance.
6. **Anokis** — Wormhole chain mapping for Anoikis J-space: interactive topology hierarchies, system class badges (C1–C6, Thera, Pochven, K-space), mass/lifetime decay tracking, static exit resolution, environmental weather multipliers (Wolf-Rayet, Pulsar, Magnetar, etc.), and cosmic signature management via EVE probe scanner clipboard ingestion.
7. **Utilities** — Industrial & tactical multi-suite:
   - *Cargo & Loot Valuation*: Offline inventory appraisal ($m^3$, ISK value, hauler sizing).
   - *Reprocessing & Refining*: Ore refining yields and net profit/loss with station/citadel tax adjustments.
   - *Survey Scanner & Mining Ledger*: Rock depletion planner, laser cycle throughput ($m^3$/hr), and session mining ledger.
   - *Killmail Importer & EFT Exporter*: Kill report analysis and automated EFT fitting conversion.
   - *Planetary Industry (PI)*: P0–P4 commodity production trees and POCO customs export tax.
   - *Item & Market Index*: Offline SDE baseline prices and volumes.
8. **Fitting** — Fitting Lab and EFT import/export with visual slot layouts, Dogma mathematical engine (stacking penalties, capacitor stability, align time, drone bay DPS, pirate implants, combat boosters, and J-space weather), hardpoint limits, and single-module constraints.
9. **XMPP** — Alliance tactical messaging and broadcast ping receiver (`xmpp_chat`). Features real-time MUC broadcast channel monitoring, ping urgency classification (CTA, StratOp, Formup), roster DMs, server room directory, and one-click tactical handover to A.U.R.A. Chat.  
   * *Security Notice:* XMPP credentials exist strictly in volatile memory for the active session and are **never saved to disk or configuration files**.
10. **VOIP** — Built-in Mumble client for alliance voice comms (`voip_mumble`). Channel tree with double-click join, hold-to-talk push-to-talk, server-synced mute/deafen, microphone and speaker device selection with live level meters, 48 kHz Opus voice, channel text chat, and Ask A.U.R.A. channel-transcript briefings.  
   * *Security Notice:* Mumble credentials are ephemeral — volatile memory only, wiped on disconnect, **never saved to disk**. Self-signed community servers require an explicit per-session opt-in.
11. **A.U.R.A. Chat** — Local EVE Online copilot companion powered by **Microsoft Phi-4 Mini (4-bit Q4_K_M GGUF)** via `llama.cpp`. Runs entirely on your local system (**CPU, NVIDIA CUDA, or Vulkan** on AMD/Intel GPUs) for tactical briefings, live telemetry snapshots, fitting/D-Scan reviews, document parsing, and screenshot OCR. No custom fine-tuned model is distributed for `v1.0-beta`; Microsoft Phi-4 Mini is the sole supported local copilot model.

User operations: [USER_GUIDE.md](USER_GUIDE.md). Code internals & architecture: [DEVELOPER.md](DEVELOPER.md). Security & privacy policy: [SECURITY.md](SECURITY.md). Legal terms & disclaimers: [LEGAL.md](LEGAL.md). Release notes: [CHANGELOG.md](CHANGELOG.md).

## Screenshots

Operations captions live in [USER_GUIDE.md](USER_GUIDE.md). Tab order matches the app:

<table>
<tr>
<td align="center"><b>Live Intel Radar</b><br><img src="docs/assets/live-intel-radar-v1.0-beta.png" alt="Live Intel Radar" width="420"></td>
<td align="center"><b>Combat &amp; Threat HUD</b><br><img src="docs/assets/combat-hud-v1.0-beta.png" alt="Combat &amp; Threat HUD" width="420"></td>
</tr>
<tr>
<td align="center"><b>D-Scan</b><br><img src="docs/assets/dscan-tool-v1.0-beta.png" alt="D-Scan" width="420"></td>
<td align="center"><b>Composition</b><br><img src="docs/assets/comp-tool-v1.0-beta.png" alt="Composition" width="420"></td>
</tr>
<tr>
<td align="center"><b>Map</b><br><img src="docs/assets/map-tool-v1.0-beta.png" alt="Map" width="420"></td>
<td align="center"><b>Anokis</b><br><img src="docs/assets/wh-tool-v1.0-beta.png" alt="Anokis" width="420"></td>
</tr>
<tr>
<td align="center"><b>Utilities</b><br><img src="docs/assets/utilities-tool-v1.0-beta.png" alt="Utilities" width="420"></td>
<td align="center"><b>Fitting</b><br><img src="docs/assets/fitting-tool-v1.0-beta.png" alt="Fitting" width="420"></td>
</tr>
<tr>
<td align="center"><b>XMPP</b><br><img src="docs/assets/xmpp-tool-v1.0-beta.png" alt="XMPP" width="420"></td>
<td align="center"><b>VOIP</b><br><img src="docs/assets/voip-tool-v1.0-beta.png" alt="VOIP" width="420"></td>
</tr>
<tr>
<td align="center" colspan="2"><b>A.U.R.A. Chat</b><br><img src="docs/assets/chat-tool-v1.0-beta.png" alt="A.U.R.A. Chat" width="420"></td>
</tr>
</table>

---

## Offline-First Architecture

A.U.R.A. is engineered so that it **can be used as an offline-only app**:
* **Local Neural Inference:** Microsoft Phi-4 Mini GGUF inference runs entirely locally via `llama.cpp` on CPU, NVIDIA CUDA, or Vulkan (AMD/Intel GPUs). Zero prompts or chat histories are sent to remote APIs.
* **Offline SDE Database:** Solar systems, stargates, ship hulls, and dogma attributes are bundled locally in `eve_map.json` and `core/eve_data.py`.
* **Passive Local Log Tailing:** Intel feeds read standard client text logs directly from disk.
* **Opt-In External Connectivity:** Outbound network connections are strictly opt-in and restricted to user-configured Alliance XMPP servers and Mumble voice servers. If not configured, the app operates completely offline in closed local compute mode.

---

## Running A.U.R.A.

```bash
git clone https://github.com/JeffTheNerdDev96/A.U.R.A-eve-tool.git
cd A.U.R.A-eve-tool
```

**Windows:**
1. `A.U.R.A. Source/bat scripts for install/install_auto.bat` (or a named hardware script in that folder).
2. `scripts/run.bat` (or `A.U.R.A. Source/scripts/run.bat`)

**Native Linux *(Experimental — Debian/Ubuntu, Fedora, Arch, openSUSE)*:**
1. `./linux/install.sh`
2. `./linux/run_aura.sh` (or `aura` from your terminal / desktop application menu)

Standalone installer: `AURA_Setup_v1.0-beta.exe` (with `AURA_Setup_v1.0-beta.exe.sha256` / `SHA256SUMS.txt` verification).

Details on hardware profiles and co-processors: [requirements/README.md](A.U.R.A.%20Source/requirements/README.md).

Mumble VOIP connections require the native Opus codec library (`A.U.R.A. Source/voip_runtime/opus.dll` on Windows, or system `libopus` installed via `./linux/install.sh` on Linux). Without it, Mumble connections cannot be initialized.

---

## Known Issues

The following issues are known in `v1.0-beta` and will be resolved at a later date:

- **Non-Functional Intel/AMD NPU Acceleration:** Intel AI Boost (OpenVINO) and AMD Ryzen AI (DirectML) NPU acceleration is currently non-functional (`NeuralHardwareCoProcessor` in `subsystems/ai/engine.py` only compiles an unused dummy graph at startup while 100% of real local LLM inference runs via `llama.cpp` on CPU, NVIDIA CUDA, or Vulkan).
- **Standalone Build Missing Dogma Database:** `tools/build_standalone.py` does not currently bundle `data/eve_dogma.sqlite`, causing `FileNotFoundError` in standalone builds when using the Fitting Lab or SDE lookups.
- **Combat Event Bus Deadlock Hazard:** `CombatSubsystem.feed_line()` calls `event_bus.publish()` while holding a non-reentrant `threading.Lock`; synchronous same-thread subscribers reading any locked property will deadlock.
- **Destructive Chat Idle Timeout:** After 5 minutes of inactivity, `_on_idle_timeout()` unconditionally clears `chat_history` and `chat_display` in addition to unloading the model.
- **D-Scan Default Diff:** `parse_dscan()` does not update `self.last_analysis`, breaking default snapshot diffing.
- **Unwired Threat Audio Alerts:** `ThreatAlertEvent.trigger_sound=True` does not currently trigger audio playback.
- **Escaped HTML in Large D-Scan Chat Headers:** Literal `<b>` tags may appear in large D-Scan chat headers.
- **XMPP Disconnect Race:** `disconnect()` ignores `_WORKER_JOIN_SEC` (3 s) and uses a hardcoded `0.5 s` worker join timeout.

---

## Credits & Attributions

Full attributions: [CREDITS.md](CREDITS.md) and the **Credits** modal in the application.

Inspired by [RIFT](https://riftforeve.online), [PYFA](https://github.com/pyfa-org/Pyfa), and [dscan.info](https://dscan.info). Map data from [Fuzzwork](https://www.fuzzwork.co.uk). XMPP protocol specifications by the XMPP Standards Foundation (XSF). Mumble voice protocol support via [pymumble](https://github.com/azlux/pymumble), with the Opus codec from the [Xiph.Org Foundation](https://opus-codec.org/) (conda-forge `libopus` build). EVE Online is intellectual property of Fenris Creations / CCP Games.

---

## License

Adaptive Underworld Recon Array (A.U.R.A.) is free and open-source software distributed under the terms of the **[GNU Affero General Public License Version 3 (AGPL-3.0)](LICENSE.txt)**.


---

## AI-Assisted Development & Quality Assurance

**AI is intended to supplement, not replace, development and testing.**

A.U.R.A. is an all-in-one tool with 11 major features and about 55,000 lines of custom code. As a solo developer, I use AI-assisted code review, edge-case testing, and validation together with custom debugging scripts and automated test suites to look for bugs, regressions, and performance issues.

Each release undergoes an AI-assisted adversarial audit and verification pass. Suggested fixes and tests are checked in the source, reproduced, and run through the existing validation tools before they are applied.

Local AI-tool configuration and working files, including the `.agents/` directory, are listed in `.gitignore`. They are not part of the tracked source.
