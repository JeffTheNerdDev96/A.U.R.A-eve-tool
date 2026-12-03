# Adaptive Underworld Recon Array (A.U.R.A.) — v1.0-beta — User Guide

**Adaptive Underworld Recon Array (A.U.R.A.)**  
*v1.0-beta*  
*Angel Cartel Cybernetics Division — by JeffTheNerdDev96*

Not affiliated with or endorsed by CCP Games / Fenris Creations. EVE Online is a trademark of CCP / Fenris Creations.

---

## 1. Overview

A.U.R.A. is an **offline-first, cross-platform companion** for EVE Online supporting Windows, **Steam Proton 11+**, and native Linux *(Experimental — Debian/Ubuntu, Fedora, Arch, openSUSE via `linux/install.sh`)*. (For a Rust version based on this repo **without AI and without LLM integration**, see [Adaptive-Underworld-Recon-Array](https://github.com/JeffTheNerdDev96/Adaptive-Underworld-Recon-Array).) Operating with **100% No-ESI architecture**, it tails local **Chatlogs** and **Gamelogs** on disk, parses clipboard **pastes** (intel, D-scan, fleet rosters, EFT, probe scanner, survey scans, cargo/loot, killmails), renders **stargate bubble graphs** from a bundled map snapshot, provides **wormhole chain topology and signature tracking**, integrates **Alliance XMPP tactical communications** and **Mumble VOIP**, and provides onboard tactical copilot reasoning via a local **Microsoft Phi-4 Mini 4-bit GGUF** (`llama.cpp`). There is no cloud telemetry at runtime.

### What it is

- An unofficial, offline-first tactical helper while you fly New Eden.
- Designed with local architecture: **A.U.R.A. operates 100% without ESI** and can be used as an offline-only app without internet access.
- Eleven tabs arranged in operational sequence:
  1. **Live Intel Radar** — Log tailer, threat classification, and proximity hop rings
  2. **Combat & Threat HUD** — Real-time rolling 10s/30s/60s DPS, 4-tier damage profiles, active EWAR/tackle alerts, and live event feed
  3. **D-Scan** — Dedicated Directional Scan analyzer with class grouping and snapshot diffing
  4. **Composition** — Friendly fleet vs hostile D-scan matchup analysis
  5. **Map** — Stargate bubble graph around your current solar system
  6. **Anokis** — Anoikis J-space chain mapping, statics resolution, environmental weather multipliers, and cosmic signature tracker
  7. **Utilities** — Cargo appraisal, ore reprocessing, survey scanning/mining ledger, killmail EFT conversion, and PI schematics
  8. **Fitting** — Fitting Lab, EFT import/export, and full Dogma engine (drones, implants, boosters, weather)
  9. **XMPP** — Alliance broadcast ping stream and MUC channel listener (ephemeral session)
  10. **VOIP** — Built-in Mumble voice client with channel tree, push-to-talk, and channel text (ephemeral session)
  11. **A.U.R.A. Chat** — Local GGUF neural core for tactical briefings and OCR ingestion
- Background log monitoring continues seamlessly regardless of which tab is active.

### What it is not

- Not a CCP / Fenris Creations product, overlay, or in-client injection tool.
- No ESI / SSO login, no reading of game memory (RAM), and no packet interception.
- No live zKill, DOTLAN, or market server queries.
- Not a market trader, not a bot, and contains zero automation/macro harnesses.
- XMPP and Mumble VOIP credentials exist **in-memory for the active session only**. To preserve operational security, A.U.R.A. **never saves XMPP passwords, JIDs, or Mumble server passwords to disk**.

---

## 2. Window Chrome & Controls

- **Top Bar:** Current system (with security status & region once known), piloted hull grounding, context memory allocation, **Purge** action, live hardware status badge (Online / Standby), and **Credits**.
- **Tab Strip:** `Live Intel Radar` → `Combat & Threat HUD` → `D-Scan` → `Composition` → `Map` → `Anokis` → `Utilities` → `Fitting` → `XMPP` → `VOIP` → `A.U.R.A. Chat`.
- **Footer:** Angel Cartel brand mark, author attribution, GitHub repository link, and issue reporting.
- **System Tray:** Minimize-to-tray capability with optional Windows threat notifications.

**Purge:** Instantly halts neural token generation, unloads the local GGUF model from VRAM/RAM, purges conversation history, wipes attachments, and clears ephemeral session memory.

**Inactivity Standby:** After **5 minutes** of inactivity (no user input and no active generation), the local model automatically unloads to free GPU/CPU resources. The next prompt re-arms the core on demand. *(Known Issue: inactivity standby currently also clears chat history and the chat display; this will be resolved at a later date.)*

---

## 3. Live Intel Radar

![Live Intel Radar](docs/assets/live-intel-radar-v0.5.0-alpha.1.png "Live Intel Radar & Hop Proximity Rings")

Tails local EVE log files, classifies incoming intel lines with heuristic regex patterns, and displays cards ranked by hop distance from your current system.

### Capabilities & Controls

- **Auto-Discovery:** Automatically locates EVE Chatlogs (`Documents\EVE\logs\Chatlogs`, OneDrive, Saved Games, Steam Proton prefixes) and sibling Gamelogs.
- **Active System Tracking:** Monitors `Local` chat logs and `Gamelogs` for system transitions (`Connecting to …`, `Jumping from X to Y`, `local changed to …`).
- **Radar Options:** Opens the options dialog for log folder, channel filters, character tracker, hop radius, Windows alerts, hide-clears, and auto-respond. There is no separate Settings window — chatlog folder selection lives here (**Browse Folder**).
- **Character Tracker:** Choose which logged-in character's Local / Gamelog stream drives your current-system location.
- **Channel Filters:** Filter log streams by Intel Channels, Custom Keywords, All Channels, Alliance Only, Corp Only, or Local Only.
- **Proximity Alerts:** Configurable hop radius (**0–20 jumps**, default **5**), shared dynamically with the Stargate Map bubble. **Show in-range only** hides cards outside that radius.
- **Windows Threat Alerts:** Desktop toast notifications for MEDIUM, HIGH, or CRITICAL hostiles entering your defined jump radius (~20s debounce).
- **Feed Filters:** Filter cards by All Activity, Exclude Clears, Medium+, High+, or Critical, plus **Hide System Clear (CLR)**.
- **Automated Response:** Optional **Auto-Respond to Critical Threats** triggers immediate tactical AI briefings for hostile cynos, bubbles, or capital drops.
- **Clear Feed / Test Threat Ping:** Wipe the visible card stack, or inject a synthetic ping to verify alerts and toast plumbing.

---

## 4. D-Scan

![Directional Scan Analyzer](docs/assets/dscan-tool-v0.5.0-alpha.1.png "Hostile Directional Scan (D-Scan) Analysis")

Dedicated Directional Scan analyzer (`subsystems/dscan`). Paste from the in-game D-Scan window; the tab groups ships by class with itemized vessel quantities.

- **Paste Clipboard / Clear:** Pull the current clipboard, or wipe the input and breakdown table.
- **Analyze D-Scan:** Parses the paste (also runs automatically when text is present). Output columns: Ship Class / Category, Count, Vessel Breakdown (`Class : Count : Specific Ships xQty`), Threat Classification.
- **Copy Breakdown:** Copies the grouped summary to the clipboard.
- **Ask A.U.R.A.:** Hands the current breakdown to A.U.R.A. Chat for a combat briefing.
- Chat input on the Chat tab also auto-detects D-Scan vs EFT pastes.

---

## 5. Composition

![Fleet Composition Tool](docs/assets/comp-tool-v0.5.0-alpha.1.png "Friendly Fleet Composition & Matchup Breakdown")

Dual-pane fleet analysis comparing your friendly fleet composition against a hostile Directional Scan (D-Scan) snapshot.

- **Six-Role Classification:** Evaluates fleet rosters across **Logistics**, **Interdictors/Tackle**, **Strategic Cruisers**, **Mainline DPS**, **T2 Recons / EAS**, and **Covert Ops**.
- **Matchup Assessment:** Instant local heuristic evaluation of alpha strike risks, rep sustainability, and electronic warfare vulnerabilities (no LLM required).
- **Ask A.U.R.A.:** One-click button to dispatch the matchup comparison to A.U.R.A. Chat for a deep tactical doctrine breakdown.

---

## 6. Map

![Interactive Stargate Map](docs/assets/map-tool-v0.5.0-alpha.1.png "Interactive Stargate Bubble Map & BFS Routing")

Interactive stargate neighborhood bubble centered on your current solar system.

- **Search / Go / Fit view:** Jump the graph to a named system and re-fit the viewport to the visible neighborhood (capped at 250 nodes).
- **BFS Pathfinding:** Built-in breadth-first routing engine utilizing bundled offline graph data (`data/eve_map.json`). **Plot Route** from Origin to Destination; **Clear** resets the path.
- **Avoidance Routing:** Add dangerous systems to the **Avoid** list to calculate detour routes around camped choke points.
- **Intel Rings:** Hostile intel reports illuminate systems on the map with color-coded threat rings (Red: Critical, Orange: High, Yellow: Medium, Cyan: Info, Green: Clear). Map overlays prune after about 10 minutes.
- **Security Coloring:** High, low, and nullsec nodes use distinct security-status colors; the legend also marks current location, destination, plotted route, and intel backdrop.

---

## 7. Anokis (Wormhole Chain & Signature Tracker)

![Anokis Wormhole Chain & Signature Tracker](docs/assets/wh-tool-v0.5.0-alpha.1.png "Anokis Wormhole Chain Topology & Cosmic Signature Manager")

Dedicated tactical management tab for Anoikis J-space exploration, chain mapping, and cosmic signature tracking.

### Chain Topology Management

- **Home System Configuration:** Set your home J-space system (e.g. `J105382`) with wormhole class classification (**C1–C6, Thera, Pochven, High/Low/Null**) and environmental effects (**Wolf-Rayet, Pulsar, Magnetar, Cataclysmic Variable, Red Giant, Black Hole**).
- **Add / Remove Link:** Link child systems with connection codes (e.g. `K162`, `D845`, `N432`, `Z988`), mass stage (**Fresh / Stage 1 >50%**, **Destab / Stage 2 10%–50%**, **Critical <10%**, **Verge of Collapse**), and lifetime decay (**Stable**, **End of Life <4h**, **Critical**). Remaining-time countdowns display when an expiry is known (e.g. `Stable (12h 04m)`, `EOL (3h 12m)`, `EXPIRED`).
- **Clear Expired:** Prune dead holes whose lifetime has elapsed.
- **Reset Chain:** Wipe the entire topology and start over.
- **Visual Node Tree:** Hierarchical explorer showing depth, leading hole type, and connection decay status.

### Cosmic Signature Manager

- **Signature Table:** Real-time tracking of active signatures in the selected system: Sig ID (`ABC-123`), Group (Wormhole, Relic, Data, Gas, Combat), Name, Signal Strength (%), and Timestamp.
- **Probe Scanner Ingestion:** Copy rows directly from the in-game Probe Scanner (`Ctrl+A` → `Ctrl+C`) and click **Ingest Probe Paste** to automatically extract signature IDs, groups, and scan percentages.
- **Ask A.U.R.A. WH Brief:** Request an instant local neural briefing summarizing chain hazards, hole stability, and site recommendations.

---

## 8. Fitting (Fitting Lab)

![Fitting Lab](docs/assets/fitting-tool-v0.5.0-alpha.1.png "Visual In-Game Fitting Lab & Dogma Attribute Engine")

Full-featured in-game style fitting client and tactical combat doctrine evaluator (`subsystems/fitting`). Powered by a full Fenris Creations / CCP game data EVE Online Dogma calculation engine (`subsystems/fitting/engine.py`) backed directly by the official CCP Static Data Export (`data/eve_dogma.sqlite`) covering all 428+ published ship hulls, 4,065+ modules/rigs/subsystems, 1,017+ charges/ammunition/scripts, 154 drones, 1,308 implants/boosters, and 513 skills.

### Dogma Engine & Calculation Accuracy

- **Full CCP SDE Modifier Graph**: Evaluates exact EVE Dogma effects (`ItemModifier`, `LocationModifier`, `LocationGroupModifier`, `LocationRequiredSkillModifier`, `OwnerRequiredSkillModifier`, and module↔charge `otherID` links) in canonical EVE operator precedence (`PreAssign` → `PreMul` → `PreDiv` → `ModAdd` → `ModSub` → `PostMul` → `PostDiv` → `PostPercent` → `PostAssign`).
- **True Stacking Penalties**: Implements canonical EVE stacking penalty curves \(S(n) = \exp(-(n-1)^2 / 7.1289)\) with separate positive/negative chains, applied strictly to non-stackable attributes (`stackable == 0`) from module/rig/charge/subsystem sources, with exact unpenalized exemptions for skills, ship bonuses, implants, `Damage Control`, `Assault Damage Control`, and `Reactive Armor Hardener`.
- **Skill Profiles**: Supports **All V** (default), **All IV**, and **All 0** character skill profiles across all 513 EVE skills.
- **Offense, Tank & EHP**: Computes exact Turret, Missile, and Drone DPS & Volley (with loaded charges/ammo and ship/skill/damage-mod bonuses), Active Shield/Armor Repair and Passive Shield Regen (EHP/s), and Omni + Lowest-Resistance EHP across Shield, Armor, and Hull.
- **Event-Driven Capacitor Simulation**: Uses closed-form EVE capacitor recharge dynamics between discrete module activation cycles (including Cap Booster injections) for exact stability, equilibrium percentage, and depletion countdowns.

### In-Game Style UI & Telemetry

- **4-Damage-Type Resistance Matrix**: Real-time breakdown of EM, Thermal, Kinetic, and Explosive resistances across Shield, Armor, and Structure. Resistances are color-coded to immediately identify defensive damage holes.
- **Live Capacitor Dynamics Banner**:
  - **Peak Recharge Rate**: Maximum recharge rate (\(2.5 \times C / \tau\)) in GJ/s.
  - **Active Drain**: Continuous capacitor draw from all active combat modules in GJ/s.
  - **Stability & Equilibrium**: Identifies whether the fit is cap-stable and calculates steady-state equilibrium capacity percentage (\(u^2 - u + k = 0\)).
  - **Depletion Countdown**: For non-stable fits, numerically integrates discharge from 100% capacitor capacity under full combat load to display exact time until depletion (`Depletes in MM:SS`).
- **Mobility & Flight Metrics**: Displays total ship mass (including armor plate mass penalties), stacking-penalized agility/inertia, 75% align time in seconds, maximum sub-warp velocity (cold and propulsion-active), and hyperspatial warp speed (AU/s).
- **Exact Resource Bars**: Live meters for CPU (tf), Powergrid (MW), Calibration (points), and Drone Bandwidth with overload warnings.
- **Module Browser & Racks**: Filter modules by High, Mid, Low, Rig, and Subsystem racks. Tooltips display exact CPU, Powergrid, activation cost, duration, and resonance attributes.

### Expanded Ship & Module Catalog

- **Latest New Eden Vessels**: Includes the October 2026 Crimson Harvest **Akoman** (Blood Raiders Attack Battlecruiser with large turret fitting bonuses, nosferatu drain/range boosts, and webifier range bonuses) and the Equinox Upwell logistics/freight lineup (**Squall**, **Deluge**, **Torrent**, **Avalanche**).
- **Full T1 & T2 Modules**: Comprehensive coverage of Multispectrum Energized Membranes, Multispectrum Shield Hardeners, Steel Plates, Shield Extenders, Armor Repairers, Shield Boosters, 1MN/5MN/50MN/500MN Propulsion drives, Tackle/EWAR, Weapon Systems, Damage Enhancers, and Rigs.
- **EFT Ingestion & Export**: Import or paste standard EFT blocks (`[Hull, Fit Name]`). Single-click **Export** copies formatted EFT text to the clipboard.
- **Role Evaluation**: Submit fits via **Ask A.U.R.A.** for tactical review against combat roles (Solo PvP, Small Gang, Nano Kiting, Abyssal Deadspace, Fleet Anchor, WH Combat).

---

## 9. XMPP (Alliance Tactical Messaging & Fleet Pings)

![Alliance XMPP Tactical Messaging](docs/assets/xmpp-tool-v0.5.0-alpha.1.png "Alliance XMPP Tactical Messaging & Fleet Broadcast Pings")

Dedicated out-of-game tactical communications tab (`subsystems/xmpp_chat`) for monitoring alliance broadcast channels, fleet pings, roster DMs, and coalition operations.

### Ephemeral Security Architecture

> [!IMPORTANT]
> **Zero Disk Credential Persistence**:
> For operational security (OpSec), **XMPP logins and passwords are NEVER saved to disk, configuration files, or the OS registry**. Authentication credentials exist strictly in volatile memory for the active session and are wiped immediately upon disconnect, purge, or application exit.

### Connecting to Alliance XMPP Servers

1. Enter your pilot JID (e.g. `pilot@goonfleet.com` or `user@xmpp.pandemic-horde.org`) and alliance password.
2. **Host Override:** Many New Eden alliance domains do not configure standard DNS SRV records. If your alliance uses a dedicated relay host (e.g. `xmpp.domain.com`), enter it in the **Host** field.
3. **Port & TLS:** Standard STARTTLS runs on port `5222`; Direct TLS runs on port `5223`. Enable **Allow Self-Signed TLS** if your alliance infrastructure utilizes internal private CA certificates.
4. Click **Connect** to initialize the secure XMPP Client session.

### Multi-User Chat, Directory, DMs & Broadcast Alert Stream

- **Room Navigation:** Browse joined MUC rooms and broadcast channels (e.g. `#broadcasts`, `#fleets`, `#op-chat`) in the left sidebar.
- **Server Room Directory:** Discover published MUC rooms on the connected host (**Refresh Directory**).
- **Roster DMs:** Direct chats with roster contacts; in-app `opendm:` links open a DM pane without leaving A.U.R.A.
- **Alliance Fleet Pings:** Broadcast messages are automatically highlighted with glowing urgency borders:
  - CTA / Max Numbers: High-priority red callout
  - StratOp / Objective: Orange strategic operation alert
  - Fleet Formup: Cyan formup notification
- **Extracted Tactical Telemetry:** Broadcast bots are parsed for FC names, staging locations, and doctrine ships.
- **Ask A.U.R.A. Handover:** Click **Ask A.U.R.A.** on any incoming fleet ping (or follow an `ask_aura:` link) to analyze required doctrine fits and target routing in A.U.R.A. Chat. External link clicks are restricted to `http` / `https`.

---

## 10. VOIP (Alliance Voice Comms)

Built-in Mumble voice client (`subsystems/voip_mumble`) for alliance fleet comms — connect to your alliance's Mumble server, join voice channels, and coordinate with hold-to-talk voice from inside A.U.R.A.

### Ephemeral Security Architecture

> [!IMPORTANT]
> **Zero Disk Credential Persistence**: Like XMPP, Mumble server passwords exist strictly in volatile memory for the active session and are wiped immediately upon disconnect, purge, or application exit. They are **never saved to disk, configuration files, or the OS registry**.

### Connecting to an Alliance Mumble Server

1. Enter the Mumble server **Host** (e.g. `mumble.alliance.net`), **Port** (default `64738`), and your pilot name.
2. Enter the server password if your alliance requires one; it is wiped from the field immediately after the connection attempt.
3. Optionally set a channel path (e.g. `Fleet 1`) for automatic join once the session establishes.
4. Enable **Allow Self-Signed TLS** only if your alliance server uses an internal/private CA certificate — this is an explicit per-session opt-in.
5. Click **Connect**. The status badge tracks Connecting → Authenticating → Connected.

### Voice Controls

- **Push-to-Talk:** Hold **Hold to Talk** to transmit. With voice-activation mode enabled in settings, the transmit gate stays open and the button is disabled.
- **Mute / Deafen:** Server-synced self-mute and self-deafen. Muting stops the local microphone pump; deafening silences both directions.
- **Mic / Spk Sliders:** Live capture and playback gain, mirrored into in-memory settings only.
- **Device Selection:** Pick microphone and speaker devices from the dropdowns; **Refresh** rescans devices. A live session restarts audio automatically when you switch devices.
- **Level Meters:** The blocks next to each slider show live input/output levels.

### Channels, Text & Ask A.U.R.A.

- **Channel Tree:** Double-click a channel to join, or select one and click **Join**. Pilots appear under their channel with speaking and mute indicators.
- **Channel Text:** Select a channel to view its text stream; compose messages in the bottom bar (Enter to send).
- **Ask A.U.R.A.:** Sends the recent channel transcript to A.U.R.A. Chat for a tactical summary.
- **Demo Msg:** Injects a synthetic channel message so you can exercise the stream without a live fleet.

### Voice Codec Runtime

Mumble VOIP connections require the native Opus codec library: place `opus.dll` in `A.U.R.A. Source/voip_runtime/` on Windows, or install your distro's `libopus` package (handled automatically by `./linux/install.sh` on Linux). If the Opus library is missing, the VOIP tab shows a notice and Mumble connections will not initialize until it is provided.

---

## 11. A.U.R.A. Chat (Microsoft Phi-4 Mini Local Copilot)

![A.U.R.A. Chat Neural Core](docs/assets/chat-tool-v0.5.0-alpha.1.png "A.U.R.A. Chat Local Neural Assistant & OCR Console")

Local EVE Online tactical copilot companion powered by **Microsoft Phi-4 Mini (4-bit Q4_K_M GGUF)** running locally via `llama.cpp`. No custom fine-tuned model is distributed for `v1.0-beta`; Microsoft Phi-4 Mini is prompted specifically as an offline New Eden copilot grounded in local SDE dossiers and live session telemetry.

- **Onboard Reasoning:** Ask questions about New Eden ship mechanics, damage types, module interactions, and combat tactics.
- **Live Telemetry Snapshot:** Each prompt can include current system, active fit header, Anokis chain summary, and top radar threats so briefings stay grounded in the session.
- **Document & Image Ingestion:** Attach killmail screenshots, battle briefs, or EFT files (`PNG`, `JPG`, `PDF`, `DOCX`, `TXT`, `CSV`; 8 MB cap).
- **Windows Media OCR:** Hardware-accelerated local optical character recognition extracts text from attached screenshots without cloud API calls.
- **Stop Generation:** Interrupt an in-flight token stream immediately. **Purge** also stops generation and unloads the model.

---

## 12. Hardware Profiles & Installation

A.U.R.A. utilizes hardware-specific install scripts located in `A.U.R.A. Source/bat scripts for install/`:

| Script | Target Hardware Architecture |
|---|---|
| `install_auto.bat` | Automatic hardware probe & optimal profile selection |
| `install_nvidia_cuda.bat` | NVIDIA Dedicated GPU (GeForce RTX 20/30/40, CUDA 12.4+) |
| `install_amd_dgpu.bat` | AMD Dedicated GPU (Radeon RX 6000/7000, Vulkan 1.3) |
| `install_amd_igpu.bat` | AMD Integrated GPU (Radeon 780M/890M, Vulkan 1.3) |
| `install_amd_npu.bat` | AMD Ryzen AI NPU (XDNA Coprocessor, DirectML — *known issue: currently non-functional*) |
| `install_intel_dgpu.bat` | Intel Dedicated GPU (Intel Arc A-Series, OpenVINO / Vulkan) |
| `install_intel_igpu.bat` | Intel Integrated GPU (Iris Xe / Intel Arc Graphics) |
| `install_intel_npu.bat` | Intel NPU (AI Boost Level Zero Coprocessor — *known issue: currently non-functional*) |
| `install_cpu.bat` | Standard Multi-Core CPU (SIMD AVX2 / AVX-512 Vector Mesh) |

> **Known Issue — Intel/AMD NPU Acceleration:** NPU acceleration via OpenVINO (`install_intel_npu.bat`) and DirectML (`install_amd_npu.bat`) is currently **non-functional** (`NeuralHardwareCoProcessor` only compiles an unused dummy graph at startup while 100% of real local inference runs on `llama.cpp` via CPU, CUDA, or Vulkan). This is a known issue and will be resolved at a later date.

Launch the application via `AURA_Setup_v1.0-beta.exe` (Windows standalone installer) or `scripts/run.bat` (`A.U.R.A. Source/scripts/run.bat`) in the repository. Windows and Steam Proton 11+ are the primary beta distribution targets.

---

## 13. Troubleshooting & Diagnostic Error Registry (`AURA-ERR-xxxx`)

All diagnostic errors are logged to `logs/crash.log`:

| Error Code | Domain | Resolution |
|---|---|---|
| **`AURA-ERR-1001`** | Neural Weights Missing | Place `model_q4.gguf` in `models/phi-4-mini/` or run the standalone installer. |
| **`AURA-ERR-1002`** | Context Alloc Failed | Close memory-heavy background applications or run `install_cpu.bat`. |
| **`AURA-ERR-1003`** | Python Incompatible | Requires Python 3.12 64-bit or higher. |
| **`AURA-ERR-1004`** | Inference Timeout | Verify graphics drivers or switch to CPU vector mode. |
| **`AURA-ERR-2001`** | Intel NPU Failure | Update Intel NPU driver (v32.0.100.3104+) via Intel Driver Assistant. |
| **`AURA-ERR-2002`** | AMD Vulkan Error | Ensure AMD Adrenalin drivers with Vulkan 1.3 support are installed. |
| **`AURA-ERR-2003`** | NVIDIA CUDA Error | Update NVIDIA Game Ready/Studio driver (550.00+) and CUDA toolkit. |
| **`AURA-ERR-2004`** | Hardware Topology Probe | Run with standard user privileges or restart the display driver. |
| **`AURA-ERR-3001`** | D-Scan Parse Failed | Copy raw text from the in-game Directional Scan window (`Ctrl+A` → `Ctrl+C`). |
| **`AURA-ERR-3002`** | Intel Regex Error | Ensure chat logs are UTF-8 or UTF-16 text files as written by EVE Online. |
| **`AURA-ERR-3003`** | EFT Parse Failed | Verify EFT block syntax begins with `[ShipName, FitName]`. |
| **`AURA-ERR-3004`** | Document / OCR Ingestion | Use a supported, unprotected file (`.png`, `.jpg`, `.bmp`, `.txt`, `.pdf`, `.docx`). |
| **`AURA-ERR-4001`** | Chatlogs Dir Missing | Open **Radar Options** on Live Intel Radar and use **Browse Folder** to select your EVE Chatlogs folder. |
| **`AURA-ERR-4002`** | Log Stream Locked | Check file permissions in `Documents/EVE/logs/Chatlogs`. |
| **`AURA-ERR-4003`** | Cache I/O Error | Ensure write permissions exist for the application working directory. |
| **`AURA-ERR-5001`** | Worker Crash | Check `logs/crash.log` for diagnostic traceback. |
| **`AURA-ERR-5002`** | Model Switch Failed | Restart A.U.R.A. to re-arm the desired hardware profile. |
| **`AURA-ERR-5003`** | UI Render Error | Verify display scaling settings or restart the application. |
| **`AURA-ERR-6001`** | WH Topology Cycle | Verify parent and child solar system links in the Anokis tab. |
| **`AURA-ERR-6002`** | Signature Conflict | Verify signature ID format (e.g. `ABC-123`) and uniqueness in system. |
| **`AURA-ERR-7001`** | XMPP Auth Failed | Verify pilot JID, username, and password with your alliance auth service. |
| **`AURA-ERR-7002`** | XMPP TLS Handshake | Check port (5222/5223) and toggle 'Allow Self-Signed TLS' if using internal certs. |
| **`AURA-ERR-7003`** | XMPP Host Unreachable | Check internet connection or provide an explicit server host override. |
| **`AURA-ERR-7004`** | XMPP MUC Join Failed | Verify room JID syntax (e.g. `broadcasts@conference.domain.com`) and room permissions. |
| **`AURA-ERR-8001`** | VOIP Connect Failed | Verify host/port and that the Mumble server is reachable; toggle 'Allow Self-Signed TLS' if using internal certs. |
| **`AURA-ERR-8002`** | VOIP Auth Failed | Verify pilot name and server password with your alliance auth team. |
| **`AURA-ERR-8003`** | VOIP Opus Codec Missing | Place `opus.dll` in `A.U.R.A. Source/voip_runtime/` on Windows (or install system `libopus` on Linux), then restart A.U.R.A. |
| **`AURA-ERR-8004`** | VOIP Audio Device Error | Check default microphone/speaker permissions and re-pick devices in the VOIP tab. |
| **`AURA-ERR-8005`** | VOIP Channel Join Failed | Verify the channel path spelling (e.g. `Fleet 1 / Reserves`) and your channel access. |

### Known Issues (`v1.0-beta`)

The following issues are known and will be resolved at a later date:

- **Intel/AMD NPU Acceleration Non-Functional:** OpenVINO (`install_intel_npu.bat`) and DirectML (`install_amd_npu.bat`) NPU acceleration is currently non-functional; 100% of real local LLM inference runs via `llama.cpp` (CPU, CUDA, or Vulkan).
- **Standalone Build Missing Fitting/SDE Database:** Standalone builds produced by `build_standalone.py` do not bundle `data/eve_dogma.sqlite`, causing `FileNotFoundError` in the Fitting Lab and SDE lookups.
- **Destructive 5-Minute Idle Timeout:** After 5 minutes of inactivity, `_on_idle_timeout()` clears `chat_history` and `chat_display` in addition to unloading the local model.
- **D-Scan Default Diff:** `parse_dscan()` does not update `last_analysis`, so default snapshot diffing does not retain the previous scan automatically.
- **Audio Threat Alerts Unwired:** Threat alerts with `trigger_sound=True` do not currently play an audio sound.
- **Escaped HTML in Large D-Scan Chat Headers:** Large D-Scan handovers in chat may display literal `<b>` tags in the header.
- **XMPP Disconnect Race:** Disconnecting from XMPP uses a `0.5 s` worker join timeout instead of the configured 3 s timeout, which can race with background disconnect cleanup.
- **Combat Event Bus Deadlock Hazard:** Synchronous same-thread subscribers to combat events that read locked `CombatSubsystem` properties during dispatch can deadlock.

---

## 14. Linux, Steam Deck & Proton Compatibility

Native Linux support has been **migrated back into this unified repository** under [`linux/`](linux/README.md) — sharing the same `A.U.R.A. Source/` codebase as Windows.

- **Native Linux *(Experimental — Debian/Ubuntu, Fedora, Arch, openSUSE)*:** Run `./linux/install.sh` from the repository root, then launch with `./linux/run_aura.sh` (or `aura`). Supports Wayland/X11, system `libopus`, Tesseract OCR, and automatic EVE log discovery across Steam Proton, Flatpak Steam, Lutris, and Wine.
- **Steam Proton 11+ (Primary Verified Beta Layer & Immutable Distros like SteamOS / Bazzite):**
  1. **Proton / Windows Setup:** Run via `scripts/run.bat` (or `AURA_Setup_v1.0-beta.exe` once the standalone installer is released), or copy the application folder to your Linux drive.
  2. **Add Non-Steam Game:** In Steam, click **Add a Non-Steam Game** and point at the Windows executable (or `scripts/run.bat` / `scripts/Launch_A.U.R.A_Debug.bat`).
  3. **Compatibility:** Under shortcut Properties → **Compatibility** → select **Proton 11** or Proton Experimental.
  4. **Chatlog Auto-Discovery:** Steam installations auto-discover the EVE Online log directory under:
     `~/.steam/steam/steamapps/compatdata/8500/pfx/drive_c/users/steamuser/Documents/EVE/logs/Chatlogs`
  5. **Vulkan Compute:** Hardware acceleration passes directly through Proton's `vulkan-1.dll` to host Mesa RADV or NVIDIA drivers.
