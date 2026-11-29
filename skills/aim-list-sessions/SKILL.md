---
name: aim-list-sessions
description: >
  List indexed knowledge / recent work via the aim CLI (map, doctor) on any vessel
  (agy, grok, opencode, codex, dsh). Slash: /aim-list-sessions.
---

# aim-list-sessions

From the project root.

**POSIX:**

```bash
cd "$PROJECT_ROOT"
./aim map
./aim doctor
```

**Windows:**

```powershell
Set-Location $PROJECT_ROOT
.\aim.cmd map
.\aim.cmd doctor
```

Also: `git log --oneline -20` for code history. Host transcript locations are per vessel —
`~/.grok/sessions/` (Grok), `~/.gemini/...` (AGY), DSH session data under `~/.dsh/` —
prefer `./aim sessions` / `./aim search-sessions` for a portable, project-scoped view.
