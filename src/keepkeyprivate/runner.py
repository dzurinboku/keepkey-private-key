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
        default=None,
        help="validate a single recovery phrase passed on the command line",
    )
    parser.add_argument(
        "--scan",
        dest="scan",
        default=None,
        metavar="DIR",
        help="scan a directory of wallet backup files",
    )
    parser.add_argument(
        "--wordlist",
        dest="wordlist",
        default=None,
        metavar="FILE",
        help="optional newline separated wordlist used for membership checks",
    )
    parser.add_argument(
        "--lengths",
        dest="lengths",
        default=",".join(str(n) for n in DEFAULT_MNEMONIC_LENGTHS),
        help="comma separated accepted word counts",
    )
    parser.add_argument(
        "--json",
        dest="as_json",
        action="store_true",
        help="emit machine readable JSON instead of a text report",
    )
    return parser


def parse_lengths(raw: str) -> Sequence[int]:
    values: List[int] = []
    for chunk in raw.split(","):
        chunk = chunk.strip()
        if not chunk:
            continue
        values.append(int(chunk))
    if not values:
        raise ValueError("at least one word count is required")
    return tuple(values)


def load_wordlist(path: Optional[str]) -> Optional[List[str]]:
    if path is None:
        return None
    with open(path, "r", encoding="utf-8") as handle:
        return [line.strip() for line in handle if line.strip()]


def format_text_report(report) -> str:
    lines = [
        "scanned: %d" % report.scanned,
        "valid: %d" % report.valid,
        "invalid: %d" % report.invalid,
    ]
    for path, check in report.entries:
        status = "ok" if check.valid else "fail"
        detail = "; ".join(check.issues) if check.issues else "shape accepted"
        lines.append("%s  %s  words=%d  %s" % (status, path, check.word_count, detail))
    return "\n".join(lines)


def run(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.phrase is None and args.scan is None:
        parser.print_usage(sys.stderr)
        sys.stderr.write("error: provide --phrase or --scan\n")
        return 2

    try:
        lengths = parse_lengths(args.lengths)
        wordlist = load_wordlist(args.wordlist)
    except (ValueError, OSError) as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2

    if args.phrase is not None:
        check = check_mnemonic(args.phrase, wordlist=wordlist, expected_lengths=lengths)
        if args.as_json:
            print(json.dumps(check.as_dict(), indent=2, sort_keys=True))
        else:
            status = "ok" if check.valid else "fail"
            detail = "; ".join(check.issues) if check.issues else "shape accepted"
            print("%s  words=%d  fingerprint=%s  %s" % (
                status, check.word_count, check.fingerprint, detail
            ))
        return 0 if check.valid else 1

    try:
        report = scan_backups(args.scan, wordlist=wordlist, expected_lengths=lengths)
    except OSError as exc:
        sys.stderr.write("error: %s\n" % exc)
        return 2

    if args.as_json:
        print(json.dumps(report.as_dict(), indent=2, sort_keys=True))
    else:
        print(format_text_report(report))
    return 0 if report.all_valid else 1


def main() -> None:
    raise SystemExit(run())


if __name__ == "__main__":
    main()
