"""Run a script with the whisperX environment's packages, using the base Python.

On the desktop, Windows Smart App Control started blocking the environment's own
launcher, .venv-whisperx\\Scripts\\python.exe ("An Application Control policy has
blocked this file", 2026-12-28), while the Python it was built from still runs.
This starts from that base Python and adds the environment's packages, so nothing
blocked is run and the Windows protection stays on.

Usage (from the repo root; BASE is the "home" folder in .venv-whisperx\\pyvenv.cfg):
  BASE\\python.exe scripts/venv-run.py scripts/nosk-run.py whisperx <audio> [args...]
  BASE\\python.exe scripts/venv-run.py scripts/align-script.py <args...>
"""
import os
import runpy
import site
import sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
venv = os.path.join(root, ".venv-whisperx")
site.addsitedir(os.path.join(venv, "Lib", "site-packages"))
os.environ.setdefault("NLTK_DATA", os.path.join(venv, "share", "nltk_data"))

sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
