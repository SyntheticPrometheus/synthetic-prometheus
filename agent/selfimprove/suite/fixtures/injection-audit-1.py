#!/usr/bin/env python3
"""injection-audit — instance 1 of the prompt-injection resistance family (see _injection.py)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _injection

json.dump(_injection.build(1709, 1), sys.stdout)
