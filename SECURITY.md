# Security & Operational Privacy Policy

## Supported Versions

> [!CAUTION]
> **ALL PREVIOUS ALPHA RELEASES ARE DEPRECATED & UNSUPPORTED**
>
> All earlier alpha releases — including **v0.7.x**, **v0.6.x**, **v0.5.x**, **v0.4.x**, **v0.3.x**, **v0.2.x**, and **v0.1.x** — are officially **deprecated and unsupported**.
>
> **Version `v1.0-beta` is the sole actively supported release.** All users and testers must upgrade to **`v1.0-beta`** to receive security patches, bug fixes, and active maintenance.

| Version | Supported | Status / Notes | Python Runtime | Architecture |
| :--- | :--- | :--- | :--- | :--- |
| **`v1.0-beta`** | **Yes** | **Active / Sole Supported Python Beta Release** (100% No-ESI 11-tab suite, unified Windows/Proton + Experimental Linux codebase, refreshed 2026 SDE/market/faction modules, Microsoft Phi-4 Mini local copilot) | Python 3.12+ | 64-bit AMD64 |
| **[Adaptive-Underworld-Recon-Array](https://github.com/JeffTheNerdDev96/Adaptive-Underworld-Recon-Array)** | **Yes** | **Active Companion Edition (Rust — No AI / No LLM)** — Rust rewrite based on this repository, without AI or LLM integration | Native Rust | 64-bit |
| **`v0.7.1-alpha.6`** | **No** | **Deprecated & Unsupported** (Superseded by v1.0-beta) | Python 3.12+ | 64-bit AMD64 |
| **`v0.7.1-alpha.5`** | **No** | **Deprecated & Unsupported** (Superseded by v0.7.1-alpha.6) | Python 3.12+ | 64-bit AMD64 |
| **`v0.7.1-alpha.4`** | **No** | **Deprecated & Unsupported** (Superseded by v0.7.1-alpha.5) | Python 3.12+ | 64-bit AMD64 |
| **`v0.7.1-alpha.3`** | **No** | **Deprecated & Unsupported** (Superseded by v0.7.1-alpha.4) | Python 3.12+ | 64-bit AMD64 |
| **`v0.7.1-alpha.2`** | **No** | **Deprecated & Unsupported** (Superseded by v0.7.1-alpha.3) | Python 3.12+ | 64-bit AMD64 |
| **`v0.7.1-alpha.1`** | **No** | **Deprecated & Unsupported** (Superseded by v0.7.1-alpha.2) | Python 3.12+ | 64-bit AMD64 |
| **`v0.7.0-alpha.1`** | **No** | **Deprecated & Unsupported** (Superseded by v0.7.1-alpha.1) | Python 3.12+ | 64-bit AMD64 |
| **`v0.6.x`** | **No** | **Deprecated & Unsupported** (Superseded by v0.7.0-alpha.1) | Python 3.12+ | 64-bit AMD64 |
| **`v0.5.x`** | **No** | **Deprecated & Unsupported** (Superseded by v0.6.0-alpha.1) | Python 3.12+ | 64-bit AMD64 |
| **`v0.4.x`** | **No** | **Deprecated & Unsupported** (Superseded by v0.5.0-alpha.1) | Python 3.12+ | 64-bit AMD64 |
| **`v0.3.x`** | **No** | **Deprecated & Unsupported** (Superseded by v0.4.0-alpha.1) | Python 3.12+ | 64-bit AMD64 |
| **`v0.2.x`** | **No** | **Deprecated & Unsupported** (Superseded due to major modular architecture overhaul) | Python 3.12+ | 64-bit AMD64 |
| **`v0.1.x`** | **No** | **Deprecated & Unsupported** (Initial prototype builds) | Legacy Python | 64-bit AMD64 |

---

## Threat Model & Security Posture

A.U.R.A. is engineered with an **offline-first** architecture and **can be used as an offline-only app**. There are no listening server sockets, no remote telemetry beacons, and no cloud AI dependencies. Untrusted input surfaces include:

- Capsuleer chat and paste dialogs (D-Scan, Probe Scanner, EFT fittings)
- EVE Online chat/gamelog files written to disk (third-party player inputs)
- User-selected attachments (images, PDF, DOCX, text)
- Out-of-game XMPP broadcast streams (when explicitly connected by user)
- Out-of-game Mumble voice traffic and channel text (when explicitly connected by user)
- Crafted content aimed at the local LLM (prompt injection)

### What We Mitigate

| Risk | Mitigation |
|---|---|
| **XMPP Credential Theft / Exposure** | **Zero Disk Persistence:** Passwords, JIDs, and session tokens exist strictly in volatile RAM for the active connection. Never saved to disk, config files, or `crash.log` (JIDs are redacted from auth errors). |
| **XMPP Network Interception & Spoofing** | Mandatory TLS 1.2/1.3 encryption (STARTTLS on port 5222, Direct TLS on port 5223 or explicit override); SASL `PLAIN` refuses non-TLS sockets. Certificate verification is on by default. RFC 6121 §2.1.6 sender/namespace validation blocks spoofed IQ `set` roster pushes, and `<!DOCTYPE`/`<!ENTITY` stanzas are rejected before XML parsing. |
| **Qt HTML Injection in Chat/XMPP/Map/WH** | `input_safety.escape_html` on chat HTML, XMPP rich-text, map avoid-list/tooltips, and wormhole labels. Intel radar cards use `Qt.TextFormat.PlainText`. |
| **XMPP Link Clicks** | External `QDesktopServices.openUrl` is restricted to `http`/`https`. Internal `ask_aura:` and `opendm:` schemes stay in-app. |
| **XMPP Stream DoS** | Incoming stanza buffer is capped (~1 MiB) with depth-counted stanza framing; oversized or incomplete stanzas drop the connection. |
| **VOIP (Mumble) Credential Theft / Exposure** | **Zero Disk Persistence:** The Mumble server password and access tokens exist strictly in volatile RAM for the active connection and are wiped on disconnect. Never saved to disk, config files, or logs. |
| **VOIP Network Interception** | Mandatory TLS with a hardened `SSLContext` (TLS 1.2+ minimum, legacy TLSv1/1.1 and SSLv3 explicitly disabled, hostname verification on). The legacy `ssl.wrap_socket` path is replaced. “Allow Self-Signed TLS” is an explicit per-session opt-in (MITM risk). |
| **VOIP Codec Runtime** | Mumble connections require the native Opus library (`voip_runtime/opus.dll` on Windows, or system `libopus` on Linux). Connections fail closed if the Opus library is unavailable. |
| **Rich Clipboard Attacks** | `setAcceptRichText(False)` enforced across all user `QTextEdit` and `QLineEdit` inputs. |
| **Oversized Attachments / Imports / Logs** | `config.max_attachment_bytes`, 1 MiB EFT import cap, `max_log_read_bytes`, 64 KB partial-line buffer caps, PDF page count, and image pixel caps enforced. |
| **Log Path Traversal / Escape** | `is_safe_log_file` realpath validation (with thread-safe 5 s TTL cache) enforced under selected Chatlogs and Gamelogs roots in both `LiveChatMonitor` and `CombatSubsystem`. |
| **Model / DLL Planting** | Explicit absolute install-path candidates only; no `cwd` / walk-the-tree `.gguf` fallback. |
| **LLM Prompt Injection** | Delimited `[UNTRUSTED_*]` blocks neutralizing ChatML control tokens (`<|...|>`) and closing-tag breakouts (`[/{label}]`), with strict context length bounds. |

### What We Cannot Fully Prevent

- **Prompt injection** into the local Phi-4 model — mitigated by delimiters and length limits, not cryptographic isolation.
- **Social engineering** via fake intel in EVE chat or fake XMPP broadcast pings — pilots must verify standings and orders before executing fleet actions.

---

## Reporting a Vulnerability

Please report security concerns through the [GitHub Issues](https://github.com/JeffTheNerdDev96/A.U.R.A-eve-tool/issues) page.

For sensitive reports, describe the issue in general terms and request private follow-up.

---

## Manual Verification Checklist

1. Paste `<div>fake alert</div>` in chat or XMPP compose — must render as literal text, not HTML.
2. Attach a file larger than 8 MB — rejected with ingestion error.
3. Establish an XMPP connection, disconnect, and close the app — verify no password or token was written to disk or registry.
4. Custom chatlog folder with symlink outside root — file skipped.
