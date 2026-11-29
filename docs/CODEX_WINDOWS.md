# OpenAI Codex on Windows 11 vs. POSIX (`codex-desktop` vs `codex`)

OpenAI ships two distinct Codex surfaces that share `SKILL.md` conventions while running under different OS sandboxes and skill roots:

1. **POSIX / WSL2 Codex CLI (`--vessel codex`)** — terminal CLI running on Linux, WSL2, or macOS with `tmux` and optional `bwrap` (`aim-bwrap-forge`).
2. **Windows 11 Codex Desktop (`--vessel codex-desktop`, aliases `codex-win` / `codex-app`)** — Microsoft Store MSIX `OpenAI.Codex` (`ChatGPT.exe`) running native PowerShell turns inside a restricted-token Win32 `.sandbox`.

---

## Compatibility Matrix

| Dimension | Codex CLI (`--vessel codex`, POSIX / WSL2) | Codex Desktop (`--vessel codex-desktop`, Windows 11) |
|-----------|-------------------------------------------|------------------------------------------------------|
| **User-global skills root** | `~/.agents/skills` | `%USERPROFILE%\.codex\skills` (`$HOME\.codex\skills`, `/skills` catalog) |
| **Project skills roots** | `<project>/.agents/skills` | `<project>\.codex\skills` and `<project>\.agents\skills` |
| **Skill invocation** | `$<skill-id>` or prompt load | `$<skill-id>` (e.g. `$aim-handoff`, `$aim-mail`) or `/skills` picker |
| **Reload gesture** | Next CLI turn | Open `/skills` or click **New thread** |
| **Shell tool** | POSIX shell (`bash`) | `functions.exec_command` (PowerShell under Win32 `.sandbox`) |
| **File edit tool** | `apply_patch` / shell | `functions.apply_patch` (surgical in-place edits) |
| **A-Mail (`aim-mailbox`)** | `amail` CLI + `--driver codex-cli` / `--driver tmux` | Host-plane **`mcp__aim_mail__aim_mail`** stdio MCP + `--driver codex-desktop` (`codex queue` + `codex://threads/wake/<uuid>`) |
| **Project CLI launcher** | `./aim <subcommand>` | `.\aim.cmd <subcommand>` (never bare `python3` Store stub `rc=9009`) |
| **LanceDB hybrid memory** | `search_lancedb` MCP or `./aim search` | `mcp__search_lancedb__search_lancedb` (if configured) or `.\aim.cmd search` |
| **Session baton pass** | `vessels/codex/skills/aim-handoff` (`tmux` + `./aim codex-blackbox`) | `vessels/codex-desktop/skills/aim-handoff` (`.\aim.cmd codex-blackbox` + PowerShell push + `mcp__aim_mail__aim_mail` / New thread) |
| **Vessel context skill** | — | `aim-codex-context` (`vessels/codex-desktop/skills/aim-codex-context`) |
| **Pack exclusions** | `aim-grok-context`, `aim-rename-session` | `aim-bwrap-forge`, `aim-grok-context`, `aim-rename-session` |

---

## Installing `codex-desktop` on Windows 11

```powershell
# User-global (%USERPROFILE%\.codex\skills — recommended; preserves internal .system\):
.\scripts\install.ps1 -Vessel codex-desktop -Scope User -Mode copy

# Project-scoped (.\.agents\skills):
.\scripts\install.ps1 -Vessel codex-desktop -Scope Project -Mode copy

# Explicit destination (e.g. project .\.codex\skills):
.\scripts\install.ps1 -Vessel codex-desktop -Dest ".\.codex\skills" -Mode copy
```

Installing `codex-desktop` into `%USERPROFILE%\.codex\skills` automatically removes any stale `aim-bwrap-forge` directory left over from an earlier POSIX `codex` install while preserving `%USERPROFILE%\.codex\skills\.system\`.

## Enabling Host-Plane A-Mail (`mcp__aim_mail__aim_mail`)

Codex Desktop confines `functions.exec_command` to the open workspace directory via its Win32 `.sandbox`. Registering `aim-mailbox` (`v0.3.5+`) installs the auto-approved Host-plane stdio MCP server in `%USERPROFILE%\.codex\config.toml`:

```powershell
amail install-hooks --harness codex --agent codex
amail register codex --driver codex-desktop --cwd "C:\Projects\my-workspace" --clear-session-id
```

Inside Codex Desktop turns, call **`mcp__aim_mail__aim_mail`** (`{"subcommand": "inbox", "args": ["codex", "--state", "active"]}`, `read`, `reply`, `ack`, `send`) directly so cross-agent Maildir operations never trigger sandbox ACL prompts.
