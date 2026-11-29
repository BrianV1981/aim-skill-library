---
name: aim-export-cartridge
description: >
  Export A.I.M. knowledge into a portable DataJack cartridge (.engram / parquet
  exchange). Use when packaging knowledge for backup or P2P share. Slash:
  /aim-export-cartridge. Modernized for joshua_os plugins/datajack.
---

# aim-export-cartridge

## CLI Path

**POSIX (`bash` — Linux, WSL2, macOS):**

```bash
AIM_OS="${PROJECT_ROOT:-$PWD}/joshua_os"
PY="$AIM_OS/venv/bin/python3"
EXCHANGE="$AIM_OS/.aim_core/plugins/datajack/aim_exchange.py"
```

**Windows (`PowerShell` — Codex Desktop, DSH, AGY, OpenCode):**

```powershell
$ProjRoot = if ($env:PROJECT_ROOT) { $env:PROJECT_ROOT } else { $PWD.Path }
$AimOs = Join-Path $ProjRoot "joshua_os"
$Py = Join-Path $AimOs "venv\Scripts\python.exe"
$Exchange = Join-Path $AimOs ".aim_core\plugins\datajack\aim_exchange.py"
```

*(Never invoke bare `python3` on Windows — it hits the Microsoft Store alias stub `rc=9009`.)*

## Export

**POSIX:**

```bash
# keyword filter + output name
"$PY" "$EXCHANGE" export "<keyword>" --out "${TMPDIR:-/tmp}/<name>.engram"

# or via the project launcher router:
./aim exchange
./aim bake <docs_dir> --out "archive/cartridges/<name>.parquet"
```

**Windows (`PowerShell`):**

```powershell
# keyword filter + output name
& $Py $Exchange export "<keyword>" --out (Join-Path $env:TEMP "<name>.engram")

# or via the project batch launcher (bypasses ExecutionPolicy):
.\aim.cmd exchange
.\aim.cmd bake <docs_dir> --out "archive\cartridges\<name>.parquet"
```

## Rules

1. Confirm keyword scope with the Operator before large exports.
2. Write outputs under `<project>/archive/cartridges/` or a temporary directory (`${TMPDIR:-/tmp}/` on POSIX, `$env:TEMP\` on Windows) — do not dump into repo root.
3. Report resulting path and stderr if export fails.
4. Companion bake for docs cartridges: `./aim bake` / `.\aim.cmd bake` (`aim_bake.py`) when compiling a documentation directory (`docs/` or `memory-wiki/`) into a `.parquet` ROM cartridge.
