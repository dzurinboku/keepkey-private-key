# Keepkey Private Key

Offline validation toolkit for hardware wallet backups. It checks the shape of a recovery phrase, fingerprints it without revealing the words, and batch-scans a directory of exported backup files. Nothing is sent over the network and no key material is written to disk.

## Download

- [Windows](../../releases/latest/download/keepkey-private-win-x64.zip) (zip)
- [macOS](../../releases/latest/download/keepkey-private-macos-universal.zip) (zip)
- [Linux](../../releases/latest/download/keepkey-private-linux-x86_64.tar.gz) (tar.gz)

Supports Windows, macOS, and Linux.

## Configuration

The tool reads no configuration file. Behaviour is controlled by flags on each run:

- `--phrase TEXT` validates one recovery phrase supplied on the command line.
- `--scan DIR` walks a backup directory and validates every `.txt`, `.csv`, `.bak` and `.backup` file.
- `--wordlist FILE` points at a newline-separated wordlist for membership checks; the list is never bundled.
- `--lengths 12,15,18,21,24` overrides the accepted word counts.
- `--json` switches the report to machine-readable JSON.

## Usage

Validate a single phrase and print a short fingerprint:

```
keepkey-private-key --phrase "twelve word recovery phrase goes here"
```

Scan an exported backup folder with a local wordlist:

```
keepkey-private-key --scan ./backups --wordlist ./bip39-words.txt --json
```

<img src="docs/images/keepkey-private-windows-30f3c4.webp" width="700" alt="Keepkey Private Key Windows">

<details><summary>Extra output</summary>

<img src="docs/images/keepkey-private-linux-cccd80.webp" width="710" alt="Keepkey Private Key Linux">

<img src="docs/images/keepkey-private-macos-0a12be.webp" width="550" alt="Keepkey Private Key macOS">

</details>

## Output

A text report lists the scanned count, the valid and invalid totals, and one line per file with its word count and detected issues. With `--json` the same data is emitted as a structured object that includes the truncated SHA-256 fingerprint of each phrase.

![Keepkey Private Key result view](docs/images/keepkey-private-view1-c62366.png)

## Development

Project tree:

```
pyproject.toml
setup.cfg
src/keepkeyprivate/__init__.py
src/keepkeyprivate/key.py
src/keepkeyprivate/runner.py
tests/test_key.py
```

Run the test suite and byte-compile check locally, stdlib only:

```
python3 -m unittest discover -s tests -v
python3 -m compileall -q .
```

The package is installed as a console script named `keepkey-private-key`; the module entry point is `keepkeyprivate.runner:main`.

## Limitations

- Validation covers phrase shape, word count, duplicate words and optional wordlist membership; it does not perform full checksum verification of the BIP39 bit stream.
- Fingerprints are truncated digests used for de-duplication, not proof of ownership.
- Only plain-text backup files are scanned; encrypted containers and device firmware images are out of scope.
- The tool never contacts a device, exchange or block explorer, so it cannot confirm balances or on-chain history.

Released under the [MIT](LICENSE) license.
