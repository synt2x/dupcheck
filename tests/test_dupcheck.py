"""Tests for dupcheck."""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "dupcheck.py"


def run(*args: str, stdin: bytes | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        input=stdin,
        capture_output=True,
        check=False,
    )


def write(path: Path, data: bytes | str) -> Path:
    if isinstance(data, str):
        data = data.encode("utf-8")
    path.write_bytes(data)
    return path


def test_found_returns_zero(tmp_path: Path) -> None:
    target = write(tmp_path / "haystack.txt", "alpha\nbeta\ngamma\n")
    result = run(str(target), "beta")
    assert result.returncode == 0
    assert result.stdout.strip() == b"yes"


def test_not_found_returns_one(tmp_path: Path) -> None:
    target = write(tmp_path / "haystack.txt", "alpha\nbeta\n")
    result = run(str(target), "delta")
    assert result.returncode == 1
    assert result.stdout.strip() == b"no"


def test_empty_file(tmp_path: Path) -> None:
    target = write(tmp_path / "empty.txt", b"")
    result = run(str(target), "anything")
    assert result.returncode == 1
    assert result.stdout.strip() == b"no"


def test_single_line_without_newline(tmp_path: Path) -> None:
    target = write(tmp_path / "one.txt", "only line")
    assert run(str(target), "only line").returncode == 0
    assert run(str(target), "only").returncode == 1


def test_duplicate_lines(tmp_path: Path) -> None:
    target = write(tmp_path / "dups.txt", "same\nsame\nsame\n")
    result = run(str(target), "same")
    assert result.returncode == 0
    assert result.stdout.strip() == b"yes"


def test_crlf_line_endings(tmp_path: Path) -> None:
    target = write(tmp_path / "crlf.txt", b"alpha\r\nbeta\r\ngamma\r\n")
    assert run(str(target), "beta").returncode == 0
    assert run(str(target), "gamma").returncode == 0
    assert run(str(target), "gamma\r").returncode == 1


def test_bom_is_stripped(tmp_path: Path) -> None:
    target = write(tmp_path / "bom.txt", b"\xef\xbb\xbfalpha\nbeta\n")
    result = run(str(target), "alpha")
    assert result.returncode == 0
    assert result.stdout.strip() == b"yes"


def test_trim(tmp_path: Path) -> None:
    target = write(tmp_path / "padded.txt", "  beta  \n")
    assert run(str(target), "beta").returncode == 1
    assert run(str(target), "  beta  ").returncode == 0
    assert run(str(target), " beta ", "--trim").returncode == 0


def test_ignore_case(tmp_path: Path) -> None:
    target = write(tmp_path / "case.txt", "Beta\n")
    assert run(str(target), "beta").returncode == 1
    assert run(str(target), "beta", "--ignore-case").returncode == 0


def test_line_from_stdin(tmp_path: Path) -> None:
    target = write(tmp_path / "haystack.txt", "hello\nworld\n")
    result = run(str(target), stdin=b"world\n")
    assert result.returncode == 0
    assert result.stdout.strip() == b"yes"


def test_file_from_stdin(tmp_path: Path) -> None:
    result = run("-", "needle", stdin=b"hay\nneedle\n")
    assert result.returncode == 0
    assert result.stdout.strip() == b"yes"


def test_missing_file_returns_two(tmp_path: Path) -> None:
    missing = tmp_path / "does-not-exist.txt"
    result = run(str(missing), "line")
    assert result.returncode == 2
    assert result.stdout == b""
    assert result.stderr


def test_binary_file_returns_three(tmp_path: Path) -> None:
    target = write(tmp_path / "binary.bin", b"\xff\xfe\x00\x00\x80")
    result = run(str(target), "line")
    assert result.returncode == 3
    assert result.stdout == b""
    assert b"UTF-8" in result.stderr


def test_both_sources_stdin_is_usage_error() -> None:
    result = run("-", stdin=b"line\n")
    assert result.returncode == 2
    assert result.stderr


def test_version() -> None:
    result = run("--version")
    assert result.returncode == 0
    assert b"dupcheck" in result.stdout
    assert b"1.0.0" in result.stdout
