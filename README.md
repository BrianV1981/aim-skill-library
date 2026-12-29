# aim-skill-library

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-support%20solo%20dev-FFDD00?style=flat&logo=buy-me-a-coffee&logoColor=black)](https://www.buymeacoffee.com/BrianV1981)

**Shareable A.I.M. skills — bodies in this repo, install into any vessel.**

| | |
|--|--|
| **Own your stack.** | Skills you can copy, fork, and keep when a vendor moves the goalposts. |
| **Ask, don’t thrash.** | Playbooks that tell agents *how* to work — not blind thrash loops. |
| **Multi-vessel.** | **Grok CLI**, **AGY**, **OpenCode**, **Codex CLI**, **Codex Desktop (Windows 11)**, and **DeepSeek Harness (`dsh`)** packs without stripping host tools/paths. |

---

<!-- AIM_COFFEE_START -->
## ☕ Built by One Person — Not a SaaS

> **Own your stack. Don’t rent a seat.**

I’m a solo developer — no corporate budget, no VC runway, no product team. I build and ship the **A.I.M. Ecosystem** in the open so more of us can own our stack instead of renting every layer until the terms change.

| Principle | What It Means Here |
| :--- | :--- |
| **Own your stack. Don’t rent a seat.** | Local, open-source infrastructure beats another meter, seat fee, or feature gate. |
| **Ask, don’t thrash.** | Agents should consult the Operator, their tools, and shared memory instead of blindly thrashing a repo until something sticks. |

**Why this stays open source:**

- **Paywall fatigue & rug-pulls are real.** Too many of us have built a daily workflow only to watch the good parts get metered, gated, or deprecated because someone else’s roadmap shifted. When a tool you rely on stops being *yours*, you rebuild — locally and portably.
- **“Just $X/seat/month” adds up fast.** Multiply that across every CLI, model host, browser, and dashboard, and independence dies by a thousand subscriptions.
- **Hope, not hype.** Share the wrenches. Keep the soul of the stack on your own machine.

**Apache-2.0** means you can self-host, audit, fork, and walk away with the code — with clear patent and brand boundaries (see [LICENSE](LICENSE) and [NOTICE](NOTICE)). If these tools save you time or seat fees, a coffee is optional gratitude — never required access:

<p align="center">
  <a href="https://buymeacoffee.com/brianv1981" target="_blank" rel="noopener noreferrer">
    <img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" alt="Buy Me A Coffee" height="44" />
  </a>
  &nbsp;&nbsp;
  <a href="https://github.com/BrianV1981/aim-connect" target="_blank" rel="noopener noreferrer">
    <img src="https://img.shields.io/badge/FLAGSHIP_COCKPIT-AIM--Connect-00FFA3?style=for-the-badge&logo=github&logoColor=050505&labelColor=050505" alt="AIM-Connect on GitHub" height="44" />
  </a>
</p>
<p align="center">
  <sub>Explore the flagship browser/mobile AI fleet cockpit: <a href="https://github.com/BrianV1981/aim-connect"><strong>AIM-Connect</strong></a> · <a href="https://brianv1981.github.io/aim-connect/"><strong>Live Interactive Demo</strong></a> · <a href="https://github.com/BrianV1981/aim-ecosystem"><strong>Full A.I.M. Ecosystem</strong></a></sub>
</p>
<!-- AIM_COFFEE_END -->
---

## What this is

| This repo | Not this repo |
|-----------|----------------|
| **`skills/<id>/`** — real `SKILL.md` (+ scripts) | Pointer-only index with machine-local paths |
| Portable `scripts/install.{sh,ps1,py}` | Absolute install maps / hardcoded home usernames |
| Per-CLI manifests under `vessels/agy`, `vessels/grok`, `vessels/opencode`, `vessels/codex`, `vessels/codex-desktop`, `vessels/deepseek` | One-size dump of every vertical |
| Featured **companion skills** (browser suite, Workspace, flight recorder, …) | Vendoring Chromium engines into this monorepo |

**Library skills** live here. **Companion skills** ship with heavier tools in their own repos — same desk, deliberate install (see below).

**Skills** teach tools. **Personas** teach roles. **Co-agents** are full peers spawned from blueprints — see **[aim-coagents](https://github.com/BrianV1981/aim-coagents)** (`personas/` + `blueprints/`). Personas are **not** installed by this library.

---

## Quick install (this library)

Paths are **portable** — use your project root, `$HOME`, or `-Scope User|Project`. Do **not** hardcode machine usernames or `/home/<user>/…`.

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

# Codex CLI (POSIX / WSL2)
./scripts/install.sh --vessel codex --dest "${PROJECT_ROOT:-.}/.agents/skills" --mode symlink

# DeepSeek Harness (dsh)
./scripts/install.sh --vessel deepseek --dest "${DSH_HOME:-$HOME/.dsh}/skills" --mode symlink
```

**Windows 10/11 (PowerShell — defaults to `copy` without requiring Developer Mode symlinks):**

```powershell
git clone https://github.com/BrianV1981/aim-skill-library.git "$HOME\aim-skill-library"
cd "$HOME\aim-skill-library"

# Antigravity 2.0 Desktop / IDE (global config root)
.\scripts\install.ps1 -Vessel agy -Dest "$HOME\.gemini\config\skills"

# OpenAI Codex Desktop on Windows 11 (%USERPROFILE%\.codex\skills user-global /skills catalog, or .\.agents\skills project)
.\scripts\install.ps1 -Vessel codex-desktop -Scope User -Mode copy
# or project-local: .\scripts\install.ps1 -Vessel codex-desktop -Scope Project -Mode copy
# or explicit project .codex root: .\scripts\install.ps1 -Vessel codex-desktop -Dest ".\.codex\skills" -Mode copy

# Codex CLI (shared .agents/skills layout)
.\scripts\install.ps1 -Vessel codex -Dest "$HOME\.agents\skills"

# Grok / OpenCode
.\scripts\install.ps1 -Vessel grok -Dest "$HOME\.grok\skills"
.\scripts\install.ps1 -Vessel opencode -Dest "$HOME\.config\opencode\skills"

# DeepSeek Harness (dsh)
.\scripts\install.ps1 -Vessel deepseek -Dest "$HOME\.dsh\skills"
```

Cross-platform Python entrypoint (`python scripts/install.py --vessel <cli> (--dest <dir> | --scope user|project) --mode auto|symlink|copy`) is also available on all OSes. Ensure the host CLI scans that skills directory.

---

## Skills in this library

Installed by `scripts/install.{sh,ps1,py}` from the `skills/` tree (with per-vessel overrides under `vessels/<cli>/skills/`). Pack membership is defined in `vessels/<cli>/manifest.txt`.

| Skill | Role | Typical vessels |
|-------|------|-----------------|
| **aim-mail** | Canonical **A-Mail** (`amail` / `aim-mail`) cross-OS inter-agent mail & wake dispatch via `aim-mailbox` | agy, grok, opencode, codex, codex-desktop, deepseek |
| **aim-communicate** *(deprecated)* | Transition redirect stub pointing to **aim-mail** (`amail`) | agy, grok, opencode, codex, codex-desktop, deepseek |
| **aim-calc** | Stateful scientific calculator | agy, grok, opencode, codex, codex-desktop, deepseek |
| **aim-memory-search** | Engram / hybrid search via `./aim` / `.\aim.cmd` | agy, grok, opencode, codex, codex-desktop, deepseek |
| **aim-list-sessions** | Map / list indexed work via `./aim map` / `.\aim.cmd map` | agy, grok, opencode, codex, codex-desktop, deepseek |
| **aim-export-cartridge** | Export `joshua_os` DataJack / Engram memory cartridge | agy, grok, opencode, codex, codex-desktop, deepseek |
| **aim-memory-wiki** | Session ingest into `memory-wiki/` (replaces deprecated `aim-wiki`) | agy, grok, opencode, codex, codex-desktop, deepseek |
| **aim-handoff** | Ephemeral Engineering Handoff (sections 0–9) + OS-appropriate baton pass | agy, grok, opencode, codex, codex-desktop, deepseek |
| **aim-sessions** | Project-scoped session notebook (FTS5 search & recall via `./aim sessions` / `.\aim.cmd sessions`) | agy, grok, opencode, codex, codex-desktop, deepseek |
| **aim-rename-session** | Rename active Antigravity CLI session title from within the agent loop | **agy only** |
| **aim-audit** | Evolving product-truth audit (living `AUDIT_<SLUG>.md`) | agy, grok, opencode, codex, codex-desktop, deepseek |
| **aim-static-site** | Performance-first static launch sites + 320px Playwright QA + Cloudflare Pages deploy | agy, grok, opencode, codex, codex-desktop, deepseek |
| **aim-grok-context** | aim-grok vessel context | **grok only** |
| **aim-bwrap-forge** | bubblewrap sandbox forge + optional tmux isolation (POSIX) | agy, grok, opencode, codex |
| **aim-mega-guide** | Single-source Mega Guide / SOP from long-form transcript | agy, grok, opencode, deepseek |
| **aim-mega-article** | Multi-source B2B Mega Article (3–5 videos, inline data citations, 3 graphics, Day-Zero Intercept) | agy, grok, opencode, deepseek |

Vessel-specific context overrides (installed automatically by their vessel manifest): **`aim-dsh-context`** (`vessels/deepseek/skills/`) and **`aim-codex-context`** (`vessels/codex-desktop/skills/`). Full catalog: [`registry/skills.yaml`](registry/skills.yaml).

### Multi-vessel compatibility (Grok + AGY + DeepSeek + Codex Desktop)

- Host-specific tools and OS launchers are documented **side by side** (e.g. `./aim` vs `.\aim.cmd`, Grok `search_replace` / `write`, AGY `replace_file_content` / `write_to_file`, DSH `edit` / `write`, and Codex Desktop `functions.apply_patch` / `mcp__aim_mail__aim_mail`).
- **Do not** strip AGY paths or tool names when improving compatibility for other vessels.
- Policies & matrices: [`docs/VESSEL_DUAL_COMPAT.md`](docs/VESSEL_DUAL_COMPAT.md) and [`docs/CODEX_WINDOWS.md`](docs/CODEX_WINDOWS.md).

### Tests

```bash
python3 -m unittest tests.test_skill_compat -v
```

Guards: valid frontmatter, portable paths & redaction (no machine-local homes or private emails/handles), anti-`Escape` handoff checks, dual tools where required, registry/manifest parity, and cross-platform install smoke across all vessels.

---

## Companion skills (other repos)

First-class A.I.M. skills whose code lives with the tool. `install.{sh,ps1,py}` here does **not** copy them — clone the companion, then install as that repo documents.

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

1. **Global Base (`skills/`)**: All tool skills default to this directory. If a skill's instructions apply across harnesses (using dual POSIX `./aim` + Windows `.\aim.cmd` blocks where needed), it lives here.
2. **Vessel Overrides (`vessels/<cli>/skills/`)**: If a specific vessel requires uniquely tailored mechanics (e.g., `aim-handoff` needing different blackbox/baton commands on Windows Codex Desktop vs POSIX `tmux`), a vessel-specific override is placed here.

When executing `scripts/install.{sh,ps1,py}`, the installer checks for a vessel-specific override first and falls back to the universal global skill.

---

## Layout

```text
skills/                      # library skill bodies (source of truth, global base)
vessels/<cli>/manifest.txt   # pack per host CLI/IDE
vessels/<cli>/skills/        # vessel-specific skill overrides (takes precedence)
scripts/install.{sh,ps1,py}  # symlink or copy library skills into a vessel
registry/skills.yaml         # catalog + companion pointers
docs/COMPANIONS.md           # companion install notes
docs/VESSEL_DUAL_COMPAT.md   # multi-vessel dual-compat rules
docs/CODEX_WINDOWS.md        # Codex CLI (POSIX) vs Codex Desktop (Windows 11) matrix
tests/test_skill_compat.py   # portability, redaction + install smoke
```

---

## Vessels

| Vessel | Host CLI / App | Typical skills path |
|--------|----------------|---------------------|
| **agy** | Antigravity CLI / Desktop | `<project>/.gemini/skills/`, `~/.gemini/antigravity-cli/skills/` (POSIX), or `$HOME\.gemini\config\skills` (Windows) |
| **grok** | Grok CLI | `<project>/.grok/skills/` or `~/.grok/skills/` |
| **opencode** | OpenCode | `~/.config/opencode/skills/` (global, recommended) or `<project>/.opencode/skills/` (+ sibling `commands/*.md` slash wrappers) |
| **codex** | Codex CLI (POSIX / WSL2) | `~/.agents/skills/` or `<project>/.agents/skills/` |
| **codex-desktop** | OpenAI Codex Desktop on Windows 11 (`ChatGPT.exe`, aliases: `codex-win`, `codex-app`) | `$HOME\.codex\skills` (`%USERPROFILE%\.codex\skills` `/skills` catalog) or `.\.codex\skills` / `.\.agents\skills` |
| **deepseek** | DeepSeek Harness Desktop/CLI (`dsh`) | `$DSH_HOME/skills` (default `~/.dsh/skills/`) or `<project>/.dsh/skills/` (project overrides win) |

> **OpenCode Skills vs. Slash Commands:** OpenCode loads `SKILL.md` files (`~/.config/opencode/skills/` or `.opencode/skills/`, inspectable via `opencode debug skill`) separately from `/` TUI slash commands (`~/.config/opencode/commands/*.md` or `.opencode/commands/*.md`). Running `install.sh` / `install.ps1` / `install.py` with `--vessel opencode` automatically generates thin `/aim-*` command wrappers (plus `/aim <skill-id>`) in the sibling `commands/` directory for all skills in `<dest>` so `/aim-handoff`, `/aim-memory-wiki`, `/aim-mail`, etc. work directly in OpenCode's `/` menu. Note that `~/.config/opencode/` is OpenCode's global config root (`opencode debug paths`), distinct from the `~/.opencode/` binary install directory.

### OpenAI Codex Desktop on Windows 11 (`codex-desktop`)

Do **not** install the POSIX `codex` pack (`aim-bwrap-forge` + `tmux` `aim-handoff`) into native Windows 11 Codex Desktop (`ChatGPT.exe` / MSIX `OpenAI.Codex`). Use `--vessel codex-desktop` (`-Vessel codex-desktop`), which installs **`aim-codex-context`**, the Windows-native **`aim-handoff`** override (`.\aim.cmd codex-blackbox` + PowerShell atomic push + A-Mail), and 9 cross-platform skills into `%USERPROFILE%\.codex\skills` (`$HOME\.codex\skills`) or `.\.agents\skills`:

- **Invoke skills** with `$<skill-id>` (e.g. `$aim-handoff`, `$aim-mail`, `$aim-audit`) or via `/skills` (open `/skills` or start a **New thread** after installing to reload).
- **Host-plane A-Mail:** Configure `amail install-hooks --harness codex --agent codex` so turns call `mcp__aim_mail__aim_mail` outside Codex's restricted Win32 `.sandbox`.
- Full compatibility matrix: [`docs/CODEX_WINDOWS.md`](docs/CODEX_WINDOWS.md).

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

1. **No absolute home-directory paths** and **no machine usernames** in skills, install scripts, or docs. Use `$HOME`, `%USERPROFILE%`, `~`, `$PROJECT_ROOT`, or relative paths.  
2. **Public library only** — proprietary vertical playbooks and personal emails stay out of this repo.  
3. **Skill body in-repo** or don’t list it as `type: library`.  
4. **Companions** install from their own repos after clone.  
5. **Dual vessel** — improvements for one vessel must preserve other hosts' tool names/paths (or use an overlay). See [`docs/VESSEL_DUAL_COMPAT.md`](docs/VESSEL_DUAL_COMPAT.md).  
6. **Directory name = frontmatter `name`** (no `*.skill` suffixes).  

---

<!-- AIM_ECOSYSTEM_START -->
### 🧬 The A.I.M. Ecosystem

Modular A.I.M. (Actual Intelligent Memory) repositories. **Shared exoskeleton & memory engine: [aim-joshua](https://github.com/BrianV1981/aim-joshua)** · **Daily-driver cockpit: [aim-connect](https://github.com/BrianV1981/aim-connect).**

**Core engine & vessels (CLI / desktop hosts):**
- **[aim-joshua](https://github.com/BrianV1981/aim-joshua)** — Universal CLI-agnostic repository exoskeleton (`joshua_os/`, `./aim` & `.\aim.cmd`, shared LanceDB hybrid memory, `memory-wiki/`, `HANDOFF.md`, SQLite FTS5 session vault, GitOps worktrees). *Flagship.*
- **[aim-grok](https://github.com/BrianV1981/aim-grok)** — Grok CLI vessel adaptation.
- **[aim-opencode](https://github.com/BrianV1981/aim-opencode)** — OpenCode CLI vessel.
- **[aim-codex](https://github.com/BrianV1981/aim-codex)** — OpenAI Codex CLI / Desktop vessel overlays.

**Tools & workspaces:**
- **[aim-connect](https://github.com/BrianV1981/aim-connect)** — Self-hosted remote workspace web UI (`tmux` panes + browser split-pane cockpit).
- **[aim-tmux-dashboard](https://github.com/BrianV1981/aim-tmux-dashboard)** — Terminal multi-session monitor.
- **[aim-browser](https://github.com/BrianV1981/aim-browser)** — Headed Chromium CDP engine + browser **skill suite**.
- **[aim-google](https://github.com/BrianV1981/aim-google)** — Google Workspace CLI (Gmail, Drive, Calendar, …).
- **[aim-flight-recorder](https://github.com/BrianV1981/aim-flight-recorder)** — Forensic Markdown session extractor (AGY + Grok).
- **[aim-skill-library](https://github.com/BrianV1981/aim-skill-library)** — **This repo** — shareable **tool skills** (A-Mail, calc, memory, handoff, audit, …) + companion index.

**DNA, comms & lore:**
- **[aim-coagents](https://github.com/BrianV1981/aim-coagents)** — DNA bank: **personas** (roles) + **blueprints** (sovereign co-agents).
- **[aim-knowledge](https://github.com/BrianV1981/aim-knowledge)** — Public Obsidian vault / deep-lore archive.
- **[aim-mailbox](https://github.com/BrianV1981/aim-mailbox)** — **A-Mail** (`amail` / `aim-mail`): canonical cross-OS Maildir post office & wake dispatcher across Linux, WSL2, macOS, and Windows 11 (`tmux`, Antigravity Desktop Sidecar, DeepSeek Harness `dsh`, OpenAI Codex Desktop).

**Deprecated / archived:**
- **[aim-agy](https://github.com/BrianV1981/aim-agy)** / **[aim](https://github.com/BrianV1981/aim)** — Earlier single-harness framework lines superseded by **[aim-joshua](https://github.com/BrianV1981/aim-joshua)**.
- **[aim-swarm](https://github.com/BrianV1981/aim-swarm)** — Legacy Python swarm factory → use **aim-coagents** + **aim-mailbox**.
<!-- AIM_ECOSYSTEM_END -->
