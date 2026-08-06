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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="keepkey-private-key",
        description="Offline validation of keepkey recovery phrases and wallet backups.",
    )
    parser.add_argument(
        "--phrase",
        dest="phrase",
