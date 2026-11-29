---
name: aim-dsh-context
description: >
  Project context for the DeepSeek Harness (`dsh`) vessel. Read when working in a
  DSH session: where skills load from, which tool names replace AGY/Grok tools,
  how to run background work without tmux, and how memory search degrades when the
  search_lancedb MCP server is not registered. Slash: /aim-dsh-context.
---

# DeepSeek Harness (`dsh`) — vessel context

## 1. Skill discovery (how these skills loaded)

DSH reads `SKILL.md` files from these roots, nearest layer first:

| Rank | Root | This machine |
|------|------|--------------|
| 100 | `<project>/.dsh/skills` | `<repo>/.dsh/skills` — project overrides win |
| 200 | `<project>/.agents/skills` | shared with Codex-style layouts |
| 300 | agent-preset `skills/` | DSH-bundled skills (`dsh-doc`, `office`, …) |
| 400 | `$DSH_HOME/skills` | `~/.dsh/skills` — user-global install root |
| 500 | `~/.agents/skills` | user-global shared |
| 600 | bundled provider | plugin-shipped skills |

- `$DSH_HOME` defaults to `~/.dsh`; `profiles/<name>/` holds composition files, **not** skills.
- A skill is `<root>/<id>/SKILL.md` (or a flat `<root>/<id>.md`). Nested paths are not scanned.
- Frontmatter contract: `name` (kebab-case) and `description` required; `whenToUse`,
  `metadata`, `disable-model-invocation`, `user-invocable` optional. Unknown keys are ignored.
- Bad frontmatter is skipped with a console warning — the model never sees an error,
  so verify with a fresh session if a skill "disappears".

## 2. Invocation

- **Slash works.** `/aim-handoff` in a user message is resolved by DSH to the skill of
  that name and injected as `<skill_content>`. Set `user-invocable: false` to hide it.
- **Model path:** the `skill` tool with `{"name": "<id>"}`. The catalog shows the
  description, truncated at 500 characters — keep additions short.
- Host commands (`/model`, `/compact`, `/goal`) win name collisions; `aim-*` names are safe.

## 3. Tool names on DSH

| Intent | DSH tool | Do **not** use |
|--------|----------|----------------|
| Read a file | `read` (offset/limit) | `read_file`, `view_file` |
| Create/overwrite | `write` | `write_to_file` |
| Surgical edit | `edit` (exact literal replace) | `replace_file_content`, `search_replace` |
| Shell | `pwsh` | `run_terminal_command` (Grok) |
| Search contents | `grep` | shell `grep`/`rg` |
| Find files | `glob` | shell `find` |
| Load a skill | `skill` | — |
| Delegate work | `subagent`, `subagent_fork` | — |

Keep skill bodies neutral ("use the file-edit tool") or add a DSH row, per
`docs/VESSEL_DUAL_COMPAT.md`.

## 4. Background + parallelism (there is no tmux here)

- Long command: `pwsh` with `run_in_background: true`, then `job_output` / `job_kill`.
- Parallel work: `subagent` (independent context) or `workflow` (many agents, phases).
- Windows has no `tmux`; the `aim-handoff` baton pass section therefore falls back to
  "leave `HANDOFF.md` at repo root, then start a fresh DSH session / spawn a subagent".
- `aim-mail` (`amail`) is still the messaging transport when the DSH host plugin or
  `aim-mailbox` CLI is installed; it is not a substitute for `subagent`.

## 5. Memory search on DSH

- DSH ships **no** `search_lancedb` MCP row by default. Without one, use the CLI:
  `./aim search "<query>"` (POSIX) or `.\aim.cmd search "<query>"` (Windows).
- To expose it as MCP, add a `mcp-manager` row to
  `~/.dsh/profiles/<profile>/cordis.patch.yml` with `servers.search_lancedb`
  (`transport: stdio`, command = the shared engine venv python, args = `mcp_lancedb.py`).
  The tool then appears as `mcp__search_lancedb__search_lancedb`.
- One shared engine (`~/.aim/engine`), one per-project database
  (`<workspace>/joshua_os/memory_lance`). The server fails closed when the project has
  no index — never assume it borrows another project's memory.

## 6. Windows launch rules

- Prefer `.\aim.cmd` in scripts (batch launchers are unaffected by execution policy);
  `.\aim.ps1` is fine for interactive use once `RemoteSigned` is set.
- Never invoke bare `python3` on Windows (Microsoft Store stub, `rc=9009`); use the
  project venv or the launcher.
- `aim-rename-session` is AGY-only (SQLite session DB) — it does not exist on DSH.
