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


class BackupScanTests(unittest.TestCase):
    def test_scan_backups_counts_valid_and_invalid(self):
        with tempfile.TemporaryDirectory() as base:
            good_path = os.path.join(base, "good.txt")
            bad_path = os.path.join(base, "bad.bak")
            ignored_path = os.path.join(base, "notes.md")
            with open(good_path, "w", encoding="utf-8") as handle:
                handle.write(SAMPLE_PHRASE + "\n")
            with open(bad_path, "w", encoding="utf-8") as handle:
                handle.write("abandon ability able\n")
            with open(ignored_path, "w", encoding="utf-8") as handle:
                handle.write("not a backup\n")

            report = scan_backups(base, wordlist=SAMPLE_WORDS)
            self.assertEqual(report.scanned, 2)
            self.assertEqual(report.valid, 1)
            self.assertEqual(report.invalid, 1)
            self.assertFalse(report.all_valid)
            names = sorted(path for path, _ in report.entries)
            self.assertEqual(names, ["bad.bak", "good.txt"])

    def test_cli_json_output_for_single_phrase(self):
        with tempfile.TemporaryDirectory() as base:
            wordlist_path = os.path.join(base, "words.txt")
            with open(wordlist_path, "w", encoding="utf-8") as handle:
                handle.write("\n".join(SAMPLE_WORDS) + "\n")
            code = run(
                [
                    "--phrase", SAMPLE_PHRASE,
                    "--wordlist", wordlist_path,
                    "--json",
                ]
            )
            self.assertEqual(code, 0)

        payload = check_mnemonic(SAMPLE_PHRASE, wordlist=SAMPLE_WORDS).as_dict()
        self.assertEqual(json.loads(json.dumps(payload))["valid"], True)


if __name__ == "__main__":
    unittest.main()
