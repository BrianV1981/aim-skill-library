---
name: aim-memory-search
description: >
  Hybrid search of A.I.M. Engram / LanceDB via the local aim CLI on any vessel
  (agy, grok, opencode, codex, dsh). Use for project history and factual recall.
  Slash: /aim-memory-search.
---

# aim-memory-search

From the project root.

**POSIX (agy / grok / opencode / codex / dsh on Linux, WSL, macOS):**

```bash
./aim map
./aim search "<query>"
./aim search "<query>" --top-k 10
./aim search "<snippet>" --full
./aim wiki search "<query>"
```

**Windows (dsh desktop, agy, codex, opencode):**

```powershell
.\aim.cmd map
.\aim.cmd search "<query>"
.\aim.cmd search "<query>" --top-k 10
.\aim.cmd search "<snippet>" --full
.\aim.cmd wiki search "<query>"
```

`aim.ps1` is equivalent where script execution is allowed; `aim.cmd` avoids
PowerShell execution-policy prompts.

Prefer `map` before open-ended exploration. If nothing is found, say so — do not invent Engram facts.
