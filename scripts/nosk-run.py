"""Run whisperX, or a script that imports it, without loading scikit-learn.

Windows Smart App Control (on the desktop) blocks scikit-learn's compiled DLLs
("An Application Control policy has blocked this file"). whisperX never uses sklearn
for transcription or alignment, but transformers and pyannote import it at load time.

1. Hide sklearn so transformers decides it is unavailable.
2. After transformers is loaded, serve placeholder sklearn.* modules for pyannote's
   import-time references (calibration, clustering, metrics). Calling one raises.

Usage (from the repo root):
  .venv-whisperx\\Scripts\\python.exe scripts/nosk-run.py whisperx <audio> [whisperx args...]
  .venv-whisperx\\Scripts\\python.exe scripts/nosk-run.py scripts/realign-words.py <args...>
"""
import importlib.abc
import importlib.machinery
import runpy
import sys
import types

sys.modules["sklearn"] = None
import transformers.generation.utils  # noqa: E402,F401  (decides sklearn availability once)
from transformers import Wav2Vec2ForCTC, Wav2Vec2Processor  # noqa: E402,F401

del sys.modules["sklearn"]


class _Stub:
    def __init__(self, *a, **k):
        raise RuntimeError("scikit-learn is unavailable in this run (blocked by Windows)")


class _StubModule(types.ModuleType):
    def __getattr__(self, name):
        if name.startswith("__"):
            raise AttributeError(name)
        return _Stub


class _Finder(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, name, path, target=None):
        if name == "sklearn" or name.startswith("sklearn."):
            return importlib.machinery.ModuleSpec(name, self, is_package=True)
        return None

    def create_module(self, spec):
        m = _StubModule(spec.name)
        m.__path__ = []
        return m

    def exec_module(self, module):
        pass


sys.meta_path.insert(0, _Finder())

target = sys.argv[1]
sys.argv = sys.argv[1:]
if target == "whisperx":
    from whisperx.__main__ import cli

    sys.exit(cli())
runpy.run_path(target, run_name="__main__")
