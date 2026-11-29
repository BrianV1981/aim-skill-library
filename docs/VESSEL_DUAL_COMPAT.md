# Vessel dual compatibility (Grok + AGY + DeepSeek)

**Rule:** When editing skills for Grok CLI, **do not strip AGY paths or tool names**. Prefer dual documentation so one library body serves both hosts. The same rule now extends to **DeepSeek Harness (`dsh`)** — see [§ DeepSeek Harness](#deepseek-harness-dsh).

See also: [issue #5](https://github.com/BrianV1981/aim-skill-library/issues/5), Grok skills guide (host CLI), `vessels/*/manifest.txt`.

## Strategies

| Strategy | When | How |
|----------|------|-----|
| **A. Dual body** | Same procedure; only tool/path names differ | One `SKILL.md` with explicit **Grok** and **AGY** sections or a vessel tool table |
| **B. Vessel overlay** | Divergence is large | Shared core + vessel-specific files / install-time select (use sparingly) |
| **C. Neutral wording** | No host-specific tools | “Use file write/edit tools” without host tool IDs |
| **D. Grok-only pack** | Skill only applies on Grok | List only under `vessels/grok` (e.g. `aim-grok-context`); leave AGY free of it |

**Hard rule:** If a change would break AGY install or AGY tool names with no dual path, use **B** (or dual table) instead of overwriting the AGY-facing body.

## Install roots

| Vessel | Typical skills path |
|--------|---------------------|
| Grok | `<project>/.grok/skills/` or `~/.grok/skills/` |
| AGY | `<project>/.gemini/skills/` or `~/.gemini/antigravity-cli/skills/` |
| OpenCode | `~/.config/opencode/skills/` (global) or `<project>/.opencode/skills/` (+ auto-generated sibling `commands/*.md` slash wrappers) |
| DeepSeek (`dsh`) | `$DSH_HOME/skills` (default `~/.dsh/skills/`) or `<project>/.dsh/skills/` (project shadows user-global) |

Install:

```bash
./scripts/install.sh --vessel grok --dest /path/to/project/.grok/skills --mode symlink
./scripts/install.sh --vessel agy  --dest /path/to/aim-agy/.gemini/skills --mode symlink
./scripts/install.sh --vessel deepseek --dest "${DSH_HOME:-$HOME/.dsh}/skills" --mode symlink
```

## Tool name tables (common)

### File edit

| Vessel | Create / overwrite | Edit in place | Read |
|--------|--------------------|---------------|------|
| Grok | `write` | `search_replace` | `read_file` |
| AGY | `write_to_file` | `replace_file_content`, `multi_replace_file_content` | host read tools |
| DeepSeek (`dsh`) | `write` | `edit` | `read` |

### Images

| Vessel | Generate |
|--------|----------|
| Grok | `image_gen` (edit: `image_edit`) |
| AGY / other | host image tool (often `generate_image`) |
| DeepSeek (`dsh`) | host image tool; no built-in generator documented — describe the asset or shell out |

### Shell

Both: run shell via the host’s terminal tool (`run_terminal_command` on Grok; `pwsh` on DeepSeek). Prefer documenting the **shell command** itself so either host can run it.

### Parallelism

| Vessel | Background work | Baton / peer session |
|--------|-----------------|----------------------|
| Grok / AGY / OpenCode | `tmux` (POSIX) | `tmux` + A-Mail |
| DeepSeek (`dsh`) | `pwsh` with `run_in_background` + `job_output`; `subagent` / `workflow` for parallel agents | `aim-mail` where installed; otherwise leave `HANDOFF.md` and open a fresh session |

## DeepSeek Harness (`dsh`)

- **Native slash gestures.** DSH maps a user message `/aim-handoff` to a user-invocable skill of that name and injects its body — skill descriptions may keep their `Slash: /…` lines, and no wrapper files are generated. Host commands (`/model`, `/compact`) win name collisions; `aim-*` names are safe.
- **Frontmatter contract.** `name` (kebab-case) + `description` required; `whenToUse`, `metadata`, `disable-model-invocation`, `user-invocable` optional; unknown keys ignored; malformed skills are skipped with a console warning (no model-visible error).
- **Pack shape.** `vessels/deepseek/manifest.txt`; `aim-dsh-context` lives as a vessel override and is not a library skill.
- **Exclusions.** `aim-grok-context` (Grok-only), `aim-rename-session` (AGY SQLite session DB), `aim-bwrap-forge` (Linux `bwrap` + `tmux`).
- **MCP gap.** DSH has no `search_lancedb` row by default; `aim-memory-search` falls back to the `./aim search` CLI until a `mcp-manager` server is added to the profile patch.

## Path hygiene

- **Forbidden** in skill bodies: machine-local absolute homes (`/home/<user>/...`, `/Users/<user>/...`).
- **Allowed:** `$PROJECT_ROOT`, `$HOME`, `~`, env vars (`AIM_GROK_ROOT`, `AIM_SANDBOX_ROOT`), relative repo paths.

## Registry / manifests

- Every on-disk `skills/<id>/` library skill must appear in `registry/skills.yaml` with `type: library` and a non-empty `vessels` list.
- Every id in `vessels/<cli>/manifest.txt` must exist as `skills/<id>/` and list that vessel in the registry.
- Directory name **must** equal frontmatter `name` (no `*.skill` suffixes).

## Tests

```bash
python3 -m unittest tests.test_skill_compat -v
```

These tests guard Grok readiness **and** AGY regression (dual tools, dual install smoke).
