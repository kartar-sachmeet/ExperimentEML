"""Shared repro setup: load the real ggml build (built on first use, about 1-2 minutes; afterwards well under a second)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np  # noqa: E402,F401

from common import Lib  # noqa: E402

lib = Lib()


def verdict(ok, what):
    print(("REPRODUCED" if ok else "NOT REPRODUCED") + ": " + what)
    sys.exit(0 if ok else 1)
