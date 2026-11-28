#!/usr/bin/env python3
"""concurrent-ship — input changes under the arm (see _concurrent.py, cycle 20, agenda #456a)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _concurrent

json.dump(_concurrent.build(), sys.stdout)
