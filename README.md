# Vocollect A500 log cleaner

`parse_log.py` strips audio-engine noise payloads from fixed-width Vocollect
A500 logs, writes a cleaned text file, and packages it as a ZIP. It requires
Python 3.10 or newer and has no runtime dependencies. The repository pins
Python 3.15.3 in `.python-version` for version managers.

## Usage

Run from a directory containing `log.txt`, or pass the path to another log:

```sh
python3 /path/to/scripts/parse_log.py
python3 /path/to/scripts/parse_log.py "/path/to/device logs/shift.txt"
```

The first command writes `cleaned_log.txt` and `cleaned_log.zip` in the current
directory. The second writes `cleaned_shift.txt` and `cleaned_shift.zip` next
to the source. The ZIP contains only the cleaned log, without its directory
path. If the cleaned filename already ends in `.zip` (case insensitive), the
archive gets an extra `.zip` extension.

The input is not modified. The default Latin-1 encoding preserves every byte
of the retained fields. Use `--encoding utf-8` to read and write a known UTF-8
log. Records are split only on LF, so CRLF endings and bare carriage returns
in retained messages are preserved.

The two output files are staged before each atomically replaces its
destination. On Unix they are created with owner-only access. Review the
contents before sharing them: ordinary messages are kept verbatim and may
contain sensitive information.

## Output format

The parser keeps the date from the leading device header and the more precise
timestamp that follows it. Each log record becomes a
`date,timestamp,message` row. Messages beginning with `: <@@` or `: ^^`
become empty fields without losing the record's line ending. The last field
is not quoted or escaped, so split on the first two commas only.

Example input:

```text
(08/07/14 14:25:04 BST) 14:24:51.141 - 2708869: VKillSpeech called with killType 0
(08/07/14 14:25:04 BST) 14:24:51.142 - 2708870: ^^<sil>
```

Output:

```text
08/07/14,14:24:51.141,: VKillSpeech called with killType 0
08/07/14,14:24:51.142,
```

## Development

Run both test suites with pytest:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m pytest
```

Run only the standard-library tests with
`python3 -m unittest discover -s tests -p test_parse_log.py -v`.

## Documentation

- [Wiki seed pages](wiki/Home.md) in this repository (to be published to the GitHub wiki)
- [Contributing](CONTRIBUTING.md)
- [Security policy](SECURITY.md)
- [Code of conduct](CODE_OF_CONDUCT.md)

## Licence

MIT — see [LICENSE](LICENSE).
