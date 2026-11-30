#!/usr/bin/env python3
"""dupcheck - check whether a file contains an exact line."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

__version__ = "1.0.0"

EXIT_FOUND = 0
EXIT_NOT_FOUND = 1
EXIT_ERROR = 2
EXIT_DECODE_ERROR = 3

UTF8_BOM = b"\xef\xbb\xbf"


class DecodeError(Exception):
    """Raised when a source cannot be decoded as UTF-8."""

    def __init__(self, source: str) -> None:
        super().__init__(f"{source} is not valid UTF-8")
        self.source = source


def normalize(text: str, *, trim: bool, ignore_case: bool) -> str:
    """Apply the comparison rules to a single line."""
    if trim:
        text = text.strip()
    if ignore_case:
        text = text.casefold()
    return text


def decode(raw: bytes, source: str) -> str:
    """Decode UTF-8 bytes, dropping a leading byte order mark."""
    if raw.startswith(UTF8_BOM):
        raw = raw[len(UTF8_BOM):]
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise DecodeError(source) from exc


def read_source(path: str) -> str:
    """Read a file, or stdin when path is '-'."""
    if path == "-":
        return decode(sys.stdin.buffer.read(), "stdin")
    with open(path, "rb") as handle:
        return decode(handle.read(), path)


def first_line(text: str) -> str:
    """Return the first line without its ending, or an empty string."""
    lines = text.splitlines()
    if not lines:
        return ""
    return lines[0]


def contains(text: str, target: str, *, trim: bool, ignore_case: bool) -> bool:
    """Tell whether any line in text equals target under the given rules."""
    wanted = normalize(target, trim=trim, ignore_case=ignore_case)
    for line in text.splitlines():
        if normalize(line, trim=trim, ignore_case=ignore_case) == wanted:
            return True
    return False


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dupcheck",
        description="Check whether a file contains an exact line.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Exit codes:\n"
            "  0  the line was found\n"
            "  1  the line was not found\n"
            "  2  usage error, missing file or unreadable file\n"
            "  3  the source is not valid UTF-8\n"
            "\n"
            "Use FILE '-' to read the file from stdin. If LINE is omitted,\n"
            "it is read from stdin instead."
        ),
    )
    parser.add_argument(
        "file",
        metavar="FILE",
        help="file to search, or - for stdin",
    )
    parser.add_argument(
        "line",
        metavar="LINE",
        nargs="?",
        help="line to look for; read from stdin when omitted",
    )
    parser.add_argument(
        "--ignore-case",
        action="store_true",
        help="compare case-insensitively",
    )
    parser.add_argument(
        "--trim",
        action="store_true",
        help="strip whitespace from both sides before comparing",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.file == "-" and args.line is None:
        parser.error("LINE is required when FILE is '-'")

    try:
        text = read_source(args.file)
        target = args.line
        if target is None:
            target = first_line(read_source("-"))
    except DecodeError as exc:
        print(f"dupcheck: {exc}", file=sys.stderr)
        return EXIT_DECODE_ERROR
    except OSError as exc:
        print(f"dupcheck: {exc}", file=sys.stderr)
        return EXIT_ERROR

    found = contains(
        text,
        target,
        trim=args.trim,
        ignore_case=args.ignore_case,
    )
    print("yes" if found else "no")
    return EXIT_FOUND if found else EXIT_NOT_FOUND


if __name__ == "__main__":
    raise SystemExit(main())
