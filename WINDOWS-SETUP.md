# Setting up this workspace on a Windows PC

First set up on the business laptop: Windows 11 Pro, x64, 32 GB RAM (Mitich_Home). The same steps set up any further Windows 10/11 PC, such as the home desktop (see *Working on two PCs* below). Rendering and whisperX run on the CPU, so the Intel graphics don't matter.

## One-time install (about 15–30 minutes, mostly downloads)

1. Download `setup-windows.ps1` from this repository (or from the chat) into your Downloads folder.
2. Open **PowerShell** (Start → type "PowerShell" → Enter). Not as administrator.
3. Run:
   ```powershell
   powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\Downloads\setup-windows.ps1"
   ```
4. Type your name and GitHub email when asked (once per PC, for commits).
5. Click **Yes** whenever Windows asks to allow an installer. A browser window opens once to sign in to GitHub so the project can be copied.
6. When it prints **Done**, the project is in `C:\Users\<you>\youtube-videos`.

What it installs: Git (with Git Bash), Node.js LTS, uv with Python 3.12, ffmpeg, the project's Node packages (Remotion), Remotion's headless Chrome, and whisperX with its language data (about 3 GB in all).

## Everyday use

Open PowerShell in the project folder (`cd $env:USERPROFILE\youtube-videos`):

| Task | Command |
| --- | --- |
| Get the latest work from GitHub | `git pull` |
| Preview in the studio | `npm run dev`, then open http://localhost:3000 |
| Render | `npx remotion render <Composition> out\<name>.mp4` |
| Transcribe a voiceover | `.\transcribe.ps1 public\hyatt\voiceover.wav --model medium` |
| Python scripts (align, storyboard, flicker check) | `.venv-whisperx\Scripts\python.exe scripts\<script>.py ...` |
| Loudness finish (`finish-audio.sh`) | run it in **Git Bash**: `scripts/finish-audio.sh out/<video>-full.mp4` |

## Notes

- Big files are not in GitHub: `out/`, `review/` (finished videos) and `public/*/voiceover.wav`. The voiceover `.mp3` files are. To make a `.wav` from one: `ffmpeg -i public\hyatt\voiceover.mp3 public\hyatt\voiceover.wav`.
- ElevenLabs, vidIQ and the other connectors are claude.ai account connectors, not software on the PC; they work in any Claude session on your account.
- To let a cloud Claude session work on this PC directly: Claude desktop app → Settings → Claude Code → Remote Control, and share the `youtube-videos` folder.

## Working on two PCs (home desktop and business laptop)

The home desktop is the main production PC; the business laptop is used now and then.

GitHub is the hand-off between them; nothing syncs by itself.

- **Before you start** on either PC: `git pull`.
- **Before you leave**: commit and push (`git add -A`, `git commit -m "..."`, `git push`), or ask Claude to. Unpushed work stays on that PC.
- **Files GitHub doesn't carry** (`out\`, `review\`, `public\*\voiceover.wav`): rebuild the `.wav` from the `.mp3` with ffmpeg (see Notes), re-render `out\` clips, and copy finished videos from `review\` by USB drive or cloud storage if you need them.
- **Remote Control**: share the `youtube-videos` folder on each PC you want Claude to work on directly. A cloud session stays tied to the first PC it connects to, so start a new session to switch PCs.
- **Picking the laptop back up** after a while: `git pull` first, and if setup ever changes, run `setup-windows.ps1` again (it skips what's already installed).
- **Long renders and transcriptions**: set Power & sleep to "Never" for the run, and keep the laptop plugged in. If a business network blocks a download, run the step again on another network.
