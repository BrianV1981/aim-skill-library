---
name: aim-calc
description: >
  Stateful scientific calculator for agents. Use for expressions, variables, and
  unit-aware math instead of mental arithmetic. Slash: /aim-calc.
---

# aim-calc

**Do not** compute non-trivial math from model weights. Use this skill.

Evaluates deterministic Python expressions; keeps variables across calls; supports units via `pint` (`u`).

## Run

From a context where the skill is installed (pick the path for your vessel):

**POSIX (`bash` — Linux, WSL2, macOS):**

```bash
# library checkout (before install)
python3 skills/aim-calc/scripts/aim_calc.py "<expression>"

# after vessel install — Grok
python3 "$PROJECT_ROOT/.grok/skills/aim-calc/scripts/aim_calc.py" "<expression>"
# or user-global: ~/.grok/skills/aim-calc/scripts/aim_calc.py

# after vessel install — AGY / Antigravity
python3 "$PROJECT_ROOT/.gemini/skills/aim-calc/scripts/aim_calc.py" "<expression>"

# after vessel install — Codex CLI / shared .agents
python3 "$PROJECT_ROOT/.agents/skills/aim-calc/scripts/aim_calc.py" "<expression>"
```

**Windows (`PowerShell` — Codex Desktop, DSH, AGY, OpenCode):**

```powershell
# Codex Desktop user-global (%USERPROFILE%\.codex\skills) or project (.codex/skills | .agents/skills)
python "$HOME\.codex\skills\aim-calc\scripts\aim_calc.py" "<expression>"
python ".\.codex\skills\aim-calc\scripts\aim_calc.py" "<expression>"
python ".\.agents\skills\aim-calc\scripts\aim_calc.py" "<expression>"

# DeepSeek Harness (dsh) / Antigravity 2.0
python "$HOME\.dsh\skills\aim-calc\scripts\aim_calc.py" "<expression>"
python "$HOME\.gemini\config\skills\aim-calc\scripts\aim_calc.py" "<expression>"
```

*(On Windows, use `python` or `py -3` — never invoke bare `python3`, which hits the Microsoft Store stub `rc=9009`.)*

Optional dependency: `pint` for unit-aware math (`u`). Output is JSON (success/error, values, messages).

## Examples

```bash
# Basic
python …/aim_calc.py "sqrt(398600 / 6678.0)"

# Assign (persists in .calc_state.json)
python …/aim_calc.py "v_leo = sqrt(398600 / 6678.0)"

# Reuse variables
python …/aim_calc.py "burn1 = v_tp - v_leo"

# Units
python …/aim_calc.py "speed = 12 * u.meter / u.second"
python …/aim_calc.py "distance = speed * (2 * u.minute)"
python …/aim_calc.py "distance.to(u.km)"
```

State files (`.calc_state.json`, `.calc_audit.log`) are local to the working directory — do not commit them unless the Operator wants them tracked.
