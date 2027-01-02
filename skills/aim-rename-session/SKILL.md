---
name: aim-rename-session
description: Protocol for renaming the active session with ticket numbers and mission summaries using `./aim relay rename` (official Antigravity `ConversationService/UpdateConversation` with parameterized SQLite fallback).
---

# `aim-rename-session`

> **MANDATE:** Rename the active or specified conversation cleanly using **`./aim relay rename`** (`aim-joshua#216`). **NEVER** run detached binary protobuf byte-padding scripts against `conversations/<id>.db`.

## 1. HOW IT WORKS (`aim-joshua#216`)
`./aim relay rename` (`joshua_os/.aim_core/aim_relay.py`) updates session titles deterministically across Antigravity 2.0 (`agy` CLI & Desktop/IDE) and legacy caches:
1. **Primary (Official Loopback HTTP+JSON `ConversationService`):** Calls `http://$ANTIGRAVITY_LS_ADDRESS/product.v1.ConversationService/UpdateConversation` using `$ANTIGRAVITY_CSRF_TOKEN` and `$ANTIGRAVITY_CONVERSATION_ID` (strictly loopback-verified with HTTP redirects blocked), updating `annotations.title` immediately in memory and on disk with zero post-turn flush race.
2. **Fallback (Parameterized SQLite + Metadata Cache):** When `ANTIGRAVITY_LS_ADDRESS` is offline, updates `conversation_summaries.db` and `cache/conversation_metadata.json` atomically without touching binary protobuf payloads.

## 2. USAGE

### A. Explicit Ticket-Tagged Title (Recommended Format: `[#NNN] <Concise Mission>`)
```bash
# POSIX (Linux / WSL / macOS)
./aim relay rename "[#215, #216] Cockpit TUI, Auto Memory & Session Relay" --json

# Windows 10/11 (PowerShell)
.\aim.ps1 relay rename "[#215, #216] Cockpit TUI, Auto Memory & Session Relay" --json
```

### B. Automatic Derivation from `HANDOFF.md`
Extracts completed ticket IDs (`§0`, ignoring `Project #7` board numbers) or incoming mission ticket IDs (`§2` / `§9` with `--incoming`):
```bash
# Title current session from completed §0 tickets in HANDOFF.md:
./aim relay rename --from-handoff --json

# Title a freshly rotated session from incoming §2/§9 mission tickets in HANDOFF.md:
./aim relay rename --from-handoff --incoming --json
```

*(Note: Running `./aim relay` at session closeout automatically renames **both** the outgoing completed session and the incoming rotated session.)*
