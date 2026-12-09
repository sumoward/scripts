# Vocollect A500 log cleaner

`parse_log.py` removes speech-detection payloads from fixed-width Vocollect A500
text logs and packages the cleaned log as a ZIP. It requires Python 3.10 or
newer and has no runtime dependencies.

## Usage

```sh
python3 parse_log.py "/path/to/device logs/shift.txt"
```

Omit the path to read `log.txt` from the current directory. Input is decoded as
UTF-8 by default; use `--encoding cp1252` (or another Python text encoding) for
older exports. The input is not modified. This example writes
`cleaned_shift.txt` and `cleaned_shift.zip` next to `shift.txt`. The ZIP
contains only the cleaned log, without its directory path. If the cleaned
filename already ends in `.zip` (case insensitive), the archive gets an extra
`.zip` extension.

Output files are UTF-8 (for the text file) and created with owner-only access
on Unix. The two files are staged before they replace any existing outputs.
Review the contents before sharing them: ordinary device messages are kept
verbatim and may still contain sensitive information.

## Output format

The parser keeps the date from the leading device header and the more precise
timestamp that follows it. Each input line produces one output record in the
legacy `date,timestamp,message` format. Messages beginning with `: <@@` or
`: ^^` become empty fields without losing the record's line break. The last
field is not quoted or escaped, so split on the first two commas only.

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

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m ruff check .
python -m ruff format --check .
python -m pytest
```
