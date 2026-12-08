# Setting up this workspace on a Windows PC

Tested target: Windows 11 Pro, x64, 32 GB RAM (Mitich_Home). Rendering and whisperX run on the CPU, so the Intel graphics don't matter.

## One-time install (about 15–30 minutes, mostly downloads)

1. Download `setup-windows.ps1` from this repository (or from the chat) into your Downloads folder.
2. Open **PowerShell** (Start → type "PowerShell" → Enter). Not as administrator.
3. Run:
   ```powershell
   powershell -ExecutionPolicy Bypass -File "$env:USERPROFILE\Downloads\setup-windows.ps1"
   ```
4. Click **Yes** whenever Windows asks to allow an installer. A browser window opens once to sign in to GitHub so the project can be copied.
5. When it prints **Done**, the project is in `C:\Users\<you>\youtube-videos`.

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
