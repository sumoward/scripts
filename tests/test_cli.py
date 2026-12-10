import shutil
import subprocess
import sys
from pathlib import Path
from zipfile import ZipFile

import pytest

from parse_log import process_log

SCRIPT = Path(__file__).resolve().parents[1] / "parse_log.py"
SAMPLE_LOG = Path(__file__).with_name("fixtures") / "a500.txt"
EXPECTED_LOG = (
    "08/07/14,14:24:51.135,\n"
    "08/07/14,14:24:51.138,\n"
    "08/07/14,14:24:51.141,: speech stopped, state idle\n"
)


@pytest.mark.parametrize("use_default", [True, False])
def test_cli_cleans_and_archives_log(tmp_path: Path, use_default: bool) -> None:
    source_dir = tmp_path if use_default else tmp_path / "device logs"
    source_dir.mkdir(exist_ok=True)
    source = source_dir / ("log.txt" if use_default else "shift.txt")
    shutil.copyfile(SAMPLE_LOG, source)

    args = [] if use_default else [str(source.relative_to(tmp_path))]
    result = subprocess.run(
        [sys.executable, str(SCRIPT), *args], cwd=tmp_path, capture_output=True, text=True
    )

    assert result.returncode == 0, result.stderr
    assert source.read_bytes() == SAMPLE_LOG.read_bytes()
    cleaned = source.with_name(f"cleaned_{source.name}")
    assert cleaned.read_text(encoding="utf-8") == EXPECTED_LOG
    with ZipFile(cleaned.with_suffix(".zip")) as archive:
        assert archive.namelist() == [cleaned.name]
        assert archive.read(cleaned.name) == cleaned.read_bytes()


def test_decoding_error_preserves_existing_outputs(tmp_path: Path) -> None:
    source = tmp_path / "log.txt"
    source.write_bytes(b"\xff")
    cleaned = tmp_path / "cleaned_log.txt"
    archive = tmp_path / "cleaned_log.zip"
    cleaned.write_bytes(b"previous log")
    archive.write_bytes(b"previous archive")

    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--encoding", "utf-8"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )

    assert result.returncode == 1
    assert "ERROR:" in result.stderr
    assert cleaned.read_bytes() == b"previous log"
    assert archive.read_bytes() == b"previous archive"
    assert set(tmp_path.iterdir()) == {source, cleaned, archive}


def test_archive_move_failure_preserves_existing_cleaned_log(tmp_path: Path) -> None:
    source = tmp_path / "log.txt"
    shutil.copyfile(SAMPLE_LOG, source)
    cleaned = tmp_path / "cleaned_log.txt"
    cleaned.write_bytes(b"previous log")
    archive = tmp_path / "cleaned_log.zip"
    archive.mkdir()

    with pytest.raises(OSError):
        process_log(source)

    assert cleaned.read_bytes() == b"previous log"
    assert archive.is_dir()
    assert set(tmp_path.iterdir()) == {source, cleaned, archive}


@pytest.mark.skipif(sys.platform == "win32", reason="symlinks may require extra privileges")
def test_replaces_output_symlinks_without_following_them(tmp_path: Path) -> None:
    source = tmp_path / "log.txt"
    shutil.copyfile(SAMPLE_LOG, source)
    target = tmp_path / "do-not-create.txt"
    cleaned = tmp_path / "cleaned_log.txt"
    cleaned.symlink_to(target)

    process_log(source)

    assert not target.exists()
    assert not cleaned.is_symlink()
    assert cleaned.read_text(encoding="utf-8") == EXPECTED_LOG


@pytest.mark.skipif(sys.platform == "win32", reason="symlinks may require extra privileges")
def test_refuses_to_replace_symlinked_input(tmp_path: Path) -> None:
    source = tmp_path / "log.txt"
    target = tmp_path / "cleaned_log.txt"
    shutil.copyfile(SAMPLE_LOG, target)
    source.symlink_to(target)

    with pytest.raises(OSError, match="would replace the input log"):
        process_log(source)

    assert target.read_bytes() == SAMPLE_LOG.read_bytes()
    assert not (tmp_path / "cleaned_log.zip").exists()


@pytest.mark.skipif(sys.platform == "win32", reason="symlinks may require extra privileges")
@pytest.mark.parametrize("filename", ["cleaned_log.txt", "cleaned_log.zip"])
def test_refuses_output_symlink_pointing_to_input(tmp_path: Path, filename: str) -> None:
    source = tmp_path / "log.txt"
    shutil.copyfile(SAMPLE_LOG, source)
    output = tmp_path / filename
    output.symlink_to(source)

    with pytest.raises(OSError, match="would replace the input log"):
        process_log(source)

    assert source.read_bytes() == SAMPLE_LOG.read_bytes()
    assert output.is_symlink()
    assert set(tmp_path.iterdir()) == {source, output}


def test_alternate_encoding_and_zip_suffix(tmp_path: Path) -> None:
    source = tmp_path / "shift.ZIP"
    source.write_bytes(b"(08/07/14 14:25:04 BST) 14:24:51.141 - 2708869: \x80")

    cleaned, archive_path = process_log(source, encoding="cp1252")

    assert cleaned.name == "cleaned_shift.ZIP"
    assert archive_path.name == "cleaned_shift.ZIP.zip"
    assert cleaned.read_text(encoding="cp1252") == "08/07/14,14:24:51.141,: €"
    with ZipFile(archive_path) as archive:
        assert archive.read(cleaned.name) == cleaned.read_bytes()
