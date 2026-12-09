"""Clean fixed-width Vocollect A500 logs and package the result as a ZIP."""

import argparse
import logging
import tempfile
import zipfile
from pathlib import Path

logger = logging.getLogger(__name__)


def format_record(line: str) -> str:
    date = line[1:9]
    timestamp = line[24:36]
    content = line[46:]
    if content.startswith((": <@@", ": ^^")):
        content = "\n" if line.endswith("\n") else ""
    return f"{date},{timestamp},{content}"


def process_log(source: Path, *, encoding: str = "utf-8") -> tuple[Path, Path]:
    cleaned = source.with_name(f"cleaned_{source.name}")
    archive = cleaned.with_suffix(".zip")
    if cleaned.suffix.lower() == ".zip":
        archive = cleaned.with_name(f"{cleaned.name}.zip")

    with source.open(encoding=encoding) as log:
        directory = source.parent.resolve()
        if source.resolve() in (directory / cleaned.name, directory / archive.name):
            raise OSError("An output path would replace the input log")

        with tempfile.TemporaryDirectory(dir=directory) as staging:
            staged_cleaned = Path(staging) / cleaned.name
            staged_archive = Path(staging) / archive.name
            staged_cleaned.touch(mode=0o600)
            staged_archive.touch(mode=0o600)
            with staged_cleaned.open("w", encoding="utf-8", newline="\n") as output:
                for line in log:
                    output.write(format_record(line))

            with zipfile.ZipFile(staged_archive, "w", zipfile.ZIP_DEFLATED) as bundle:
                bundle.write(staged_cleaned, arcname=cleaned.name)

            staged_cleaned.replace(cleaned)
            staged_archive.replace(archive)

    return cleaned, archive


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "logfile",
        nargs="?",
        type=Path,
        default=Path("log.txt"),
        help="input log (default: log.txt)",
    )
    parser.add_argument("--encoding", default="utf-8", help="input text encoding (default: utf-8)")
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    try:
        cleaned, archive = process_log(args.logfile, encoding=args.encoding)
    except (OSError, UnicodeError, LookupError) as error:
        logger.error("%s", error)
        return 1

    logger.info("Wrote %s and %s", cleaned, archive)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
