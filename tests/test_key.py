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

SAMPLE_WORDS = [
    "abandon", "ability", "able", "about", "above", "absent",
    "absorb", "abstract", "absurd", "abuse", "access", "accident",
]


class MnemonicValidationTests(unittest.TestCase):
    def test_normalize_and_fingerprint_are_stable(self):
