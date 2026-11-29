# Install library skills into a vessel skills directory on Windows 10/11 (PowerShell 5.1 / pwsh 7+).
# Usage:
#   .\scripts\install.ps1 -Vessel agy -Dest "$HOME\.gemini\config\skills"
#   .\scripts\install.ps1 -Vessel opencode -Dest "$HOME\.config\opencode\skills"
#   .\scripts\install.ps1 -Vessel codex-desktop -Scope User -Mode copy
#   .\scripts\install.ps1 -Vessel codex-desktop -Scope Project -Mode copy
#   .\scripts\install.ps1 -Vessel codex -Dest "$HOME\.agents\skills" -Mode copy
#   .\scripts\install.ps1 -Vessel deepseek -Dest "$HOME\.dsh\skills" -Mode copy

param(
    [Parameter(Mandatory = $true)]
    [ValidateSet("agy", "grok", "opencode", "codex", "codex-desktop", "codex-win", "codex-app", "deepseek", "dsh", "deepseek-harness")]
    [string]$Vessel,

    [string]$Dest = "",

    [ValidateSet("", "User", "Project", "user", "project")]
    [string]$Scope = "",

    [ValidateSet("auto", "copy", "symlink")]
    [string]$Mode = "copy",

    [string]$CommandsDest = "",

    [switch]$NoCommands
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$InstallPy = Join-Path $ScriptDir "install.py"

if ([string]::IsNullOrWhiteSpace($Dest) -and [string]::IsNullOrWhiteSpace($Scope)) {
    Write-Error "Provide either -Dest <path> or -Scope User|Project."
    exit 1
}

$CliArgs = @("--vessel", $Vessel, "--mode", $Mode)
if (-not [string]::IsNullOrWhiteSpace($Dest)) {
    $CliArgs += @("--dest", $Dest)
}
if (-not [string]::IsNullOrWhiteSpace($Scope)) {
    $CliArgs += @("--scope", $Scope.ToLowerInvariant())
}
if ($CommandsDest -ne "") {
    $CliArgs += @("--commands-dest", $CommandsDest)
}
if ($NoCommands) {
    $CliArgs += "--no-commands"
}

$ProbeCode = "import sys; raise SystemExit(0 if sys.version_info >= (3, 8) else 1)"

# Prefer direct `python` first, then `py -3` (explicit literal `-3` without array-splatting,
# avoiding the Windows PowerShell 5.1 `- 3` stdin hang in #22), then `python3`.
foreach ($exe in @("python", "python3")) {
    if (Get-Command $exe -ErrorAction SilentlyContinue) {
        $null | & $exe -c $ProbeCode 2>$null
        if ($LASTEXITCODE -eq 0) {
            $null | & $exe $InstallPy @CliArgs
            exit $LASTEXITCODE
        }
    }
}

if (Get-Command "py" -ErrorAction SilentlyContinue) {
    $null | & py -3 -c $ProbeCode 2>$null
    if ($LASTEXITCODE -eq 0) {
        $null | & py -3 $InstallPy @CliArgs
        exit $LASTEXITCODE
    }
}

Write-Error "Python 3.8+ is required on PATH to run scripts/install.py."
exit 1
