---
name: aim-handoff
description: >
  Ephemeral context handoff: structure Engineering Handoff docs to the gold-standard
  numbered template (HANDOFF style), update in place, optional Tmux baton pass
  to a fresh vessel session.
---

# `aim-handoff`

> **MANDATE:** Execute a one-command end-of-session closeout: automatically verify and ingest any unlogged session work into `memory-wiki/` (Step 1), surgically update the standardized Engineering Handoff document (`HANDOFF.md`), commit & push both directly to `origin/main` with zero confirmation prompts, and optionally pass the baton into a fresh agent via tmux.

## Relationship to other skills

| Skill | Role |
|-------|------|
| **`aim-memory-wiki`** | **Mid-session "Save Game"** — fast (~15s) autonomous checkpoint into `memory-wiki/` without ending the session |
| **`aim-handoff`** (this) | **End-of-session closeout** — auto-includes any `memory-wiki/` delta + updates `HANDOFF.md` + pushes both to `origin/main` |
| **`aim-precompact-handoff`** | **Safeguard** — Grok context-window guard; forces a handoff *before* auto-compact destroys context |

Do not confuse precompact (when/why to write under token pressure) with this skill
(what the handoff document must look like).

---

## 0. Step 1 — Idempotent Auto-Wiki Delta Check (MANDATORY)

Before touching `HANDOFF.md`, you MUST inspect `memory-wiki/log.md`:
1. **If work or architectural decisions occurred since the last `/aim-memory-wiki`** (or `/aim-memory-wiki` was not run during this session): automatically synthesize the session's discoveries, decisions, and milestones into `memory-wiki/index.md`, `memory-wiki/log.md`, and `memory-wiki/pages/*.md` (and run `./aim index` if LanceDB is active) as Step 1 of this handoff.
2. **If `memory-wiki/` is already current for the session:** skip straight to updating `HANDOFF.md`.

---

## 1. Core philosophy

1. **UPDATE, do not decapitate.** If `HANDOFF.md` exists, you must **surgically update** it. Preserve overarching context. When told to "consolidate completed work", this means appending YOUR new accomplishments into Section 0. It is STRICTLY FORBIDDEN to delete, prune, or compress older historical entries from previous agents.
2. **Wiki first.** Long-term architecture and decisions belong in `memory-wiki/` via `aim-memory-wiki`. The handoff is the relay baton, not a second wiki.
3. **No guesses.** Unknown → write `UNKNOWN`. Proven → path, SHA, issue #, command, count.
4. **No forced architecture.** Do not invent `docs/` trees or roadmaps the Operator did not provide.
5. **Surgical Edits Required:** You MUST use surgical line-by-line file edit tools (e.g. `replace_file_content` / `edit_file`) to update the handoff. Generating the entire file from scratch (e.g. using `write_to_file` with Overwrite) is strictly forbidden as it leads to accidental data loss.

---

## 2. Gold-standard template (numbered sections)

Canonical shape: gold-standard Engineering Handoff with numbered sections **0–9**
(using the project's existing handoff filename if present; otherwise `HANDOFF.md`).

When instructed to prepare a handoff, generate or **update** a structured markdown file
(e.g. `HANDOFF.md`) with **all** of the following
sections. Mission-specific titles may specialize (e.g. “MODULE-BY-MODULE ANALYSIS FOR #173”)
but the **numbers and roles must remain**:

```markdown
# [Project Name] — Engineering Handoff

> **Updated:** [Timestamp]
> **Updated by:** [Session / vessel id]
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
*(1–3 sentences: what the system is, prod vs local, monorepo root. Bullet key envs/URLs.)*

### Your Knowledge Base
*(Absolute paths to memory-wiki index + 3–5 critical pages/docs.)*

---

## 2. YOUR MISSION: [TITLE]
*(Overarching goal for the *incoming* session.)*

### Execution Queue (in order)
#### 1️⃣ [Task]
**Problem:** …
**Fix:** …
**Key files:** [absolute paths]

---

## 3. DETAILED ANALYSIS / BREAKDOWN
*(Mission-specific depth: module-by-module, system-by-system, or risk-ordered breakdown.
Expand freely; this is where complexity lives so §2 stays scannable.)*

---

## 4. IMPLEMENTATION STRATEGY
*(Ordered approach, tiers, pass structure, tests expected. How to attack §2/§3 without thrash.)*

---

## 5. THE CRITICAL TRAPS & WARNINGS
> **⚠️ EPISTEMIC / OPERATIONAL WARNINGS**
*(Top landmines — e.g. Vercel vs local, wrong env files, destructive git habits.)*

---

## 6. KEY PATHS
*(5–15 absolute paths grouped by concern: infra, targets of the mission, config.)*

---

## 7. THE FULL PICTURE / WHAT COMES AFTER
*(Dependency graph or short roadmap after the priority mission. Parallel quick wins table OK.)*

---

## 8. OPERATOR PREFERENCES
*(Boundaries: do/don't, proof standards, multi-agent coordination, push discipline.)*

---

## 9. IMMEDIATE NEXT STEPS
1. …
2. … *(Imperative, ordered, first command the incoming agent should run.)*
```

### Section count note
The gold standard is **sections 0–9** (ten numbered blocks), matching `HANDOFF.md`.
Older drafts used a shorter 0–6 skeleton; **prefer 0–9** for full cross-session coherence.
Do not drop §3–§4 or §7 when the mission is non-trivial.

---

## 3. Update rules (anti-bloat)

1. Move finished items into **§0** with one-line status; strip stale “still open” prose.
2. Rewrite **§2 / §9** for the *next* agent — more detail on the future than on the past.
3. Prefer editing the existing handoff path the project already uses.
4. After structural facts change, also run **`aim-memory-wiki`** so the wiki stays the long-term store.

---

## 4. Verified In-Place Session Relay (`./aim relay`, `#216`)

When rotating into a fresh session (either requested by the Operator or to reset an aging OAuth context window without compaction loss), **NEVER** spawn random `${CURRENT_SESSION}-<rand>` orphan `tmux` sessions (which break `aim-connect` and `amail` bindings) and **NEVER** run blind `sleep` + `send-keys` scripts.

Instead, after pushing `memory-wiki/` and `HANDOFF.md` in §6, invoke the verified 5-stage state machine as the **final command of your turn** and immediately stop calling tools:

```bash
# Preview pre-flight validation & derived ticket-tagged titles (optional):
./aim relay --dry-run --json

# Launch verified in-place session rotation (seals Blackbox, titles outgoing session with ticket #s,
# detaches supervisor, waits for 2 consecutive idle checks, sends /new or /clear with post-reset proof
# & retries, pins HANDOFF.md directly at Turn 1 with Enter-retry, and titles incoming session):
./aim relay --json
```

- **Fail-Closed Safety:** `./aim relay` aborts (`rc=2`) if the foreground pane dropped to a raw shell (`bash`/`zsh`/`pwsh`), aborts before pasting if `/new` fails verification, retries swallowed `Enter` submissions automatically, and writes an auditable receipt to `joshua_os/archive/relay/last_relay.json` (`./aim relay status --json`).
- **Turn-1 Pinned Digest Rule:** When booting on a Turn-1 pinned `HANDOFF.md`, reply with a compact `<=10`-line **Pinned Mission Digest** (Active Tickets, Priority Goal, `§5` Critical Traps Acknowledged, First Action) — never echo all `16 KB` back verbatim.
- **Messaging an *existing* peer session:** Always use A-Mail (`amail` / `aim-mail`), never raw `tmux send-keys`.

---

## 5. Slash / triggers

Triggers: handoff, baton, reincarnation doc, `HANDOFF.md`, `HANDOFF`, session transfer.

Default filename preference: use the project’s existing handoff file if present; else `HANDOFF.md` at vessel/project root.

## 6. Finalization, Blackbox Seal & Direct-to-`main` Atomic Push (ZERO PROMPTS)

`memory-wiki/**` and `HANDOFF.md` are living OS memory state exempt from GitHub Issues and worktrees. After updating `memory-wiki/` (if needed) and `HANDOFF.md`, you MUST immediately seal the session into the project's Blackbox + Session History DB and push `memory-wiki/` and `HANDOFF.md` from the repository root with **zero confirmation prompts**:

```bash
# 1. Seal the current session into <project>/archive/.raw_jsonl_blackbox/ and index into joshua_os/archive/history.db
if [ -x "./aim" ]; then
  ./aim agy-blackbox --session-id "<current_conversation_uuid>"
fi

# 2. Stage and push living memory state directly to origin/main
git add memory-wiki/ HANDOFF.md
git diff --cached --quiet || git commit -m "docs(handoff): update memory-wiki and HANDOFF.md for session closeout"
git pull --rebase --autostash origin main
git push origin main
```

1. **Mandatory Blackbox + Session Notebook Seal:** Always run `./aim agy-blackbox --session-id <current_conversation_uuid>` so the session is encrypted into `archive/.raw_jsonl_blackbox/` and indexed into `joshua_os/archive/history.db` for `/aim-sessions` and `./aim recall`.
2. **Surgical Path-Scoped Staging Only:** Never run `git add .` or `git commit -a`. Stage only `memory-wiki/` and `HANDOFF.md` (or the project's existing handoff filename).
3. **Zero Friction:** Do NOT open a GitHub Issue, do NOT spawn a worktree, and do NOT ask the Operator for permission to commit or push.
4. **Share a Link:** You MUST provide a clickable markdown link to the final file in your chat response (e.g., `[HANDOFF.md](file:///absolute/path/to/HANDOFF.md)`).
