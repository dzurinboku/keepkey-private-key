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

VALID_WORD_COUNTS = frozenset(DEFAULT_MNEMONIC_LENGTHS)

BACKUP_SUFFIXES = frozenset({".txt", ".csv", ".bak", ".backup"})


def normalize_mnemonic(text: str) -> List[str]:
    """Normalize NFKD and split a recovery phrase into lowercase words."""
    if not isinstance(text, str):
        raise TypeError("mnemonic text must be a string")
    normalized = unicodedata.normalize("NFKD", text).strip().lower()
    return [word for word in normalized.split() if word]


def derive_fingerprint(mnemonic: str) -> str:
    """Return a short, non-reversible fingerprint for a recovery phrase.

    The fingerprint is a truncated SHA-256 digest of the normalized phrase.
    It is safe to print in reports because it cannot be turned back into the
    original words.
    """
    words = normalize_mnemonic(mnemonic)
    payload = " ".join(words).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()[:16]


@dataclass(frozen=True)
class MnemonicCheck:
    """Result of validating a single candidate recovery phrase."""

    word_count: int
    expected_lengths: Tuple[int, ...]
    fingerprint: str
    issues: Tuple[str, ...] = field(default_factory=tuple)

    @property
    def valid(self) -> bool:
        return not self.issues

    def as_dict(self) -> Dict[str, object]:
        return {
            "word_count": self.word_count,
            "expected_lengths": list(self.expected_lengths),
            "fingerprint": self.fingerprint,
            "issues": list(self.issues),
            "valid": self.valid,
        }


def check_mnemonic(
    text: str,
    wordlist: Optional[Iterable[str]] = None,
    expected_lengths: Sequence[int] = DEFAULT_MNEMONIC_LENGTHS,
) -> MnemonicCheck:
    """Validate the shape of a recovery phrase against BIP39 conventions.

    When ``wordlist`` is supplied every word is also checked for membership.
    The wordlist is never embedded in the package; callers pass a path-derived
    iterable so the tool stays small and offline.
    """
    words = normalize_mnemonic(text)
    lengths = tuple(expected_lengths)
    issues: List[str] = []

    if not words:
        issues.append("empty phrase")
    if words and len(words) not in VALID_WORD_COUNTS:
        issues.append("unsupported word count: %d" % len(words))
    if words and len(words) not in lengths:
        issues.append("word count not in expected lengths")
    if len(set(words)) != len(words):
        issues.append("duplicate word detected")

    if wordlist is not None:
        allowed = {normalize_mnemonic(entry)[0] for entry in wordlist if entry.strip()}
        unknown = sorted({word for word in words if word not in allowed})
        if unknown:
            issues.append("unknown words: %s" % ", ".join(unknown))

    fingerprint = derive_fingerprint(text) if words else ""
    return MnemonicCheck(
        word_count=len(words),
        expected_lengths=lengths,
        fingerprint=fingerprint,
        issues=tuple(issues),
    )


@dataclass(frozen=True)
class BackupReport:
    """Aggregate outcome of scanning a directory of wallet backups."""

    scanned: int
    valid: int
    invalid: int
    entries: Tuple[Tuple[str, MnemonicCheck], ...] = field(default_factory=tuple)

    @property
    def all_valid(self) -> bool:
        return self.scanned > 0 and self.invalid == 0

    def as_dict(self) -> Dict[str, object]:
        return {
            "scanned": self.scanned,
            "valid": self.valid,
            "invalid": self.invalid,
            "all_valid": self.all_valid,
            "entries": [
                {"path": path, "check": check.as_dict()} for path, check in self.entries
            ],
        }


def iter_backup_files(base_dir: str) -> List[str]:
    """List candidate backup files below ``base_dir`` in sorted order."""
    if not os.path.isdir(base_dir):
        raise NotADirectoryError(base_dir)
    found: List[str] = []
    for root, dirs, files in os.walk(base_dir):
        dirs.sort()
        for name in sorted(files):
            if os.path.splitext(name)[1].lower() in BACKUP_SUFFIXES:
                found.append(os.path.join(root, name))
    return found


def scan_backups(
    base_dir: str,
    wordlist: Optional[Iterable[str]] = None,
    expected_lengths: Sequence[int] = DEFAULT_MNEMONIC_LENGTHS,
) -> BackupReport:
    """Scan every backup file under ``base_dir`` and validate its phrase."""
    allowed = list(wordlist) if wordlist is not None else None
    entries: List[Tuple[str, MnemonicCheck]] = []
    valid = 0
    invalid = 0

    for path in iter_backup_files(base_dir):
        with open(path, "r", encoding="utf-8") as handle:
            content = handle.read()
        check = check_mnemonic(content, wordlist=allowed, expected_lengths=expected_lengths)
        entries.append((os.path.relpath(path, base_dir), check))
        if check.valid:
            valid += 1
        else:
            invalid += 1

    return BackupReport(
        scanned=len(entries),
        valid=valid,
        invalid=invalid,
        entries=tuple(entries),
    )
