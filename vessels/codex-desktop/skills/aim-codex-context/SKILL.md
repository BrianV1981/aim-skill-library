---
name: aim-codex-context
description: >
  Project and runtime context for OpenAI Codex Desktop on Windows 11 (`codex-desktop`).
  Read when working in Codex Desktop: skill roots (`%USERPROFILE%\.codex\skills`),
  `$aim-*` invocation, `mcp__aim_mail__aim_mail`, `functions.exec_command`,
  `functions.apply_patch`, Win32 `.sandbox` confinement, and `.\aim.cmd` launch rules.
---

# OpenAI Codex Desktop (`codex-desktop`) — Windows 11 Vessel Context

## 1. Skill Discovery & Catalog Roots

Codex Desktop on Windows 11 (`ChatGPT.exe` / Microsoft Store MSIX `OpenAI.Codex`) scans `SKILL.md` directories directly without a compile step:

| Scope | Path | Notes |
|-------|------|-------|
| **User-global (`/skills` catalog)** | `%USERPROFILE%\.codex\skills` (`$HOME\.codex\skills`) | Primary user-global root loaded into Codex Desktop's `/skills` picker. Preserve internal `%USERPROFILE%\.codex\skills\.system\`. |
| **Project-local (Codex)** | `<project>\.codex\skills` | Workspace-scoped Codex skill overrides. |
| **Project-local (Shared Agents)** | `<project>\.agents\skills` | Shared cross-agent workspace skill directory (`-Scope Project`). |

- Each skill lives at `<root>\<id>\SKILL.md` with required `name` (matching `<id>`) and `description` YAML frontmatter.
- After installing or updating skills on disk, open `/skills` or start a **New thread** in Codex Desktop so the session reloads the skill catalog.

## 2. Invocation (`$aim-*` vs `/` Commands)

- **Explicit skill mention:** Prefix the skill name with `$` inside a prompt (for example, `$aim-handoff`, `$aim-mail`, `$aim-audit`, `$aim-memory-wiki`).
- **Picker UI:** Type `/skills` in the Codex Desktop composer to browse and attach installed skills. Built-in `/` composer commands (`/skills`, `/compact`, `/status`) are app commands, whereas installed skills bind via `$<skill-name>`.

## 3. Exact Live Tools on Codex Desktop

| Intent | Codex Desktop Tool | Notes |
|--------|--------------------|-------|
| **A-Mail (`amail` Host-plane MCP)** | `mcp__aim_mail__aim_mail` | Pass `{"subcommand": "inbox" \| "read" \| "reply" \| "ack" \| "send" \| "check" \| "agents", "args": [...]}`. Configured under `[mcp_servers.aim_mail]` in `%USERPROFILE%\.codex\config.toml` (`default_tools_approval_mode = "approve"`). |
| **Shell (PowerShell)** | `functions.exec_command` | Runs PowerShell commands inside `<workspace>` under native Win32 `.sandbox` confinement. |
| **Create / edit / delete files** | `functions.apply_patch` | Native surgical patch and file-edit tool. Always prefer `functions.apply_patch` over shell redirection when modifying workspace files. |
| **Hybrid memory MCP (optional)** | `mcp__search_lancedb__search_lancedb` | Available when `search_lancedb` is registered in `%USERPROFILE%\.codex\config.toml`; otherwise run `.\aim.cmd search "<query>"`. |

## 4. Native Win32 `.sandbox` Confinement & Host-Plane A-Mail

- Codex Desktop executes `functions.exec_command` inside a restricted-token Windows `.sandbox` (`cap_sid`) scoped to the active workspace directory.
- Direct PowerShell writes outside `<workspace>` (such as `%USERPROFILE%\.aim\mailbox`) fail or trigger approval prompts.
- Always route inter-agent mail (`inbox`, `read`, `reply`, `ack`, `send`, `check`, `agents`) through **`mcp__aim_mail__aim_mail`**, which executes `aim_mailbox.mcp_stdio` on the Host plane outside the `.sandbox` with pinned `--mailbox-dir` confinement.

## 5. Windows 11 Launcher & Runtime Rules

- **Use `.\aim.cmd`:** Always invoke `.\aim.cmd <subcommand>` from the repository root (or `.\joshua_os\venv\Scripts\python.exe joshua_os\.aim_core\aim_cli.py <subcommand>`). Batch `.cmd` shims bypass PowerShell `ExecutionPolicy` blocks in non-interactive turns (`.\aim.ps1` is equivalent when `RemoteSigned` is active).
- **Never invoke bare `python3` on Windows:** Windows maps bare `python3` to the Microsoft Store App Execution Alias stub (`rc=9009`). Use `.\joshua_os\venv\Scripts\python.exe`, `python`, or `py -3`.
- **Pack exclusions:** Linux-only kernel sandboxes, POSIX terminal multiplexers, Grok-only context, and Antigravity SQLite session-title helpers are intentionally excluded from `vessels/codex-desktop/manifest.txt`.
