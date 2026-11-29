# aim-skill-library

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-support%20solo%20dev-FFDD00?style=flat&logo=buy-me-a-coffee&logoColor=black)](https://www.buymeacoffee.com/BrianV1981)

**Shareable A.I.M. skills — bodies in this repo, install into any vessel.**

| | |
|--|--|
| **Own your stack.** | Skills you can copy, fork, and keep when a vendor moves the goalposts. |
| **Ask, don’t thrash.** | Playbooks that tell agents *how* to work — not blind thrash loops. |
| **Dual vessel.** | **Grok CLI** and **AGY** packs; Grok improvements must not strip AGY tools/paths. |

---

## Built by one person — not a SaaS

> **Solo developer.** No corporate budget. I share skills so more of us can run agents without renting every layer of the pipeline.

**Paywall fatigue** is real. **Rug-pulls** happen — pipelines change or get gated overnight; rebuilds hurt. **Micro-transactions add up.**  
**Hope, not hype:** open playbooks on *your* disk. Coffee is optional gratitude, never a paywall.

<p align="center">
  <a href="https://www.buymeacoffee.com/BrianV1981" target="_blank" rel="noopener noreferrer">
    <img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" height="50" />
  </a>
</p>

---

## What this is

| This repo | Not this repo |
|-----------|----------------|
| **`skills/<id>/`** — real `SKILL.md` (+ scripts) | Pointer-only index with machine-local paths |
| Portable `scripts/install.sh` | Absolute install maps / hardcoded home usernames |
| Per-CLI manifests under `vessels/agy`, `vessels/grok`, `vessels/opencode`, … | One-size dump of every vertical |
| Featured **companion skills** (browser suite, Workspace, flight recorder, …) | Vendoring Chromium engines into this monorepo |

**Library skills** live here. **Companion skills** ship with heavier tools in their own repos — same desk, deliberate install (see below).

**Skills** teach tools. **Personas** teach roles. **Co-agents** are full peers spawned from blueprints — see **[aim-coagents](https://github.com/BrianV1981/aim-coagents)** (`personas/` + `blueprints/`). Personas are **not** installed by this library.

---

## Quick install (this library)

Paths are **portable** — use your project root or `~`. Do **not** hardcode machine usernames or `/home/<user>/…`.

```bash
git clone https://github.com/BrianV1981/aim-skill-library.git
cd aim-skill-library

# Grok vessel (project-local)
./scripts/install.sh --vessel grok --dest "${PROJECT_ROOT:-.}/.grok/skills" --mode symlink
# or user-global:  --dest "$HOME/.grok/skills"

# AGY / Antigravity (project-local)
./scripts/install.sh --vessel agy --dest "${PROJECT_ROOT:-.}/.gemini/skills" --mode symlink
# or AGY CLI skills: --dest "$HOME/.gemini/antigravity-cli/skills"

# OpenCode (user-global XDG config — recommended across all projects; also generates ~/.config/opencode/commands/aim-*.md)
./scripts/install.sh --vessel opencode --dest "$HOME/.config/opencode/skills" --mode symlink
# or project-local: --dest "${PROJECT_ROOT:-.}/.opencode/skills" (also generates .opencode/commands/aim-*.md)

# Codex
./scripts/install.sh --vessel codex --dest "${PROJECT_ROOT:-.}/.agents/skills" --mode symlink
```

**Windows 10/11 (PowerShell — defaults to `copy` without requiring Developer Mode symlinks):**

```powershell
git clone https://github.com/BrianV1981/aim-skill-library.git "$HOME\aim-skill-library"
cd "$HOME\aim-skill-library"

# Antigravity IDE / CLI
.\scripts\install.ps1 -Vessel agy -Dest "$HOME\.gemini\skills"

# Grok / OpenCode / Codex
.\scripts\install.ps1 -Vessel grok -Dest "$HOME\.grok\skills"
.\scripts\install.ps1 -Vessel opencode -Dest "$HOME\.config\opencode\skills"
.\scripts\install.ps1 -Vessel codex -Dest "$HOME\.agents\skills"

# DeepSeek Harness (dsh)
.\scripts\install.ps1 -Vessel deepseek -Dest "$HOME\.dsh\skills"
```

Cross-platform Python entrypoint (`python3 scripts/install.py --vessel <cli> --dest <dir> --mode auto|symlink|copy`) is also available on all OSes. Ensure the host CLI scans that skills directory.

---

## Skills in this library

Installed by `./scripts/install.sh` from the `skills/` tree. Pack membership is per vessel (`vessels/<cli>/manifest.txt`).

| Skill | Role | Typical vessels |
|-------|------|-----------------|
| **aim-mail** | Canonical **A-Mail** (`amail` / `aim-mail`) cross-OS inter-agent mail & wake dispatch via `aim-mailbox` | agy, grok, opencode, codex |
| **aim-communicate** *(deprecated)* | Transition redirect stub pointing to **aim-mail** (`amail`) | agy, grok, opencode, codex |
| **aim-calc** | Stateful scientific calculator | agy, grok, opencode, codex |
| **aim-memory-search** | Engram / hybrid search via `./aim` | agy, grok, opencode |
| **aim-list-sessions** | Map / list indexed work | agy, grok, opencode |
| **aim-export-cartridge** | Export memory cartridge | agy, grok, opencode |
| **aim-memory-wiki** | Session ingest into `memory-wiki/` (replaces deprecated `aim-wiki`) | agy, grok, opencode |
| **aim-handoff** | Ephemeral Engineering Handoff (sections 0–9) + optional tmux baton | agy, grok, opencode |
| **aim-audit** | Evolving product-truth audit (living `AUDIT_<SLUG>.md`) | agy, grok, opencode |
| **aim-grok-context** | aim-grok vessel context | **grok only** |
| **aim-bwrap-forge** | bubblewrap sandbox forge + optional tmux isolation | agy, grok, opencode, codex |
| **aim-mega-guide** | Single-source Mega Guide / SOP from long-form transcript | agy, grok, opencode |
| **aim-mega-article** | Multi-source B2B Mega Article (3–5 videos, inline data citations, 3 graphics, Day-Zero Intercept) | agy, grok, opencode |

Full catalog: [`registry/skills.yaml`](registry/skills.yaml).

### Dual vessel (Grok + AGY)

- Host-specific tools are documented **side by side** (e.g. Grok `search_replace` / `write` and AGY `replace_file_content` / `write_to_file`).
- **Do not** strip AGY paths or tool names when improving Grok compatibility.
- Policy: [`docs/VESSEL_DUAL_COMPAT.md`](docs/VESSEL_DUAL_COMPAT.md).

### Tests

```bash
python3 -m unittest tests.test_skill_compat -v
```

Guards: valid frontmatter, portable paths (no machine-local homes), dual tools where required, registry/manifest parity, install smoke for **grok** and **agy**.

---

## Companion skills (other repos)

First-class A.I.M. skills whose code lives with the tool. `install.sh` here does **not** copy them — clone the companion, then install as that repo documents.

### [aim-browser](https://github.com/BrianV1981/aim-browser) — headed CDP + skill suite

| Skill | Job |
|-------|-----|
| **aim-browser** | Full CDP exploration CLI |
| **aim-google-ai** | Google Search AI Mode (`udm=50`) |
| **aim-google-web** | Classic SERP / web-only |
| **aim-google-news** | News headlines |
| **aim-page-fetch** | URL → main text + meta |
| **aim-screenshot-url** | URL → PNG proof |
| **aim-youtube-meta** | YouTube watch-page metadata |
| **aim-maps-place** | Maps place card extract |
| **aim-google-ai-chat** | Multi-turn AI Mode |
| **aim-form-fill** | Allowlisted form fill |
| **aim-login-hold** | Human login / CAPTCHA hold |
| **aim-web-diff** | Page text snapshot diff |

```bash
git clone https://github.com/BrianV1981/aim-browser.git
cd aim-browser && npm install
npm run install-skills -- "${PROJECT_ROOT:-.}/.grok/skills" --mode symlink
```

### [aim-google](https://github.com/BrianV1981/aim-google) — Workspace CLI

| Skill | Job |
|-------|-----|
| **aim-google** | Gmail, Drive, Calendar, Docs, Sheets, Tasks, Chat (API — not browser) |

Clone the repo and link that repo’s skill path into your vessel skills dir (see its README).

### [aim-flight-recorder](https://github.com/BrianV1981/aim-flight-recorder) — dual vessel

| Skill | Job |
|-------|-----|
| **aim-flight-recorder** | Forensic Markdown from **AGY** brain JSONL **and** **Grok** `updates.jsonl` |

```bash
git clone https://github.com/BrianV1981/aim-flight-recorder.git
cd aim-flight-recorder
# Grok
mkdir -p "${HOME}/.grok/skills" && ln -sfn "$(pwd)" "${HOME}/.grok/skills/aim-flight-recorder"
# AGY
mkdir -p "${HOME}/.gemini/antigravity-cli/skills" && ln -sfn "$(pwd)" "${HOME}/.gemini/antigravity-cli/skills/aim-flight-recorder"
```

### [aim-coagents](https://github.com/BrianV1981/aim-coagents)

| Skill / pack | Job |
|--------------|-----|
| **aim-coagents** | DNA bank / blueprints for sovereign co-agents (equip when spawning peers) |

### [aim-mailbox](https://github.com/BrianV1981/aim-mailbox) — A-Mail (`amail` / `aim-mail`) cross-OS Maildir & wake router

| Companion | Job |
|-----------|-----|
| **aim-mailbox** (`amail` / `aim-mail`) | Zero-daemon, zero-LLM local Maildir post office and cross-OS wake dispatcher backing **aim-mail** (A-Mail) |

```bash
git clone https://github.com/BrianV1981/aim-mailbox.git
pip install -e ./aim-mailbox
```

More install notes: [`docs/COMPANIONS.md`](docs/COMPANIONS.md).

---

## Base + Override Architecture

To prevent massive duplication, this library uses a **Base + Override** architecture:

1. **Global Base (`skills/`)**: All tool skills default to this directory. If a skill's instructions apply universally across all harnesses (e.g., `aim-memory-wiki`), it lives here.
2. **Vessel Overrides (`vessels/<cli>/skills/`)**: If a specific vessel requires uniquely tailored mechanics (e.g., `aim-handoff` needing different CLI commands for SQLite vs JSONL), a vessel-specific copy is placed here.

When executing `scripts/install.sh`, the installer seamlessly checks for a vessel-specific override first. If none exists, it securely falls back to symlinking the universal global skill.

---

## Layout

```text
skills/                      # library skill bodies (source of truth, global base)
vessels/<cli>/manifest.txt   # pack per host CLI
vessels/<cli>/skills/        # vessel-specific skill overrides (takes precedence)
scripts/install.sh           # symlink or copy library skills into a vessel (checks overrides first)
registry/skills.yaml         # catalog + companion pointers
docs/COMPANIONS.md           # companion install notes
docs/VESSEL_DUAL_COMPAT.md   # Grok + AGY dual-compat rules
tests/test_skill_compat.py   # portability + install smoke
```

---

## Vessels

| Vessel | Host CLI | Typical skills path |
|--------|----------|---------------------|
| **agy** | Antigravity / aim-agy | `<project>/.gemini/skills/` or `~/.gemini/antigravity-cli/skills/` |
| **grok** | Grok CLI | `<project>/.grok/skills/` or `~/.grok/skills/` |
| **opencode** | OpenCode | `~/.config/opencode/skills/` (global, recommended) or `<project>/.opencode/skills/` (+ sibling `commands/*.md` slash wrappers) |
| **codex** | Codex CLI | Greenfield vessel + overlays (`~/.agents/skills/` or `<project>/.agents/skills/`) |
| **deepseek** | DeepSeek Harness Desktop/CLI (`dsh`) | `$DSH_HOME/skills` (default `~/.dsh/skills/`) or `<project>/.dsh/skills/` (project overrides win) |

> **OpenCode Skills vs. Slash Commands:** OpenCode loads `SKILL.md` files (`~/.config/opencode/skills/` or `.opencode/skills/`, inspectable via `opencode debug skill`) separately from `/` TUI slash commands (`~/.config/opencode/commands/*.md` or `.opencode/commands/*.md`). Running `install.sh` / `install.ps1` / `install.py` with `--vessel opencode` automatically generates thin `/aim-*` command wrappers (plus `/aim <skill-id>`) in the sibling `commands/` directory for all skills in `<dest>` so `/aim-handoff`, `/aim-memory-wiki`, `/aim-mail`, etc. work directly in OpenCode's `/` menu. Note that `~/.config/opencode/` is OpenCode's global config root (`opencode debug paths`), distinct from the `~/.opencode/` binary install directory.

### DeepSeek Harness (`dsh`)

DSH reads `SKILL.md` directly — installing is copying directories; no compile or registration step.

| What | Where / how |
|------|-------------|
| **User-global root** | `$DSH_HOME/skills` (default `~/.dsh/skills`) |
| **Project override root** | `<project>/.dsh/skills` — shadows the user-global copy for that workspace |
| **Slash gestures** | Native: `/aim-handoff` resolves to the `aim-handoff` skill and injects it. No `commands/*.md` wrappers needed. |
| **Frontmatter** | `name` (kebab-case) + `description` required; extra keys ignored; `user-invocable: false` hides a skill from `/`. |
| **Symlinks** | Followed by the loader; Windows still defaults to `copy` (no Developer Mode needed). |
| **Pack exclusions** | `aim-grok-context` (Grok-only), `aim-rename-session` (AGY SQLite), `aim-bwrap-forge` (Linux `bwrap`/`tmux`). |

The pack also ships **`aim-dsh-context`** (`vessels/deepseek/skills/`), which maps AGY/Grok tool names to DSH's `read` / `write` / `edit` / `pwsh` / `grep` / `glob`, documents the `subagent` + background-job pattern that replaces `tmux`, and explains the `search_lancedb` MCP gap.

```bash
# POSIX
./scripts/install.sh --vessel deepseek --dest "${DSH_HOME:-$HOME/.dsh}/skills" --mode symlink
# Windows
.\scripts\install.ps1 -Vessel deepseek -Dest "$HOME\.dsh\skills"
```

---

## Design rules

1. **No absolute home-directory paths** and **no machine usernames** in skills, install scripts, or docs. Use `$HOME`, `~`, `$PROJECT_ROOT`, or relative paths.  
2. **Public library only** — proprietary vertical playbooks stay out of this repo.  
3. **Skill body in-repo** or don’t list it as `type: library`.  
4. **Companions** install from their own repos after clone.  
5. **Dual vessel** — Grok improvements must preserve AGY tool names/paths (or use an overlay). See [`docs/VESSEL_DUAL_COMPAT.md`](docs/VESSEL_DUAL_COMPAT.md).  
6. **Directory name = frontmatter `name`** (no `*.skill` suffixes).  

---

## Support

**[Buy Me a Coffee →](https://www.buymeacoffee.com/BrianV1981)**

MIT — fork it, keep it, walk away with the files.

---

<!-- AIM_ECOSYSTEM_START -->
### 🧬 The A.I.M. Ecosystem

Modular A.I.M. (Actual Intelligent Memory) repositories. **Flagship engine: [aim-agy](https://github.com/BrianV1981/aim-agy).**

**Active vessels (CLI hosts):**
- **[aim-agy](https://github.com/BrianV1981/aim-agy)** — Core engine (Antigravity / post–Gemini-CLI line). *Flagship.* Memory, GitOps, `./aim`, co-agent spawn.
- **[aim-grok](https://github.com/BrianV1981/aim-grok)** — Grok CLI vessel (same engine DNA, Grok host).
- **[aim-opencode](https://github.com/BrianV1981/aim-opencode)** — OpenCode CLI vessel.
- **[aim-codex](https://github.com/BrianV1981/aim-codex)** — OpenAI Codex CLI vessel (greenfield nested soul + Codex overlays; primary `main`).

**Tools & workspaces:**
- **[aim-connect](https://github.com/BrianV1981/aim-connect)** — Self-hosted remote workspace web UI (tmux panes in the browser).
- **[aim-tmux-dashboard](https://github.com/BrianV1981/aim-tmux-dashboard)** — Terminal multi-session monitor.
- **[aim-browser](https://github.com/BrianV1981/aim-browser)** — Headed Chromium CDP engine + browser **skill suite**.
- **[aim-google](https://github.com/BrianV1981/aim-google)** — Google Workspace CLI (Gmail, Drive, Calendar, …).
- **[aim-flight-recorder](https://github.com/BrianV1981/aim-flight-recorder)** — Forensic Markdown session extractor (AGY + Grok).
- **[aim-boardroom](https://github.com/BrianV1981/aim-boardroom)** — Multi-agent orchestration room (OS multiplexing + artifacts).
- **[aim-skill-library](https://github.com/BrianV1981/aim-skill-library)** — **This repo** — shareable **tool skills** (A-Mail, calc, memory, …) + companion index.

**DNA, comms & lore:**
- **[aim-coagents](https://github.com/BrianV1981/aim-coagents)** — DNA bank: **personas** (roles) + **blueprints** (sovereign co-agents).
- **[aim-knowledge](https://github.com/BrianV1981/aim-knowledge)** — Public Obsidian vault / deep-lore archive.
- **[aim-mailbox](https://github.com/BrianV1981/aim-mailbox)** — **A-Mail** (`amail` / `aim-mail`): canonical cross-OS Maildir post office & wake dispatcher across Linux, WSL2, macOS, and Windows 11.

**Horizon (not deprecated):**
- **[aim-antigravity](https://github.com/BrianV1981/aim-antigravity)** — IDE-line vessel (neglected since agy CLI; still on the map).

**Deprecated / not maintained:**
- **[aim](https://github.com/BrianV1981/aim)** — Original **Gemini CLI** framework. Deprecated after loss of practical subscription access; **Great Migration → aim-agy**.
- **[aim-swarm](https://github.com/BrianV1981/aim-swarm)** — Legacy Python swarm factory → use **aim-coagents** + aim-agy spawn.
- **aim-claude / Anthropic-line vessels** — **Done.** Operator does not develop against Anthropic. Use **aim-agy / aim-grok / aim-opencode / aim-codex**.
<!-- AIM_ECOSYSTEM_END -->
