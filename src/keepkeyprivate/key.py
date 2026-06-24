"""Core logic for offline keepkey backup validation.

Everything here is deterministic and stdlib-only: no network access, no
filesystem access outside the directory handed in by the caller.
"""

from __future__ import annotations

