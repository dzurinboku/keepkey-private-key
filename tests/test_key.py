import json
import os
import tempfile
import unittest

from keepkeyprivate.key import (
    check_mnemonic,
    derive_fingerprint,
    normalize_mnemonic,
    scan_backups,
)
from keepkeyprivate.runner import run

SAMPLE_PHRASE = (
    "abandon ability able about above absent absorb abstract absurd abuse access accident"
)

