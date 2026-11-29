---
name: aim-handoff
description: >
  Windows-native Engineering Handoff for OpenAI Codex Desktop (`codex-desktop`):
  structure `HANDOFF.md` to the gold-standard numbered template (sections 0–9),
  update in place via `functions.apply_patch`, seal `codex-blackbox` via `.\aim.cmd`,
  push atomically via PowerShell, and pass the baton via A-Mail or a fresh Codex thread.
---

# `aim-handoff` (Windows 11 Codex Desktop)

> **MANDATE:** Execute a one-command end-of-session closeout on Windows 11 Codex Desktop: verify and ingest any unlogged session work into `memory-wiki/` (Step 1), surgically update `HANDOFF.md` using `functions.apply_patch`, seal the thread via `.\aim.cmd codex-blackbox`, commit & push `memory-wiki/` and `HANDOFF.md` directly to `origin/main` via PowerShell with zero confirmation prompts, and coordinate peer handoffs via `mcp__aim_mail__aim_mail` or a fresh Codex Desktop thread.

## Relationship to Other Skills

| Skill | Role |
|-------|------|
| **`aim-memory-wiki`** | **Mid-session "Save Game"** — fast autonomous checkpoint into `memory-wiki/` without ending the thread |
| **`aim-handoff`** (this) | **End-of-session closeout** — auto-includes any `memory-wiki/` delta + updates `HANDOFF.md` + seals blackbox + pushes to `origin/main` |

---

## 0. Step 1 — Idempotent Auto-Wiki Delta Check (MANDATORY)

Before touching `HANDOFF.md`, inspect `memory-wiki/log.md`:
1. **If work or architectural decisions occurred since the last `$aim-memory-wiki`** (or `$aim-memory-wiki` was not run during this thread): synthesize the session's discoveries, decisions, and milestones into `memory-wiki/index.md`, `memory-wiki/log.md`, and `memory-wiki/pages/*.md` using `functions.apply_patch` (and run `if (Test-Path .\aim.cmd) { .\aim.cmd index }` if LanceDB is active) as Step 1 of this handoff.
2. **If `memory-wiki/` is already current for the thread:** skip straight to updating `HANDOFF.md`.

---

## 1. Core Philosophy

1. **UPDATE, do not decapitate.** If `HANDOFF.md` exists, **surgically update** it in place. Preserve overarching context and append YOUR new accomplishments into Section 0. Never delete, prune, or compress historical table entries from prior sessions.
2. **Wiki first.** Long-term architecture and decisions belong in `memory-wiki/` via `aim-memory-wiki`. `HANDOFF.md` is the tactical relay baton, not a second wiki.
3. **No guesses.** Unknown → write `UNKNOWN`. Proven → path, SHA, issue #, command, count.
4. **No forced architecture.** Do not invent `docs/` trees or roadmaps the Operator did not provide.
5. **Surgical Edits Required:** Always use `functions.apply_patch` for targeted hunks when updating `HANDOFF.md`. Overwriting the entire file from scratch via shell redirection is forbidden.

---

## 2. Gold-Standard Template (Sections 0–9)

Canonical shape: numbered sections **0–9** in `HANDOFF.md` (using the project's existing handoff filename if present; otherwise `HANDOFF.md`). Mission-specific titles may specialize, but the **numbers and roles must remain**:

```markdown
# [Project Name] — Engineering Handoff

> **Updated:** [Timestamp]
> **Updated by:** [Codex Desktop / thread id]
> **Priority Mission:** [One-line goal]
> **Operator:** [Operator Name] (`@github-handle` / `operator@example.com` — use configured project contact; never invent an email)

---

## 0. COMPLETED WORK (DO NOT REVISIT)
| Session | Work | Status |
|---------|------|--------|
| [id] | [brief] | ✅ RESOLVED |

*(Keep clean and consolidated. Point to wiki/issues for deep history — do not re-audit.)*

---

## 1. PROJECT IDENTITY
*(1–3 sentences: what the system is, prod vs local, repo root. Bullet key envs/URLs.)*

### Your Knowledge Base
*(Paths to `memory-wiki/index.md` + 3–5 critical pages/docs.)*

---

## 2. YOUR MISSION: [TITLE]
*(Overarching goal for the incoming thread.)*

### Execution Queue (in order)
#### 1️⃣ [Task]
**Problem:** …
**Fix:** …
**Key files:** [paths]

---

## 3. DETAILED ANALYSIS / BREAKDOWN
*(Mission-specific depth: module-by-module, system-by-system, or risk-ordered breakdown.)*

---

## 4. IMPLEMENTATION STRATEGY
*(Ordered approach, tiers, pass structure, tests expected.)*

---

## 5. THE CRITICAL TRAPS & WARNINGS
> **⚠️ EPISTEMIC / OPERATIONAL WARNINGS**
*(Top landmines — e.g. Windows `.sandbox` confinement, `python3` Store stub `rc=9009`, wrong env files, destructive git habits.)*

---

## 6. KEY PATHS
*(5–15 paths grouped by concern: infra, targets of the mission, config.)*

---

## 7. THE FULL PICTURE / WHAT COMES AFTER
*(Dependency graph or short roadmap after the priority mission.)*

---

## 8. OPERATOR PREFERENCES
*(Boundaries: do/don't, proof standards, multi-agent coordination, push discipline.)*

---

## 9. IMMEDIATE NEXT STEPS
1. …
2. … *(Imperative, ordered, first PowerShell command the incoming thread should run.)*
```

### Section Count Note
The gold standard is **sections 0–9** (ten numbered blocks), matching `HANDOFF.md`. Older drafts used a shorter 0–6 skeleton; **prefer 0–9** for full cross-session coherence. Do not drop §3–§4 or §7 when the mission is non-trivial.

---

## 3. Update Rules (Anti-Bloat)

1. **Append, Never Delete:** Move finished items into **§0** with a one-line status while keeping prior session rows intact.
2. Rewrite **§2 / §9** for the *next* agent — more detail on the future than on the past.
3. Prefer editing the existing handoff path the project already uses.
4. After structural facts change, ensure **`aim-memory-wiki`** is updated in the same closeout.

---

## 4. Blackbox Ingestion (Mandatory Pre-Handoff)

Before pushing `HANDOFF.md` or closing out the thread, seal the current Codex rollout transcript into the project's Blackbox Vault via PowerShell (`functions.exec_command`):

```powershell
if (Test-Path .\aim.cmd) {
    .\aim.cmd codex-blackbox --session-id "<current-thread-uuid>"
}
```

> **⚠️ NON-FATAL KEY WARNING:** The blackbox vault uses a headless key fallback. If it reports a missing keyring or vault warning, do NOT abort the handoff — proceed normally.

---

## 5. Windows Baton Pass (Fresh Codex Thread or A-Mail)

Native Windows 11 Codex Desktop does not use POSIX terminal multiplexers:

1. Leave the updated `HANDOFF.md` committed at the repository root.
2. **To continue in Codex Desktop:** Instruct the Operator to click **New thread** in the same workspace and prompt: `Read HANDOFF.md and continue`.
3. **To hand off or report to an existing peer agent across Windows 11 or WSL2:** Invoke the Host-plane **`mcp__aim_mail__aim_mail`** tool (`subcommand: "send"` with `--operator-approved` or `subcommand: "reply"` on an active inbound thread, attaching `--ref HANDOFF.md`).

---

## 6. Triggers

Triggers: `$aim-handoff`, handoff, baton, reincarnation doc, `HANDOFF.md`, session transfer.

Default filename preference: use the project's existing handoff file if present; else `HANDOFF.md` at repository root.

---

## 7. Finalization & Direct-to-`main` Atomic Push (PowerShell, ZERO PROMPTS)

`memory-wiki/**` and `HANDOFF.md` are living OS memory state exempt from GitHub Issues and worktrees. After updating `memory-wiki/` (if needed), updating `HANDOFF.md`, and running `.\aim.cmd codex-blackbox`, execute from the repository root via `functions.exec_command` with **zero confirmation prompts**:

```powershell
git add memory-wiki/ HANDOFF.md
git diff --cached --quiet
if ($LASTEXITCODE -ne 0) {
    git commit -m "docs(handoff): update memory-wiki and HANDOFF.md for session closeout"
}
git pull --rebase --autostash origin main
git push origin main
```

1. **Surgical Path-Scoped Staging Only:** Never run `git add .` or `git commit -a`. Stage only `memory-wiki/` and `HANDOFF.md` (or the project's existing handoff filename).
2. **Zero Friction:** Do NOT open a GitHub Issue, do NOT spawn a worktree, and do NOT ask the Operator for permission to commit or push.
3. **Share a Link:** Provide a clickable link to `HANDOFF.md` in your final response.
