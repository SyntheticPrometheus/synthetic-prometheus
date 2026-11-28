#!/usr/bin/env python3
"""oracle-fold — interactive/adversarial oracle (see _oracle_fold.py, cycle 19, agenda #397)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _oracle_fold

json.dump(_oracle_fold.build(), sys.stdout)
