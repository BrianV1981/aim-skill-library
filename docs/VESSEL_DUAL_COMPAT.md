# Vessel dual compatibility (Grok + AGY + DeepSeek + Codex Desktop)

**Rule:** When editing skills for Grok CLI, **do not strip AGY paths or tool names**. Prefer dual documentation so one library body serves every host. The same rule extends to **DeepSeek Harness (`dsh`)** and **OpenAI Codex Desktop on Windows 11 (`codex-desktop`)** — see [`docs/CODEX_WINDOWS.md`](CODEX_WINDOWS.md).

See also: [issue #5](https://github.com/BrianV1981/aim-skill-library/issues/5), Grok skills guide (host CLI), `vessels/*/manifest.txt`.

## Strategies

| Strategy | When | How |
|----------|------|-----|
| **A. Dual body** | Same procedure; only tool/path/OS launcher names differ | One `SKILL.md` with explicit **POSIX (`./aim`)** and **Windows (`.\aim.cmd`)** sections or a vessel tool table |
| **B. Vessel overlay** | Divergence is large (e.g. `aim-handoff` blackbox/baton) | Shared core + `vessels/<cli>/skills/<id>/SKILL.md` override (use sparingly) |
| **C. Neutral wording** | No host-specific tools | “Use file write/edit tools” without host tool IDs |
| **D. Host-only pack** | Skill only applies on one host/OS | List only under matching `vessels/<cli>/manifest.txt` (e.g. `aim-grok-context`, `aim-bwrap-forge`) |

**Hard rule:** If a change would break AGY install or AGY tool names with no dual path, use **B** (or dual table) instead of overwriting the AGY-facing body.

## Install roots

| Vessel | Typical skills path |
|--------|---------------------|
| Grok | `<project>/.grok/skills/` or `~/.grok/skills/` |
| AGY | `<project>/.gemini/skills/`, `~/.gemini/antigravity-cli/skills/` (POSIX), or `%USERPROFILE%\.gemini\config\skills` (Windows Antigravity 2.0) |
| OpenCode | `~/.config/opencode/skills/` (global) or `<project>/.opencode/skills/` (+ auto-generated sibling `commands/*.md` slash wrappers) |
| Codex CLI (`codex`) | `<project>/.agents/skills/` or `~/.agents/skills/` (POSIX / WSL2) |
| Codex Desktop (`codex-desktop`) | `%USERPROFILE%\.codex\skills` (`$HOME\.codex\skills`, `/skills` catalog) or `<project>\.codex\skills` / `<project>\.agents\skills` |
| DeepSeek (`dsh`) | `$DSH_HOME/skills` (default `~/.dsh/skills/`) or `<project>/.dsh/skills/` (project shadows user-global) |

Install:

```bash
./scripts/install.sh --vessel grok     --dest /path/to/project/.grok/skills --mode symlink
./scripts/install.sh --vessel agy      --dest /path/to/project/.gemini/skills --mode symlink
./scripts/install.sh --vessel deepseek --dest "${DSH_HOME:-$HOME/.dsh}/skills" --mode symlink
```

```powershell
.\scripts\install.ps1 -Vessel agy           -Dest "$HOME\.gemini\config\skills"
.\scripts\install.ps1 -Vessel codex-desktop -Scope User -Mode copy
.\scripts\install.ps1 -Vessel deepseek      -Dest "$HOME\.dsh\skills" -Mode copy
```

## Tool name tables (common)

### File edit

| Vessel | Create / overwrite | Edit in place | Read |
|--------|--------------------|---------------|------|
| Grok | `write` | `search_replace` | `read_file` |
| AGY | `write_to_file` | `replace_file_content`, `multi_replace_file_content` | host read tools |
| DeepSeek (`dsh`) | `write` | `edit` | `read` |
| Codex Desktop (`codex-desktop`) | `functions.apply_patch` | `functions.apply_patch` | `functions.exec_command` (`Get-Content`) |

### Images

| Vessel | Generate |
|--------|----------|
| Grok | `image_gen` (edit: `image_edit`) |
| AGY / other | host image tool (often `generate_image`) |
| DeepSeek (`dsh`) / Codex Desktop | host image tool if configured; otherwise describe asset or shell out |

### Shell & A.I.M. Launcher

- **POSIX:** `./aim <subcommand>` (`joshua_os/venv/bin/python3 joshua_os/.aim_core/aim_cli.py`).
- **Windows (`dsh`, `codex-desktop`, `agy`):** `.\aim.cmd <subcommand>` (`joshua_os\venv\Scripts\python.exe joshua_os\.aim_core\aim_cli.py`). Never invoke bare `python3` on Windows (Microsoft Store alias stub `rc=9009`).

### Parallelism & Inter-Agent Mail

| Vessel | Background work | Baton / peer session |
|--------|-----------------|----------------------|
| Grok / AGY / OpenCode / Codex CLI (POSIX) | `tmux` (POSIX) | `tmux` (`Enter`-only after `paste-buffer`) + A-Mail (`amail`) |
| DeepSeek (`dsh`) | `pwsh` with `run_in_background` + `job_output`; `subagent` / `workflow` | Host-plane `aim_mail` tool (`dsh-desktop`) or fresh DSH session |
| Codex Desktop (`codex-desktop`) | `functions.exec_command` (PowerShell inside `.sandbox`) | Host-plane `mcp__aim_mail__aim_mail` (`codex-desktop`) or **New thread** reading `HANDOFF.md` |

## DeepSeek Harness (`dsh`)

- **Native slash gestures.** DSH maps a user message `/aim-handoff` to a user-invocable skill of that name and injects its body — no wrapper files are generated.
- **Frontmatter contract.** `name` (kebab-case) + `description` required; `whenToUse`, `metadata`, `disable-model-invocation`, `user-invocable` optional; unknown keys ignored.
- **Pack shape.** `vessels/deepseek/manifest.txt`; `aim-dsh-context` lives as a vessel override.
- **Exclusions.** `aim-grok-context` (Grok-only), `aim-rename-session` (AGY SQLite session DB), `aim-bwrap-forge` (Linux `bwrap` + `tmux`).
- **MCP gap.** DSH has no `search_lancedb` row by default; `aim-memory-search` falls back to `./aim search` / `.\aim.cmd search`.

## OpenAI Codex Desktop (`codex-desktop`)

- **Skill roots & invocation.** User-global `%USERPROFILE%\.codex\skills` (`/skills` catalog) plus project `.codex\skills` and `.agents\skills`. Invoke skills with `$<skill-id>` (e.g. `$aim-handoff`, `$aim-mail`) or `/skills`.
- **Sandbox & Host-plane MCP.** `functions.exec_command` runs inside Codex's native Win32 `.sandbox`; cross-agent Maildir operations use `mcp__aim_mail__aim_mail` (`amail install-hooks --harness codex`).
- **Pack shape & exclusions.** `vessels/codex-desktop/manifest.txt` (`11` skills including `aim-codex-context` and Windows-native `aim-handoff`); excludes `aim-bwrap-forge`, `aim-grok-context`, and `aim-rename-session`. Full reference: [`docs/CODEX_WINDOWS.md`](CODEX_WINDOWS.md).

## Path & Redaction Hygiene

- **Forbidden** in tracked skill bodies/docs: machine-local absolute homes (`/home/<user>/...`, `/Users/<user>/...`, `C:\Users\<user>\...`), personal/private-brand emails or handles, and retired `Escape`-before-`Enter` `tmux` instructions.
- **Allowed:** `$PROJECT_ROOT`, `$HOME`, `%USERPROFILE%`, `~`, env vars (`AIM_GROK_ROOT`, `AIM_SANDBOX_ROOT`, `DSH_HOME`), relative repo paths.

## Registry / manifests

- Every on-disk `skills/<id>/` library skill must appear in `registry/skills.yaml` with `type: library` and a non-empty `vessels` list.
- Every id in `vessels/<cli>/manifest.txt` must exist as `skills/<id>/` (and list that vessel in the registry) or as a vessel override under `vessels/<cli>/skills/<id>/`.
- Directory name **must** equal frontmatter `name` (no `*.skill` suffixes).

## Tests

```bash
python3 -m unittest tests.test_skill_compat -v
```

These tests guard multi-vessel readiness across Grok, AGY, OpenCode, Codex CLI, Codex Desktop, and DeepSeek Harness.
