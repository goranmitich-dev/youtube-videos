# One-time setup of the YouTube video workspace on a Windows 10/11 (x64) PC.
# Installs Git, Node.js, Python 3.12, uv and ffmpeg with winget, gets the project
# from GitHub, installs its packages, whisperX and Remotion's browser.
# Safe to run again: it skips whatever is already there.
#
# Run in PowerShell (not as administrator is fine; winget asks when it needs to):
#   powershell -ExecutionPolicy Bypass -File .\setup-windows.ps1
# Optional: -Folder C:\path\to\youtube-videos   (default: %USERPROFILE%\youtube-videos)

param([string]$Folder = "$env:USERPROFILE\youtube-videos")
$ErrorActionPreference = "Stop"

function Step($msg) { Write-Host "`n== $msg" -ForegroundColor Cyan }
function Refresh-Path {
  $env:Path = [Environment]::GetEnvironmentVariable("Path", "Machine") + ";" +
              [Environment]::GetEnvironmentVariable("Path", "User")
}
function Install($id, $cmd) {
  if (Get-Command $cmd -ErrorAction SilentlyContinue) { Write-Host "$cmd already installed"; return }
  winget install --id $id -e --source winget --accept-package-agreements --accept-source-agreements
  Refresh-Path
}

if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
  throw "winget is missing. Install 'App Installer' from the Microsoft Store, then run this again."
}

Step "Tools"
Install "Git.Git"             "git"
Install "OpenJS.NodeJS.LTS"   "node"
Install "astral-sh.uv"        "uv"
Install "Gyan.FFmpeg"         "ffmpeg"
# Python 3.12 is what whisperX was set up with; uv finds it, or downloads it itself.
# (Windows PowerShell turns a redirected error message into a stop, so check the exit code instead.)
$ErrorActionPreference = "Continue"
uv python find 3.12 *> $null
$hasPython = ($LASTEXITCODE -eq 0)
$ErrorActionPreference = "Stop"
if (-not $hasPython) { uv python install 3.12 }

Step "Project"
if (Test-Path "$PSScriptRoot\package.json") { $Folder = $PSScriptRoot }
if (-not (Test-Path "$Folder\package.json")) {
  # A browser window may open to sign in to GitHub (the repository is yours).
  git clone https://github.com/goranmitich-dev/youtube-videos.git $Folder
}
Set-Location $Folder
git config core.autocrlf input   # keep the .sh scripts runnable in Git Bash
# A name and email for commits, so work done on this PC can be pushed (asked once).
if (-not (git config --global user.name))  { git config --global user.name  (Read-Host "Your name for git commits") }
if (-not (git config --global user.email)) { git config --global user.email (Read-Host "Your GitHub email for git commits") }

Step "Node packages (Remotion)"
if (-not (Test-Path "node_modules")) { npm ci --no-audit --no-fund }
npx remotion browser ensure      # downloads the headless Chrome Remotion renders with

Step "whisperX (transcription, runs on the CPU)"
if (-not (Test-Path ".venv-whisperx\Scripts\whisperx.exe")) {
  uv venv --python 3.12 .venv-whisperx
  $env:VIRTUAL_ENV = "$Folder\.venv-whisperx"
  uv pip install whisperx==3.8.6
}
$nltk = ".venv-whisperx\share\nltk_data\tokenizers"
if (-not (Test-Path "$nltk\punkt_tab")) {
  New-Item -ItemType Directory -Force $nltk | Out-Null
  Invoke-WebRequest "https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/tokenizers/punkt_tab.zip" -OutFile "$nltk\p.zip"
  Expand-Archive "$nltk\p.zip" -DestinationPath $nltk -Force
  Remove-Item "$nltk\p.zip"
}

Step "Check"
node --version
ffmpeg -version | Select-Object -First 1
& ".venv-whisperx\Scripts\python.exe" -c "import whisperx, numpy; print('whisperX OK')"
Write-Host "`nDone. Project folder: $Folder" -ForegroundColor Green
Write-Host "Open the studio with:  npm run dev   (then http://localhost:3000)"
