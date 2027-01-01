"""GPS Down (video 17), chapter 12: the driver. The shots are scripted in the part files ch12_a.py ... (see seq.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seq  # noqa: E402

if __name__ == "__main__":
    seq.parts_main(12)
