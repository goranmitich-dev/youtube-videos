# Runs scripts/runpod.py with the base Python (the one .venv-whisperx was made from), so it works on both Windows PCs.
#   .\scripts\runpod.ps1 set-key      the owner stores the RunPod API key (typed hidden, saved outside the project)
#   .\scripts\runpod.ps1 check        see scripts/runpod.py for the rest
$root = Split-Path -Parent $PSScriptRoot
$cfg = Join-Path $root ".venv-whisperx\pyvenv.cfg"
$py = $null
if (Test-Path $cfg) {
    $line = Get-Content $cfg | Where-Object { $_ -match '^\s*home\s*=' } | Select-Object -First 1
    if ($line) { $py = Join-Path (($line -split '=', 2)[1].Trim()) "python.exe" }
}
if (-not $py -or -not (Test-Path $py)) { Write-Error "Base Python not found (looked in $cfg)."; exit 1 }
& $py (Join-Path $PSScriptRoot "runpod.py") @args
exit $LASTEXITCODE
