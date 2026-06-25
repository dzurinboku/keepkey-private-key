"""Core logic for offline keepkey backup validation.

Everything here is deterministic and stdlib-only: no network access, no
filesystem access outside the directory handed in by the caller.
"""

from __future__ import annotations

import hashlib
import os
import unicodedata
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

DEFAULT_MNEMONIC_LENGTHS: Tuple[int, ...] = (12, 15, 18, 21, 24)

