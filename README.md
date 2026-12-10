# scripts

`parse_log.py` cleans and compresses raw Vocollect A500 device logs: it strips
audio-engine noise lines (`: <@@`, `: ^^`), writes a comma-delimited
`cleaned_<log>` file (date, timestamp, content) and zips it.

## Requirements

- Python 3.15 (pinned in `.python-version`). Standard library only; no dependencies.

## Usage

Run from a directory containing `log.txt`:

```sh
python3 /path/to/scripts/parse_log.py
```

This writes `cleaned_log.txt` and `cleaned_log.zip` in the current directory.

## Tests

```sh
python3 -m unittest discover -s tests -v
```
