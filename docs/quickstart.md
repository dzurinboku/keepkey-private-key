# Quickstart

1. Download the archive for your platform from the release page and unpack it.
2. Run a single phrase check with `keepkey-private-key --phrase "your twelve words here"`.
3. Point the scanner at an exported backup folder with `keepkey-private-key --scan ./backups`.
4. Add `--wordlist ./bip39-words.txt` to enable membership checks against a local wordlist.
5. Add `--json` when another script should consume the report.

The exit code is `0` when every checked phrase is valid, `1` when at least one phrase fails validation, and `2` for usage errors.
