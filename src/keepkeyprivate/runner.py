"""Command line entry point for the keepkey-private-key tool."""

from __future__ import annotations

import argparse
import json
import sys
from typing import List, Optional, Sequence

from .key import (
    DEFAULT_MNEMONIC_LENGTHS,
    check_mnemonic,
    scan_backups,
)


