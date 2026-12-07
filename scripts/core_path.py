"""Put the team core's scripts folder on ``sys.path`` (ADR-39 rule 3, QS-03).

The core's modules are a second flat import root, ``scripts/team``. A script run by path
(``python scripts/flow.py``) has only ``scripts`` on its path, so an adapter script imports
this module first: the import is the whole effect.
"""

from __future__ import annotations

import sys
from pathlib import Path

CORE_ROOT = "scripts/team"
REPOSITORY = Path(__file__).resolve().parents[1]

_CORE = str(REPOSITORY / CORE_ROOT)
if _CORE not in sys.path:
    sys.path.insert(0, _CORE)
