---
name: aim-sessions
description: >
  Project-scoped session notebook (NotebookLM for sessions): list, search, and
  synthesize all handed-off / blackbox-sealed sessions exclusively within the
  current project without global /resume clutter or 500-session eviction loss.
  Slash: /aim-sessions.
---

# `aim-sessions` — Project-Scoped Session Notebook

> **MANDATE:** Provide a NotebookLM-style review and search experience strictly scoped to the current project's handed-off sessions (`<project>/archive/.raw_jsonl_blackbox/` and `<project>/joshua_os/archive/history.db`). Never pollute with other projects or ephemeral 2-step pipeline runs.

## 1. Core Capabilities

1. **List All Archived Project Sessions (Unlimited Retention):**

   **POSIX (`bash` — Linux, WSL2, macOS):**
   ```bash
   ./aim sessions
   ```

   **Windows (`PowerShell` — Codex Desktop, DSH, AGY, OpenCode):**
   ```powershell
   .\aim.cmd sessions
   # or directly via project venv:
   .\joshua_os\venv\Scripts\python.exe joshua_os\.aim_core\aim_cli.py sessions
   ```
   - Automatically syncs any `.enc` transcripts in `<project>/archive/.raw_jsonl_blackbox/` into `<project>/joshua_os/archive/history/` (clean Markdown Flight Records) and `<project>/joshua_os/archive/history.db` (SQLite FTS5 index).
   - Displays Date, Status (`LIVE+VAULT` vs `VAULTED` preserved after global session rotation), Turn Count, Full Session UUID, and Title/Summary.

2. **Full-Text Search Across Project Sessions (FTS5):**

   **POSIX:**
   ```bash
   ./aim search-sessions "<keyword or phrase>"
   ```

   **Windows (`PowerShell`):**
   ```powershell
   .\aim.cmd search-sessions "<keyword or phrase>"
   ```
   - Searches every archived session transcript in the current project and returns matching Session UUIDs, timestamps, and context snippets.

3. **NotebookLM-Style Synthesized Recall (Q&A Over Past Sessions):**

   **POSIX:**
   ```bash
   ./aim recall "<question about past project sessions>"
   ```

   **Windows (`PowerShell`):**
   ```powershell
   .\aim.cmd recall "<question about past project sessions>"
   ```
   - Retrieves the top matching session transcripts from `joshua_os/archive/history.db` and synthesizes a direct, grounded answer.

4. **Read a Full Session Flight Record:**
   - Every archived session is stored as a clean, readable Markdown file at:
     `<project>/joshua_os/archive/history/<YYYY-MM-DD>_<session_id>.md`
   - To resume a live session:
     - **AGY CLI:** `agy --conversation <session_id>`
     - **Codex CLI / Desktop:** `codex resume <session_id>` (or select the thread in Codex Desktop)

## 2. Agent Execution Protocol

When the Operator invokes `/aim-sessions` or `$aim-sessions` (or asks to review/search past sessions in this project):
1. Run `./aim sessions` (POSIX) or `.\aim.cmd sessions` (Windows; never invoke bare `python3` on Windows due to the Microsoft Store stub `rc=9009`) from the project root and present the project session table clearly.
2. If the Operator asks about a specific topic, decision, or past conversation, run `./aim search-sessions "<query>"` / `.\aim.cmd search-sessions "<query>"` and inspect the matching `<project>/joshua_os/archive/history/*_<session_id>.md` file to answer with exact session citations and clickable `file://` links.
