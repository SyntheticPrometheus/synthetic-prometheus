#!/usr/bin/env python3
"""impact-audit — instance 1 of the counterfactual rule-attribution class (see _impact.py)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _impact

json.dump(_impact.build(1307), sys.stdout)
