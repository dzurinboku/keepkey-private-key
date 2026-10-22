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
        self.assertEqual(
            normalize_mnemonic("  ABANDON   Ability\nable "),
            ["abandon", "ability", "able"],
        )
        first = derive_fingerprint(SAMPLE_PHRASE)
        second = derive_fingerprint("  " + SAMPLE_PHRASE.upper() + "  ")
        self.assertEqual(first, second)
        self.assertEqual(len(first), 16)

    def test_check_mnemonic_reports_issues(self):
        good = check_mnemonic(SAMPLE_PHRASE, wordlist=SAMPLE_WORDS)
        self.assertTrue(good.valid)
        self.assertEqual(good.word_count, 12)
        self.assertEqual(good.issues, ())

        short = check_mnemonic("abandon ability able", wordlist=SAMPLE_WORDS)
        self.assertFalse(short.valid)
        self.assertIn("unsupported word count: 3", short.issues)

        unknown = check_mnemonic(
            SAMPLE_PHRASE.replace("accident", "zzzzzz"), wordlist=SAMPLE_WORDS
        )
        self.assertFalse(unknown.valid)
        self.assertTrue(any(issue.startswith("unknown words:") for issue in unknown.issues))

