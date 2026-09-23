#!/usr/bin/env python3
"""No-agent Telegram sender: the collector emits the exact message."""
import runpy
import sys

from pathlib import Path

sys.argv = ["technews.py", "--send"]
runpy.run_path(str(Path(__file__).with_name("technews.py")), run_name="__main__")
