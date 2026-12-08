# Changelog

All notable changes to Adaptive Underworld Recon Array (A.U.R.A.) are documented here. Canonical product version lives in `A.U.R.A. Source/core/version.py`.


---

**AI-assisted testing.** Bug testing, adversarial audits, and the resulting fixes are AI-assisted alongside custom validation scripts and automated test suites.


Ahead of each full release, changelogs appear on the active development branch. Automated test and verification scripts run against builds to catch regressions before final review and release.

---


## [v1.0-beta] — 2026-12-02 *(In Development — `v1.0-beta` Branch)*

Feature-complete offline all-in-one beta release featuring a full Fenris Creations / CCP game data Dogma fitting engine (`data/eve_dogma.sqlite`), dynamic versioning, refreshed 2026 EVE SDE/market/module data, Microsoft Phi-4 Mini local copilot refinement, unified Linux migration (`linux/`, *Experimental*), and full adversarial security and correctness hardening.

### Changed

- **Full Fenris Creations / CCP Game Data Dogma Fitting Engine & Fitting Lab Overhaul (`data/eve_dogma.sqlite`, `core/sde_store.py`, `core/eve_data.py`, `core/eve_modules_data.py`, `core/eve_ships_data.py`, `subsystems/fitting/engine.py`, `subsystems/fitting/stats.py`, `subsystems/fitting/parser.py`, `ui/tabs/fitting_tab.py`, `USER_GUIDE.md`):**
  - **Official CCP SDE SQLite Backend (`data/eve_dogma.sqlite`, `core/sde_store.py`, `subsystems/fitting/sde_store.py`):** Replaced ~17,700 lines of hardcoded static module and ship dictionaries in `core/eve_modules_data.py` and `core/eve_ships_data.py` with a thread-safe, read-only SQLite store (`DogmaSDEStore`) backed directly by the official CCP Static Data Export. Covers all **428+ published ship hulls**, **4,065+ modules/rigs/subsystems**, **1,017+ charges/ammunition/scripts**, **154 drones**, **1,308 implants/boosters**, and **513 skills** with exact CCP Dogma attributes and zero estimated values. Updated `core/eve_data.py` to merge all published SDE hulls and 4,000+ modules into `SHIP_DATABASE` and `MODULE_DATABASE`.
  - **Full Dogma Modifier Graph Engine (`subsystems/fitting/engine.py`):** Implemented `DogmaFitEngine` evaluating exact CCP SDE modifier graphs (`ItemModifier`, `LocationModifier`, `LocationGroupModifier`, `LocationRequiredSkillModifier`, `OwnerRequiredSkillModifier`, and bidirectional module↔charge `otherID` links) in canonical EVE operator precedence (`PreAssign` → `PreMul` → `PreDiv` → `ModAdd` → `ModSub` → `PostMul` → `PostDiv` → `PostPercent` → `PostAssign`).
  - **Exact Stacking Penalties & Simulations (`subsystems/fitting/engine.py`, `subsystems/fitting/stats.py`):**
    - Applied canonical EVE stacking penalty curves (`S(n) = exp(-((n-1)/2.67)^2)`) with separate positive/negative chains strictly to non-stackable attributes (`stackable == 0`) from module/rig/charge/subsystem sources, preserving unpenalized exemptions for skills, ship bonuses, implants, `Damage Control`, `Assault Damage Control`, and `Reactive Armor Hardener`.
    - Added exact Turret, Missile, Entropic Disintegrator, and Drone DPS & Volley (with loaded charges/ammo and ship/skill/module bonuses), Active Shield/Armor Repair and Passive Shield Regen (`EHP/s`), Omni and Lowest-Resistance EHP across Shield/Armor/Hull, closed-form event-driven capacitor simulation (stability, equilibrium %, depletion countdown, Cap Booster injections), sub-warp mobility (mass, agility, align time, cold/AB/MWD speed, MWD signature bloom, warp speed), and targeting telemetry (lock range, max locked targets, scan resolution, sensor strength).
    - Rebuilt fitting validation (`validate_module_fit`) on exact CCP SDE rules for turret/launcher hardpoints (effects 42/40), rack slot limits (including dynamic T3 Strategic Cruiser subsystem slot/hardpoint bonuses), rig size compatibility, and `maxGroupFitted` restrictions.
  - **Fitting Lab UI & EFT Charge Support (`subsystems/fitting/parser.py`, `ui/tabs/fitting_tab.py`, `USER_GUIDE.md`):**
    - Preserved raw `Module, Charge` EFT lines (`high_slots_raw`, `mid_slots_raw`, `low_slots_raw`) in `FittingParser` so loaded ammo, scripts, and cap booster charges round-trip cleanly into Dogma calculations and EFT exports.
    - Added a **Skill Profile** selector (`Skills: All V`, `Skills: All IV`, `Skills: All 0`) across all 513 EVE skills (defaulting to All V).
    - Added **right-click slot context menus** on fitted modules to load/unload compatible SDE charges/ammo, toggle module states (`Auto`, `Active`, `Overheated`, `Offline`) with visual styling, or remove modules.
    - Added the **Offense & Tank** readout (`OffenseTankWidget`: Total/Turret/Missile/Drone DPS & Volley, Active/Passive Tank EHP/s, and Drone count/bandwidth/bay capacity) and expanded **Navigation & Targeting** (`MobilityWidget`) with cold vs. active speed, signature radius, lock range, max locked targets, and scan resolution.
    - Added `Subsystem` to the module slot filter, capped initial module list rendering (`250` unfiltered / `400` filtered) for smooth UI performance across 4,000+ modules, and updated `USER_GUIDE.md` to document the upgraded Dogma engine.
- **Codebase Notes, Comments & Docstring Refinement (`core/`, `entry/`, `bootstrap/`, `hardware/`, `subsystems/`, `ui/`, `linux/`, `requirements/`):**
  - Audited inline comments and docstrings across 46 files to keep notes direct, concise, and accurate to current behavior (updating stale ship/module counts, Dogma/AI/UI/VOIP/wormhole descriptions, and `requirements-base.txt` references).
  - Removed obsolete internal audit/bug tags, redundant comments, and legacy split-file labels, and added brief clarifying notes for non-obvious invariants (lazy `EventBus` import, CCP Dogma effect category IDs, DLL directory handle retention, `pymumble` state codes, UTC/local timestamp fallback, and compatibility aliases).
- **Beta Promotion (`v1.0-beta`):** Bumped canonical product version to `v1.0-beta` in `A.U.R.A. Source/core/version.py` (`VERSION`, `__version__`, `APP_VERSION`) on the dedicated `v1.0-beta` branch (not merged to `main`; standalone installer deferred).
- **Dynamic Versioning & Housekeeping:**
  - Updated `A.U.R.A. Source/scripts/run.bat` and `A.U.R.A. Source/bat scripts for install/_bootstrap_venv.bat` to read `VERSION` dynamically from `core/version.py` rather than hardcoding release tags.
  - Removed hardcoded release version stamps from Python module docstrings across `core/`, `entry/`, `subsystems/`, `ui/tabs/`, and `.gitignore` so `core/version.py` acts as the single source of truth.
  - Updated `tools/version_info.py` (`parse_version_tuple`) to parse both 2-part (`v1.0-beta`) and 3-part (`v1.0.0-beta.1`) version strings cleanly.
  - Converted version and market price unit tests to validate dynamic consistency invariants against `core/version.py` and `core/eve_market_data.py`.
- **Microsoft Phi-4 Mini Local Copilot:** Updated `core/config.py` (`model_display_name`, `aura_system_prompt`), in-app Credits modal, and documentation (`README.md`, `USER_GUIDE.md`, `DEVELOPER.md`, `SECURITY.md`, `CREDITS.md`, `LEGAL.md`) to highlight **Microsoft Phi-4 Mini (4-bit Q4_K_M GGUF)** via `llama.cpp` (CPU, NVIDIA CUDA, or Vulkan on AMD/Intel GPUs) as the sole supported local EVE Online copilot companion (no custom fine-tuned model released at this time) and graduated the 11-tab feature set out of alpha experimental banners.
- **Refreshed 2026 Offline Market Pricing & Ore Reprocessing (`core/eve_market_data.py`):**
  - Updated Jita 4-4 offline mineral baselines (`Tritanium` through `Morphite`) and recalculated all raw ore prices to match 2026 mineral parity.
  - Added full enhanced null-sec and wormhole ore variants (`Pure/Pristine Jaspet`, `Vivid/Radiant Hemorphite`, `Vitric/Glazed Hedbergite`, `Iridescent/Prismatic Gneiss`, `Onyx/Obsidian Ochre`, `Bright/Gleaming Spodumain`, `Sharp/Crystalline Crokite`, `Triclinic/Monoclinic Bistot`, `Crimson/Prime Arkonor`, `Magma/Vitreous Mercoxit`), PLEX/Skill Injector baselines, and expanded faction price-tier matching (`Domination`, `Thukker`, `Sisters`, `Veles`, `Syndicate`, `Synchronizer`).
- **Expanded Fitting Lab Module Catalog (`core/eve_modules_data.py`):**
  - Added 65 new canonical Dogma modules (604 total): Empire & Pirate Faction tank/propulsion/weapon-upgrade/tackle/cap-warfare modules (`Imperial Navy`, `Federation Navy`, `Caldari Navy`, `Republic Fleet`, `Domination`, `Dark Blood`, `True Sansha`, `Shadow Serpentis`, `Dread Guristas`, `Thukker`, `Veles`), Deadspace A/C/X-Type modules (`Pithum`, `Gist`, `Gistum`, `Corpum`, `Corpus`, `Centus`, `Coreli`, `Corelum`), EDENCOM Vorton Projectors & Tuning Systems, Revenant Deathless Breacher Pod Launchers, and Fractured Skies Empire & Pirate **Synchronizer Rigs**.
- **Platform Focus & Documentation Alignment:**
  - Primary verified beta target is Windows (`AURA_Setup_v1.0-beta.exe` standalone installer + `SHA256SUMS.txt` / `.sha256` checksums, and source launch) and Steam Proton 11+.
  - Updated `LEGAL.md` to include `GPL-3.0` upstream dependencies (`PyQt6`, `pymumble`), removed `openvino-telemetry` from `requirements-intel-npu.txt`, removed dead `tools/fetch_voip_runtime.py` references, and aligned VOIP Opus requirements, LOC (~55,000), and tab count (11) claims across documentation and UI notices.

### Added — Unified Cross-Platform Linux Migration (`linux/`, *Experimental*)

- **Single Shared Codebase:** Migrated Linux support back into this repository by unifying all 12 platform-sensitive Python modules (`core/paths.py`, `core/config.py`, `entry/app.py`, `bootstrap/`, `hardware/detector.py`, `subsystems/ai/engine.py`, `subsystems/ai/ingestion.py`, `subsystems/combat/service.py`, `subsystems/voip_mumble/runtime.py`, `ui/app_window.py`) behind `sys.platform` guards so Windows, Steam Proton, and native Linux share one `A.U.R.A. Source/` tree.
- **Unified Distro Installer (`linux/install.sh`):** Supports **Debian/Ubuntu**, **Fedora**, **Arch**, and **openSUSE** (*Experimental* until verified on real hardware):
  - Detects immutable/atomic distros (SteamOS, Bazzite, Silverblue/Kinoite, Universal Blue, MicroOS) before `ID_LIKE` fallback and exits with Steam Proton / Distrobox guidance.
  - Installs Qt6 XCB cursor (`libxcb-cursor0` / `xcb-util-cursor`), GPU-specific Vulkan ICDs (`vulkan-radeon`/`vulkan-intel` on Arch, `libvulkan_radeon`/`libvulkan_intel` on openSUSE, `mesa-vulkan-drivers` on Debian/Ubuntu/Fedora), `libopus`, and Tesseract OCR.
  - Handles Python `< 3.12` and `>= 3.14` via `uv venv --python 3.12 --seed` (prompting before installing a pinned, SHA-256-verified `uv` release if absent), validates existing venv Python versions on reruns (backing up incompatible venvs instead of failing), and uses TLS ≥ 1.2 downloads.
  - Enforces `llama-cpp-python>=0.3.36` with host CUDA version matching and automatic CMake/C++ source-build fallback; includes optional `--openvino` with live `GPU`/`NPU` driver verification.
  - Prompts (`[Y/n]`) to download Microsoft Phi-4 Mini GGUF (~2.5 GB, `--with-model` / `--no-model`) from a pinned Hugging Face commit revision with GGUF header/size validation and mandatory fail-closed SHA-256 verification against `core/version.py` (`MODEL_SHA256`, overridable via `AURA_MODEL_SHA256`) before promoting `.part` files.
- **Launcher, Desktop Entry & Verification:** Added symlink-safe & space-safe `linux/run_aura.sh` (`readlink -f`), clean `linux/aura.desktop` (generated via Python literal replacement to handle special path characters safely), `linux/verify_backend.py` (real model-load smoke test), shared `A.U.R.A. Source/requirements/requirements-base.txt`, and `.gitattributes` (enforcing LF on `*.sh` and `*.desktop`).
- **Companion Edition Reference:** Removed legacy references to the archived separate Linux repo and documented **[Adaptive-Underworld-Recon-Array](https://github.com/JeffTheNerdDev96/Adaptive-Underworld-Recon-Array)** as the active non-AI / non-LLM Rust companion edition based on this repository.

### Security Patches

- **Prompt Injection Hardening (`core/input_safety.py`, `subsystems/ai/engine.py`):** Neutralized ChatML control tokens (`<|...|>`) and closing delimiter breakouts (`[/{label}]`) inside `wrap_untrusted()`, and removed the leading-`[` prompt wrapping bypass in `UnifiedInferenceEngine`.
- **XMPP Roster Push Validation (`subsystems/xmpp_chat/client.py`):** Enforced RFC 6121 §2.1.6 sender validation (empty `from` or own bare JID only) and `{jabber:iq:roster}query` namespace validation on incoming IQ `set` stanzas; unauthorized pushes now receive a `<forbidden/>` error.
- **XMPP TLS & SASL Downgrade Prevention (`subsystems/xmpp_chat/client.py`, `subsystems/xmpp_chat/models.py`):** Added explicit `direct_tls` configuration override, fixed Direct TLS detection when `host_override` is set, and refused SASL `PLAIN` authentication unless the active socket is an `ssl.SSLSocket`.
- **XMPP JID Log Redaction (`subsystems/xmpp_chat/client.py`):** Removed `cfg.jid` from `PermissionError` messages on authentication failure so pilot JIDs never leak into `crash.log`.
- **XML DOCTYPE/Entity Rejection (`subsystems/xmpp_chat/client.py`):** Rejected XMPP stanzas containing `<!DOCTYPE` or `<!ENTITY` declarations prior to `ElementTree.fromstring()` parsing.
- **Qt RichText / HTML Escaping (`ui/tabs/xmpp_tab.py`, `ui/tabs/map_tab.py`, `ui/tabs/wormhole_tab.py`):** Escaped dynamic sender names, system names, wormhole labels, and status strings with `escape_html()` before inserting into Qt rich-text views.
- **Symlink & Path Safety (`subsystems/combat/service.py`, `core/input_safety.py`):** Enforced `is_safe_log_file()` validation before reading gamelog files in `CombatSubsystem` and added a `threading.Lock` + 5 s TTL to `_REALPATH_CACHE`.
- **Credential Hygiene & Input Bounds (`subsystems/voip_mumble/client.py`, `ui/tabs/fitting_tab.py`):** Cleared in-memory Mumble password/token fields on disconnect and capped EFT file imports to 1 MiB.
- **Payload Checksum Integrity (`A.U.R.A. Source/data/checksums.sha256`):** Regenerated the SHA-256 manifest against all tracked `A.U.R.A. Source/` files (128/128 entries verified matching).

### Fixed — Bug Fixes, Concurrency, Cross-Platform, Performance & Installers

- **Pre-Beta Stability & Logic Fixes (`subsystems/ai/engine.py`, `tools/build_standalone.py`, `subsystems/combat/service.py`, `subsystems/dscan/service.py`, `subsystems/xmpp_chat/client.py`, `ui/app_window.py`):**
  - **Removed Unused Dummy NPU Graph Compilation (`subsystems/ai/engine.py`):** Removed the legacy random 512×512 OpenVINO/DirectML dummy MatMul graph and startup compilation from `NeuralHardwareCoProcessor` and `_load_model()` (retaining a clean no-op compatibility stub), removed the unused `numpy` import in `engine.py`, and aligned documentation to clearly state that 100% of local LLM inference runs on `llama.cpp` (CPU, NVIDIA CUDA, or Vulkan).
  - **Bundled Dogma SDE in Standalone Builds (`tools/build_standalone.py`):** Added `data/eve_dogma.sqlite` to PyInstaller `--add-data` so standalone builds no longer raise `FileNotFoundError` in the Fitting Lab or SDE lookups.
  - **Eliminated Combat EventBus Deadlock Hazard (`subsystems/combat/service.py`):** Deferred `event_bus.publish()` in `CombatSubsystem.feed_line()` until after `self._lock` is released so synchronous same-thread subscribers reading locked properties cannot deadlock.
  - **Non-Destructive 5-Minute Idle Standby (`ui/app_window.py`):** Updated `_on_idle_timeout()` to unload the local model without wiping `chat_history` or `chat_display` (reserving full conversation clearing for manual **Purge**).
  - **Fixed D-Scan Default Snapshot Diffing (`subsystems/dscan/service.py`):** Updated `parse_dscan()` to persist `self.last_analysis = analysis` so `diff_snapshots(current)` defaults cleanly to the previous sweep.
  - **Wired Threat Audio Alerts (`ui/app_window.py`):** Connected `ThreatAlertEvent.trigger_sound` to a debounced cross-platform alert chime (`winsound.MessageBeep` on Windows, `QApplication.beep()` elsewhere), respecting the alerts toggle.
  - **Fixed Escaped HTML in Chat Headers (`ui/app_window.py`):** Removed raw `<b>` tags from large D-Scan and critical threat chat headers that were previously rendered literally by `escape_html()`.
  - **Fixed XMPP Disconnect Join Race (`subsystems/xmpp_chat/client.py`):** Updated `disconnect()` to join the worker thread using `_WORKER_JOIN_SEC` (3 s) instead of a hardcoded `0.5 s` timeout, clearing `self._worker_thread` only once stopped.

- **Numeric & Locale Parsing (`core/input_safety.py`, `subsystems/utilities/`, `subsystems/combat/parser.py`, `subsystems/dscan/parser.py`):** Fixed `parse_float_safe()` so single-dot 3-decimal floats (`1.250 AU`, `1.500 m3`) parse as decimals instead of multiplying by 1,000×, while preserving European dot-thousands parsing for whole-integer EVE mining units (`1.200 units`) and D-Scan meter distances (`1.500 m`).
- **Intel Clear Negation & Hostile Override (`subsystems/intel/parser.py`):** Prevented negated phrases (`not clear`, `unsafe`) and messages containing explicit hostile indicators (ships, explicit pilot counts, cyno, bubble) from being misclassified as `CLEAR`.
- **Location Spoofing & Log Classification (`subsystems/intel/location.py`, `subsystems/intel/monitor.py`):** Restricted jump/channel location parsing to system/gamelog lines (`EVE System >`, `(none)`, `(notify)`, or non-chat lines) so Local player chat cannot spoof pilot location; tightened `_is_local_file()` (strict `Local_*.txt` regex) and `_is_gamelog_file()` (exact `gamelogs` parent directory).
- **Split Multi-Byte UTF-8 & XMPP Stanza Framing (`subsystems/intel/monitor.py`, `subsystems/combat/service.py`, `subsystems/xmpp_chat/client.py`):** Added `_trim_incomplete_utf8()` to preserve multi-byte UTF-8 characters split across read chunk boundaries, and replaced naive closing-tag search in XMPP with a depth-counted tag scanner so nested `<message>` stanzas (Carbons/MAM) parse intact.
- **Fitting Lab & Dogma Engine (`subsystems/fitting/parser.py`, `stats.py`, `dogma.py`, `core/eve_modules_data.py`, `ui/tabs/fitting_tab.py`):**
  - Restricted EFT block-4 `subsystems` classification to Strategic Cruisers only.
  - Removed erroneous `cpu_bonus = 15.0` from generic `"power diagnostic"` modules; added missing `'cpu_bonus_pct': 0.115` to `Dread Guristas Co-Processor` and normalized `Gist X-Type X-Large Shield Booster` size schema.
  - Recomputed `armor_ehp`, `shield_ehp`, `ehp`, `omni_ehp`, and `lowest_ehp` inside `apply_wormhole_weather()` (e.g., Wolf-Rayet C6 armor HP bonuses now update EHP).
  - Enforced `is_launcher_module()` / `is_turret_module()` for hardpoint counting, added `"breacher pod launcher"` to launcher keywords, and excluded `"tuning system"` / `"radiation sink"` from turret keywords.
- **Concurrency & Thread Safety (`core/event_bus.py`, `core/error_handler.py`, `subsystems/intel/monitor.py`, `subsystems/xmpp_chat/service.py`, `subsystems/voip_mumble/service.py`, `subsystems/combat/service.py`, `ui/app_window.py`):**
  - Added `threading.RLock` / `Lock` guards around `EventBus._subscribers` (plus `moveToThread(app.thread())`), `LiveChatMonitor` config/state maps, XMPP/VOIP service collections, combat damage totals, and `crash.log` rotation.
  - Removed re-entrant `QApplication.processEvents()` from `_execute_tactical_prompt()`, closed sockets before bounded 0.5 s joins on XMPP/Mumble disconnect, and logged `_tail_worker` exceptions via `log_soft_failure()`.
- **Cross-Platform & Runtime Fixes (`core/paths.py`, `entry/app.py`, `subsystems/xmpp_chat/client.py`, `subsystems/voip_mumble/runtime.py`, `subsystems/intel/monitor.py`, `subsystems/ai/ingestion.py`):**
  - Defaulted Windows `get_logs_dir()` to `%LOCALAPPDATA%\aura\logs` (with `AURA_PORTABLE=1` / `AURA_LOG_DIR` overrides) to prevent write failures in read-only install directories.
  - Switched XMPP to `socket.create_connection()` (IPv4 + IPv6) and dynamic `platform.system()` in `jabber:iq:version`; resolved `voip_runtime/` via `get_app_root()`; shared Proton/Steam/Flatpak/Lutris/Wine log scanning in `find_default_gamelog_dir()`; added `pytesseract` fallback on Windows when `winocr` is unavailable; exported `PROTOCOL_BUFFERS_PYTHON_IMPLEMENTATION=python` at entry startup (`entry/app.py`, `run.bat`, `Launch_A.U.R.A_Debug.bat`) for `pymumble` / `protobuf 7.x` compatibility.
- **Performance & Memory Bounds (`subsystems/intel/monitor.py`, `subsystems/combat/service.py`, `subsystems/intel/expiration.py`):** Stopped per-poll UTF-8 encoding re-detection after `last_pos >= 16`, capped `_partial_buffers` at 64 KB per file, and bounded `StaleIntelManager.active_reports` to 200 entries with inline expiration pruning.
- **Windows & Linux Installer Reliability (`hardware/profile.py`, `requirements/select_hardware_profile.py`, `requirements/requirements.txt`, `bat scripts for install/*.bat`, `scripts/Launch_A.U.R.A_Debug.bat`, `requirements/README.md`):**
  - Fixed `profile_json_path()` to resolve `A.U.R.A. Source/requirements/hardware_profile.json` instead of nesting under `hardware/`.
  - Enforced `pip` and script exit-code checks across `select_hardware_profile.py`, `_install_llama_wheel.bat`, and all 8 named `install_*.bat` scripts; pinned `llama-cpp-python>=0.3.36` and removed `llama-cpp-python` from base `requirements.txt` so wheel indexes are always used.
  - Replaced destructive `rmdir /s /q` in `_bootstrap_venv.bat` with confirmation and safe `venv.bak` backup; passed paths via environment variables instead of inline `-c` string interpolation; removed the no-op `configure_qt_paths()` subprocess call in `Launch_A.U.R.A_Debug.bat` and corrected `requirements/README.md`.
- **Import Hygiene (`subsystems/intel/monitor.py`):** Removed unused `import glob` so production source passes `tools/audit_imports.py` with zero warnings.
