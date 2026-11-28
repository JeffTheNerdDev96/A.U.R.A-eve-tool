# Changelog

All notable changes to Adaptive Underworld Recon Array (A.U.R.A.) are documented here. Canonical product version lives in `A.U.R.A. Source/core/version.py`.


---

**AI-assisted testing.** From v0.7.1-alpha.1 onward, bug testing and the resulting edits were AI-assisted, using models from xAI, Anthropic, Meta, OpenAI, and DeepSeek.


Ahead of each full release, changelogs will appear on the main or development branches. My 29 custom scripts run against these builds and feed their results to the models, which report bugs, review them, and push fixes to the repo for a final review before release.

Because this process depends on script results, model findings, user feedback, and real-world testing, the delay between a changelog entry and the updated repo files, and before full installer rebuilds, will vary.

---


## [v1.0-beta] — 2026-11-28 *(In Development — `v1.0-beta` Branch)*

Active development beta branch (Feature-Complete Offline All-in-One Suite, Dynamic Versioning, Refreshed 2026 SDE/Market/Faction Module Catalog, Microsoft Phi-4 Mini Copilot Refinement, Pre-Beta Debug Pass).

### Changed

- **Beta Promotion (`v1.0-beta`):** Bumped canonical product version from `v0.7.1-alpha.6` to `v1.0-beta` in `A.U.R.A. Source/core/version.py` (`VERSION`, `__version__`, `APP_VERSION`) on the dedicated `v1.0-beta` branch (not merged to `main`; standalone installer deferred).
- **Dynamic Versioning & Housekeeping:**
  - Updated `A.U.R.A. Source/scripts/run.bat` and `A.U.R.A. Source/bat scripts for install/_bootstrap_venv.bat` to read `VERSION` dynamically from `core/version.py` rather than hardcoding release tags.
  - Removed hardcoded release version stamps from Python module docstrings across `core/`, `entry/`, `subsystems/`, `ui/tabs/`, and `.gitignore` so `core/version.py` acts as the single source of truth.
  - Updated `tools/version_info.py` (`parse_version_tuple`) to parse both 2-part (`v1.0-beta`) and 3-part (`v1.0.0-beta.1`) version strings cleanly.
  - Converted version and market price unit tests to validate dynamic consistency invariants against `core/version.py` and `core/eve_market_data.py`.
- **Microsoft Phi-4 Mini Local Copilot:** Updated `core/config.py` (`model_display_name`, `aura_system_prompt`), in-app Credits modal, and all documentation (`README.md`, `USER_GUIDE.md`, `DEVELOPER.md`, `SECURITY.md`, `CREDITS.md`, `LEGAL.md`) to highlight **Microsoft Phi-4 Mini (4-bit Q4_K_M GGUF)** as the sole supported local EVE Online copilot companion (no custom fine-tuned model released at this time) and graduated the 11-tab feature set out of alpha experimental banners.
- **Refreshed 2026 Offline Market Pricing & Ore Reprocessing (`core/eve_market_data.py`):**
  - Updated Jita 4-4 offline mineral baselines (`Tritanium` through `Morphite`) and recalculated all raw ore prices to match 2026 mineral parity.
  - Added full enhanced null-sec and wormhole ore variants (`Pure/Pristine Jaspet`, `Vivid/Radiant Hemorphite`, `Vitric/Glazed Hedbergite`, `Iridescent/Prismatic Gneiss`, `Onyx/Obsidian Ochre`, `Bright/Gleaming Spodumain`, `Sharp/Crystalline Crokite`, `Triclinic/Monoclinic Bistot`, `Crimson/Prime Arkonor`, `Magma/Vitreous Mercoxit`), PLEX/Skill Injector baselines, and expanded faction price-tier matching (`Domination`, `Thukker`, `Sisters`, `Veles`, `Syndicate`, `Synchronizer`).
- **Expanded Fitting Lab Module Catalog (`core/eve_modules_data.py`):**
  - Added 65 new canonical Dogma modules (604 total): Empire & Pirate Faction tank/propulsion/weapon-upgrade/tackle/cap-warfare modules (`Imperial Navy`, `Federation Navy`, `Caldari Navy`, `Republic Fleet`, `Domination`, `Dark Blood`, `True Sansha`, `Shadow Serpentis`, `Dread Guristas`, `Thukker`, `Veles`), Deadspace A/C/X-Type modules (`Pithum`, `Gist`, `Gistum`, `Corpum`, `Corpus`, `Centus`, `Coreli`, `Corelum`), EDENCOM Vorton Projectors & Tuning Systems, Revenant Deathless Breacher Pod Launchers, and Fractured Skies Empire & Pirate **Synchronizer Rigs**.
- **Platform Focus:** Primary verified beta target is Windows and Steam Proton 11+ (source launch). Standalone installer (`AURA_Setup_v1.0-beta.exe`) is deferred until explicitly built.

### Added — Unified Cross-Platform Linux Support (`linux/`, *Experimental*)

- **Single Shared Codebase:** Unified all 12 platform-sensitive Python modules (`core/paths.py`, `core/config.py`, `entry/app.py`, `bootstrap/`, `hardware/detector.py`, `subsystems/ai/engine.py`, `subsystems/ai/ingestion.py`, `subsystems/combat/service.py`, `subsystems/voip_mumble/runtime.py`, `ui/app_window.py`) behind clean `sys.platform` guards so Windows, Steam Proton, and native Linux run from one `A.U.R.A. Source/` tree.
- **Unified Distro Installer (`linux/install.sh`):** Supports **Debian/Ubuntu**, **Fedora**, **Arch**, and **openSUSE** (*Experimental* until verified on real hardware):
  - Detects immutable/atomic distros (SteamOS, Bazzite, Silverblue/Kinoite, Universal Blue, MicroOS) before `ID_LIKE` fallback and exits with Steam Proton / Distrobox guidance.
  - Installs Qt6 XCB cursor (`libxcb-cursor0` / `xcb-util-cursor`), GPU-specific Vulkan ICDs (`vulkan-radeon`/`vulkan-intel` on Arch, `libvulkan_radeon`/`libvulkan_intel` on openSUSE, `mesa-vulkan-drivers` on Debian/Ubuntu/Fedora), `libopus`, and Tesseract OCR.
  - Handles Python `< 3.12` and `>= 3.14` via `uv venv --python 3.12 --seed` (prompting before installing `uv` if absent).
  - Enforces `llama-cpp-python>=0.3.36` with host CUDA version matching and automatic CMake/C++ source-build fallback; includes optional `--openvino` with live `GPU`/`NPU` driver verification.
  - Prompts (`[Y/n]`) to download Microsoft Phi-4 Mini GGUF (~2.5 GB, `--with-model` / `--no-model`).
- **Launcher, Desktop Entry & Verification:** Added symlink-safe & space-safe `linux/run_aura.sh` (`readlink -f`), clean `linux/aura.desktop`, `linux/verify_backend.py` (real model-load smoke test), shared `A.U.R.A. Source/requirements/requirements-base.txt`, and `.gitattributes` (enforcing LF on `*.sh` and `*.desktop`).
- **Documentation Alignment:** Removed legacy references to the separate Linux repo across docs/templates and documented **[Adaptive-Underworld-Recon-Array](https://github.com/JeffTheNerdDev96/Adaptive-Underworld-Recon-Array)** as the other active supported edition (Rust implementation based on this repo, without AI / without LLM integration).

### Fixed — Pre-Beta Debug Pass

- **Breacher Pod launcher hardpoint bypass (`subsystems/fitting/stats.py`):** Added `"breacher pod launcher"` to `_LAUNCHER_KEYWORDS` so `is_launcher_module()` properly enforces ship launcher hardpoint limits.
- **Vorton Tuning System false turret classification (`subsystems/fitting/stats.py`):** Excluded `"tuning system"` and `"radiation sink"` from `is_turret_module()` so low-slot damage enhancers (`Vorton Tuning System II`, `Veles Entropic Radiation Sink`) are not miscounted as high-slot turret hardpoints.
- **Faction Co-Processor CPU bonus (`core/eve_modules_data.py`):** Added missing `'cpu_bonus_pct': 0.115` to `Dread Guristas Co-Processor` so Dogma resource calculations apply its +11.5% unpenalized CPU output bonus.
- **Deadspace Shield Booster size schema (`core/eve_modules_data.py`):** Normalized `Gist X-Type X-Large Shield Booster` size field to `'Large'` to match canonical SDE slot-size schema (`Small`/`Medium`/`Large`/`Capital`/`None`).
- **Unused import hygiene (`subsystems/intel/monitor.py`):** Removed leftover `import glob` from the earlier `os.scandir` migration so production source passes `tools/audit_imports.py` with zero warnings.

## [v0.7.1-alpha.6] — 2026-10-16

Patch Release — Version Bump to v0.7.1-alpha.6 + Adversarial Correctness Audit (Superseded by v1.0-beta).

### Changed

- Bumped canonical product version from `v0.7.1-alpha.5` to `v0.7.1-alpha.6` in `A.U.R.A. Source/core/version.py` (`VERSION`, `__version__`, `APP_VERSION`).
- Aligned active version references (README, SECURITY, CREDITS, LEGAL, USER_GUIDE, DEVELOPER, requirements README, launcher batch scripts, subsystem/UI docstrings, bug report template, `.gitignore`) and installer naming (`AURA_Setup_v0.7.1-alpha.6.exe`) to `v0.7.1-alpha.6`.
- Marked `v0.7.1-alpha.5` as deprecated/superseded in SECURITY supported-versions table.
- Synchronized version assertions in `test_all_subsystems.py`, `test_codebase_integrity.py`, and `test_tier5_concurrency_stress_hardening.py`.

### Fixed — Adversarial Correctness Audit

- **Multibox location**: Location change detection is tracked per character. A second pilot entering the system the first pilot just entered now updates that pilot's location.
- **Cleared intel expiry**: A system reported clear now ages out of the radar after the normal expiry window instead of staying forever.
- **XMPP direct messages**: Conversations match the exact bare JID. Messages from `jimbob@` no longer appear (or mark unread) in `bob@`'s conversation.
- **EFT empty racks**: An empty rack (all `[Empty ... slot]` lines) keeps its position on import, and the Fitting Lab exports placeholders for empty racks, so later racks are no longer shifted.
- **Anokis No Timer**: A link added with "No Timer" (lifetime not tracked) shows "No Timer" instead of being labeled "Stable". It still never expires or gets cleared. Timed holes still show Stable or EOL.
- **Killmail sections**: Modules such as `Expanded Cargohold II` and `Cargo Scanner II` stay in their rack instead of being read as the cargo header.
- **Killmail EFT**: The reconstructed fit writes placeholders for empty racks, so sending it to the Fitting Lab keeps every rack in place.
- **Anokis home**: Pressing Set Home on a system already in the chain keeps its signatures and links, and re-homing no longer prunes the upstream systems on the next removal.

## [v0.7.1-alpha.5] — 2026-10-16

Patch Release — Mandatory Version Bump to v0.7.1-alpha.5 + Adversarial Error Audit & Edge-Case Hardening (Superseded by v0.7.1-alpha.6).

### Changed

- Bumped canonical product version from `v0.7.1-alpha.4` to `v0.7.1-alpha.5` in `A.U.R.A. Source/core/version.py` (`VERSION`, `__version__`, `APP_VERSION`).
- Aligned all user-facing version references (README, CHANGELOG, SECURITY, CREDITS, LEGAL, USER_GUIDE, DEVELOPER, requirements README, launcher batch scripts, subsystem/tool/UI docstrings, bug report template, `.gitignore`) to `v0.7.1-alpha.5`.
- Updated installer artifact naming to `AURA_Setup_v0.7.1-alpha.5.exe` (derived automatically from canonical version via `INSTALLER_EXE_NAME`).
- Updated `scripts/run.bat` and `bat scripts for install/_bootstrap_venv.bat` to reference `v0.7.1-alpha.5` and `AURA_Setup_v0.7.1-alpha.5.exe`.
- Marked `v0.7.1-alpha.4` as deprecated/superseded in SECURITY supported-versions table.
- Synchronized test assertions in `test_all_subsystems.py` and `test_codebase_integrity.py` to canonical `v0.7.1-alpha.5`.

### Fixed — Adversarial Bug Audit & Edge-Case Remediation

- **Intel hull keywords**: Whole-word matching replaced substring checks so ordinary words (`which`, `please`, `after`, `dreadful`, `superior`, `super quiet`) no longer raise false hull contacts. Real slang (`supers`, `hic`, `frigs`, `interdictor`, `dread`) still classifies.
- **Probe launchers**: Core and Expanded Probe Launchers occupy a high slot only. They do not consume turret or launcher hardpoints. A full high rack rejects another probe launcher with a high-slot limit.
- **Warp Core Stabilizer**: One per hull. A second stabilizer is rejected.
- **Cargo hauler sizing**: Volumes above a freighter recommend Standard Freighter trips. Bowhead's Ship Maintenance Array is not used as general cargo capacity.
- **Anokis link timer**: "No Timer" (`0` hours) stays at zero instead of being coerced to 24 hours. The 2-hour option is labeled End of Life, matching the lifetime state the timer stores.
- **Locale numbers**: `0.500`, `.123`, `0,500`, and `,5` parse as decimals. Grouped thousands such as `1.500` and `1,234` still collapse.

## [v0.7.1-alpha.4] — 2026-10-15

Patch Release — Mandatory Version Bump to v0.7.1-alpha.4 + Adversarial Error Audit & Edge-Case Hardening (Superseded by v0.7.1-alpha.5).

### Changed

- Bumped canonical product version from `v0.7.1-alpha.3` to `v0.7.1-alpha.4` in `A.U.R.A. Source/core/version.py` (`VERSION`, `__version__`, `APP_VERSION`).
- Aligned all user-facing version references (README, CHANGELOG, SECURITY, CREDITS, LEGAL, USER_GUIDE, DEVELOPER, requirements README, launcher batch scripts, subsystem/tool/UI docstrings, bug report template, `.gitignore`) to `v0.7.1-alpha.4`.
- Updated installer artifact naming to `AURA_Setup_v0.7.1-alpha.4.exe` (derived automatically from canonical version via `INSTALLER_EXE_NAME`).
- Updated `scripts/run.bat` and `bat scripts for install/_bootstrap_venv.bat` to reference `v0.7.1-alpha.4` and `AURA_Setup_v0.7.1-alpha.4.exe`.
- Marked `v0.7.1-alpha.3` as deprecated/superseded in SECURITY supported-versions table.
- Synchronized test assertions in `test_all_subsystems.py` and `test_codebase_integrity.py` to canonical `v0.7.1-alpha.4`.
- Integrated `test_audit_fixes_m4_adversarial.py` into the master test runner `tools/run_all_tests.py`.

### Fixed — Adversarial Bug Audit & Edge-Case Remediation

- **Map Subsystem Routing**: Resolved `MapRouter.get_system` crash on integer system IDs and `None` parameters (`AttributeError: 'int' object has no attribute 'isdigit'`), supporting both string names, integer system IDs, string IDs, and safe `None` routing fallbacks.
- **Canonical Module Retrieval & Stopword Filtering**: Corrected `lookup_module` fuzzy fallback where single-letter and short common stopwords (`'a'`, `'in'`, `'or'`, `'to'`, `'at'`, `'the'`) produced false positive module matches and caused `KillmailParser._deduce_slot` to misclassify arbitrary text as High slot modules.
- **Combat Log Parsing & Damage Attribution**: Fixed `CombatLogParser._parse_damage` where `"to You from Hostile Drake [Drake]"` was misclassified as outgoing damage to target `"You from Hostile Drake"`. Extracted `attacker_ship` from alternative `"damage from"` combat lines.
- **Ship Destruction Event Extraction**: Corrected possessive regex in `_parse_destruction` where `"was"` was improperly captured as part of the ship name (e.g. `"Huginn was"` instead of `"Huginn"`). Added support for self-destruction messages omitting `"was"`.
- **Combat Rolling Window DPS & Jitter Tolerance**: Replaced short-circuit `break` statements with `continue` in `CombatSubsystem._calc_window_dps` and `_calc_damage_profile` to ensure volleys arriving with minor timestamp jitter or multi-client interleaving are not dropped from rolling DPS windows.
- **Intel Chat Log Bracket Parsing**: Fixed `IntelParser.parse_single_line` to distinguish true bracketed timestamps containing digits and time delimiters from bracketed channel or solar system message prefixes (e.g. `"[Jita] +5 reds"`), preventing system names from being swallowed.
- **Cargo & Loot Valuation Volumes**: Updated `CargoValuationParser._estimate_volume` to accurately size refined minerals (0.01 m3/unit), raw ores (0.1 to 40.0 m3/unit), and ships via `lookup_ship` hull classes rather than defaulting to 5.0 m3/unit, preventing inappropriate freighter recommendations for mineral hauls.
- **Survey Scanner Locale & Number Parsing**: Enhanced `SurveyScannerParser` to handle space-separated and non-breaking space (`\u00a0` / `\u202f`) thousand separators in rock units, volumes, and distances.
- **Item & Price Reference Index**: Added `MINERAL_PRICES` to `UtilitiesTabWidget._populate_ref_table` so searching for minerals (Tritanium, Isogen, etc.) returns refined mineral market baselines.
- **External Fit Export UI Connection**: Connected Killmail Importer's "Send to Fitting Subsystem" action by adding `load_eft_string` and `fit_text` property compatibility to `FittingLabWidget`.

## [v0.7.1-alpha.3] — 2026-10-15

Patch Release — Mandatory Version Bump to v0.7.1-alpha.3 + Adversarial Audit & Optimization Verification (Superseded by v0.7.1-alpha.4).

### Changed

- Bumped canonical product version from `v0.7.1-alpha.2` to `v0.7.1-alpha.3` in `A.U.R.A. Source/core/version.py` (`VERSION`, `__version__`, `APP_VERSION`).
- Aligned all user-facing version references (README, CHANGELOG, SECURITY, CREDITS, LEGAL, USER_GUIDE, DEVELOPER, requirements README, launcher batch scripts, subsystem/tool/UI docstrings, bug report template, `build_temp` version stamps) to `v0.7.1-alpha.3`.
- Updated installer artifact naming to `AURA_Setup_v0.7.1-alpha.3.exe` (derived automatically from canonical version via `INSTALLER_EXE_NAME`).
- Updated `scripts/run.bat` and `bat scripts for install/_bootstrap_venv.bat` to reference `v0.7.1-alpha.3` and `AURA_Setup_v0.7.1-alpha.3.exe`.
- Marked `v0.7.1-alpha.2` as deprecated/superseded in SECURITY supported-versions table.
- Synchronized test assertions in `test_all_subsystems.py` and `test_codebase_integrity.py` to canonical `v0.7.1-alpha.3`.

### Fixed & Optimized — Whole-Codebase Adversarial Bug Audit & Algorithmic Performance

- **Parsing & Stream Synchronization**: Resolved UTF-16 incremental byte decoding, BOM handling, odd-byte alignment phase desynchronization, line buffering on partial reads, local chat monitor starvation, channel name underscore preservation, negative channel ID absolute normalization, session notice speaker guards, and 21 multi-word solar systems resolution.
- **Combat & Data Integrity**: Resolved combat log UTF-16 stream parsing, pilot/weapon hyphen splitting, outgoing EWAR role attribution, multi-word mining ore volume calculations, exact module dictionary lookup guarding against whitespace queries, enhanced compressed ore reprocessing yields, and cached killmail module queries.
- **UI & Lifecycle**: Fixed asynchronous worker timer teardown order in `lifecycle.py` during application shutdown, restored `VOIPTabWidget` in `ui/tabs/__init__.__all__`, and corrected module import path in `tools/benchmark_performance.py`.
- **Performance Optimizations**: Validated symmetric map force layout optimization (2.26x speedup), directory scanning with `os.scandir` + bounded heap, precompiled regex patterns with fast cache lookups, D-Scan LRU caching (45x-52x hit speedup), and Dogma stacking precomputation.
- **Opaque-Box E2E Testing**: Integrated and verified comprehensive opaque-box E2E test suite (Tiers 1-4, 91 tests) alongside 6 master subsystem and regression test suites with 100% pass rate.

## [v0.7.1-alpha.2] — 2026-10-15

Patch Release — Audit Fixes Implemented + Version Alignment to v0.7.1-alpha.2 (Superseded by v0.7.1-alpha.3).

### Changed

- Bumped canonical product version from `v0.7.1-alpha.1` to `v0.7.1-alpha.2` in `A.U.R.A. Source/core/version.py` (`VERSION`, `__version__`, `APP_VERSION`).
- Aligned all user-facing version references (README, CHANGELOG, SECURITY, CREDITS, LEGAL, USER_GUIDE, DEVELOPER, requirements README, subsystem/tool/UI docstrings, bug report template, `build_temp` version stamps) to `v0.7.1-alpha.2`.
- Updated installer artifact naming to `AURA_Setup_v0.7.1-alpha.2.exe` (derived automatically from canonical version via `INSTALLER_EXE_NAME`).
- Marked `v0.7.1-alpha.1` as deprecated/superseded in SECURITY supported-versions table.

### Fixed — Whole-Codebase Audit Remediation Implemented (14 defects + 5 optimizations, from `A.U.R.A. Source/tools/Reports/AURA_Whole_Codebase_Audit_Report.md`)

- Intel/location/threat fixes live: negative Channel ID (`-30000142`), member-list fusion (~400 ms), `EVE System` speaker guard, 21 multi-word systems via n-grams.
- Combat/utility parsing fixes live: hyphenated pilot splits, EWAR directionality, enhanced ore volumes, UTF-16 phase sync.
- Data integrity fixes live: exact-variant module dict (539 deterministic), per-variant reprocessing yields, coalition-name mappings.
- UI lifecycle fixes live: canonical `IntelTab` routing, worker-before-window teardown, `reset_event_bus()` hermetic tests.
- Performance optimizations live: map layout 2.26x, chatlog enum 1.20x, intel regex 13,481 l/s, D-Scan LRU 45x hits, dogma 1.45x.
- Verified: 95 tests pass, 33 `AURA-ERR` codes zero-collision, SDE 100% valid, `APPROVED FOR PRODUCTION RELEASE` carried forward.

## [v0.7.1-alpha.1] — 2026-10-15

Active release (Patch Release — Product Version Alignment + Whole-Codebase Adversarial Audit Remediation).


- Bumped canonical product version from `v0.7.0-alpha.1` to `v0.7.1-alpha.1` in `A.U.R.A. Source/core/version.py` (`VERSION`, `__version__`, `APP_VERSION`).
- Aligned all user-facing version references (README, CHANGELOG, SECURITY, CREDITS, LEGAL, USER_GUIDE, DEVELOPER, requirements README, subsystem/tool/UI docstrings, bug report template, `build_temp` version stamps) to `v0.7.1-alpha.1`.
- Updated installer artifact naming to `AURA_Setup_v0.7.1-alpha.1.exe` (derived automatically from canonical version via `INSTALLER_EXE_NAME`).
- Marked `v0.7.0-alpha.1` as deprecated/superseded in SECURITY supported-versions table.

### Fixed — Intel, Location & Threat Classification (4 defects, `subsystems/intel/`)

- **BUG-INTEL-01 (Critical) — Negative Channel ID rejection:** rejected `Channel ID: -30000142` (Jita). Fixed with `r"Channel\s*ID:\s*(-?\d+)"` + abs normalization. Instant location lock on entry.
- **BUG-INTEL-02 (High) — Member-list blind spot:** `Channel changed to {system}` lines never updated location. Fused member-list matching with `_extract_location`; gate-jump latency cut ~400 ms.
- **BUG-INTEL-03 (High) — False hostile alarms:** `EVE System` session notices scored MEDIUM. Speaker-guard denylist added; false positives eliminated.
- **BUG-INTEL-04 (Medium) — Multi-word system gaps:** 21 canonical systems (`New Caldari`, `Old Man Star`) missed. N-gram + dynamic stargate-graph resolver (`intel/parser.py:38-72, 181-196`); full New Eden coverage.

### Fixed — Combat / Utility Parsing (4 defects, `subsystems/combat/`, `subsystems/utilities/`)

- **BUG-PARSER-01 (High) — Hyphenated pilot/weapon splits:** `str.split("-")` corrupted `Jean-Luc [Drake] - X-Large Ancillary Shield Booster`. Now `re.split(r"\s+-\s+", remainder)`; 13,481 lines/sec with correct attribution.
- **BUG-PARSER-02 (Medium) — EWAR directionality inversion:** roles dropped on `34,887 to [Jean-Luc]`. Full pilot field preserved, directionality disambiguated in `combat/service.py`; outgoing EWAR no longer logged as hostile.
- **BUG-PARSER-03 (High) — Multi-word / enhanced ore volumes:** `Dark/Onyx/Obsidian Ochre` fell back to generic volume (80x errors). Sub-variant dicts + longest-prefix matching; exact m3 math.
- **BUG-PARSER-04 (Medium) — Stream phase desync:** UTF-16 odd-byte seeks broke all subsequent reads. Even-offset clamping, even-length slicing, trailing-byte drop, position-0 rollback (`intel/monitor.py`, `combat/service.py`); permanent phase sync.

### Fixed — Data Integrity (3 defects, `core/`, `subsystems/`)

- **BUG-DATA-01 (High) — Base-name collisions:** `Small Pulse Laser II` vs `Small Pulse Laser` shared key; `"   "` matched a module. Exact-variant dict + whitespace guard in `core/eve_modules_data.py`; 539 modules deterministic.
- **BUG-DATA-02 (Medium) — Reprocessing fallback:** enhanced compressed ores fell back to base yields. Per-variant classes + longest-prefix matching; matches in-game yields.
- **BUG-DATA-03 (Low) — Sov/alliance inversion:** coalition-name mappings in `core/eve_data.py`; intel standing evaluation corrected.

### Fixed — UI Lifecycle (3 defects, `ui/`, `core/`)

- **BUG-UI-01 (Medium) — Stale Intel shim:** refactor-era `IntelRadarTab` shadowed canonical `IntelTab`. Mapping chain rerouted; single source of truth.
- **BUG-UI-02 (Medium) — Unsafe destruction order:** window destroyed before scheduler stopped (QThread strand risk). Worker-before-window teardown (`ui/app_window.py:398-469`); clean exit verified.
- **BUG-UI-03 (High) — EventBus cross-test contamination:** singleton leaked handlers across suites. `reset_event_bus()` in every test setup; hermetic suites, zero bleed-through.

### Optimized — Algorithmic Performance (5 optimizations, `tools/benchmark_optimizations.py`, 50–4,000 iters)

- **OPT-PERF-01 — Map layout (`ui/tabs/map_tab.py:91-170`):** flat float arrays + Newton third-law halving + 100→40 iters. **2,936.35 ms → 1,300.37 ms (2.26x, −55.7%)**; UI freeze eliminated.
- **OPT-PERF-02 — Chatlog enumeration (`intel/monitor.py:325-331`):** glob+sort-all → scandir + bounded 4-heap. **8.63 ms → 7.18 ms @4,000 files (1.20x)**.
- **OPT-PERF-03 — Intel regex (`intel/parser.py:1-72`):** 11 precompiled patterns + cache fast path. **13,481 lines/sec (+8.1%)**, 63 intel tests clean.
- **OPT-PERF-04 — D-Scan LRU (`dscan/parser.py:92-138`):** OrderedDict LRU-1000. **Hit 0.89 µs vs miss 40–47 µs (45–52x)**.
- **OPT-PERF-05 — Dogma stacking (`fitting/dogma.py:28-42`):** dict precompute + hoisted formula. **2.43 µs → 1.67 µs/module (1.45x)**.

### Verified — Regression & Integrity (zero regressions)

- **95 tests pass:** 29-test `test_codebase_integrity.py` + 66 standalone tests (feed_filter 6, fitting_dogma 30, fleet_comp_parse 11, map_intel_expiration 6, collateral).
- **Diagnostics:** 33 unique `AURA-ERR-xxxx` codes, 10 series, zero collisions.
- **SDE:** 8,490 systems, 13,978 stargates, 339 ships, 539 modules, 19 statics — 100% valid.
- **Ledger (14 files):** `intel/parser.py`, `intel/monitor.py`, `intel/service.py`, `combat/parser.py`, `combat/service.py`, `utilities/mining_parser.py`, `utilities/reprocessing.py`, `core/eve_modules_data.py`, `core/eve_data.py`, `ui/tabs/__init__.py`, `ui/app_window.py`, `ui/tabs/map_tab.py`, `dscan/parser.py`, `fitting/dogma.py` + harnesses + `benchmark_optimizations.py`.
- **Certification carried forward:** APPROVED FOR PRODUCTION RELEASE — offline OPSEC intact, crash-free startup, local Phi-4 GGUF intact, TLS 1.2+ intact.

### Resolved — Audit Phase 8 Recommendations (§8.1.1, §8.1.2, §8.1.3)

- **CLEAN-CODE-01 — PEP 585 & import hygiene (§8.1.1; `tools/audit_imports.py`):** Pruned all 80 unreferenced `typing` constructs and dead module imports across 25 files (`core/`, `subsystems/`, `ui/tabs/`, `tools/`). `tools/audit_imports.py` now reports 100% clean (0 warnings).
- **OPT-PERF-06 — Combat timestamp integer slicing (§8.1.2; `subsystems/combat/parser.py`):** Accelerated `CombatLogParser._parse_timestamp` hot path via direct integer slicing on `YYYY.MM.DD HH:MM:SS` strings with resilient fallback. Measured **~3.4x speedup (>714,000 parses/sec)** with zero timestamp precision drift.
- **FEAT-CFG-01 — Multibox scaling limit (§8.1.3; `core/config.py`, `subsystems/combat/service.py`, `subsystems/intel/monitor.py`, `ui/app_window.py`):** Exposed `max_multibox_clients` in `AppConfig` (default: 4), added an interactive **Multibox Clients** spinbox (`1` to `32`) in the **Radar Options** dialog under Log Directory & Monitored Channels, and wired dynamically into `CombatSubsystem._tail_worker` and `LiveChatMonitor._get_active_log_files` with real-time UI synchronization, enabling 5+ multibox client environments without log starvation.

### Known Issues & Follow-ups

- Dev-tooling notes (pre-audit survey, `.agents/` — not in final audit): `tools/benchmark_performance.py:201` `("version","version")` tuple → `ModuleNotFoundError` at line 216 (fixed form is `core.version`); cold import ~5.8 s (numpy+PyQt6); scope-drift warnings from stray `.agents/*.py` helpers; `sys.path.insert` bootstraps are the intended pattern per `build_installer.py` comments — no importlib migration needed; no screenshot regression coverage yet.


