# dupcheck

[![CI](https://github.com/synt2x/dupcheck/actions/workflows/ci.yml/badge.svg)](https://github.com/synt2x/dupcheck/actions/workflows/ci.yml)

**English** · [Русский](README.ru.md)

🔎 A tiny CLI that checks whether a file contains an exact line. No grep patterns, no regular expressions, no network — just `yes` or `no` and a useful exit code.

## 🚀 Install

Python 3.10+, zero dependencies.

```bash
pipx install git+https://github.com/synt2x/dupcheck.git
dupcheck --help
```

Or run the single script directly:

```bash
chmod +x dupcheck.py
./dupcheck.py --help
```

## 🧪 Commands

```bash
# Is "node_modules" already in .gitignore?
dupcheck .gitignore node_modules

# Case-insensitive check of a names list
dupcheck names.txt bob --ignore-case

# Ignore padding around the line
dupcheck hosts.txt "  127.0.0.1  " --trim

# Read the line from stdin
printf 'src/main.py\n' | dupcheck tracked-files.txt

# Read the file itself from stdin
cat tracked-files.txt | dupcheck - src/main.py
```

The output is a single word: `yes` when the line is present, `no` when it is not.

### Exit codes

| Code | Meaning |
| --- | --- |
| `0` | line found |
| `1` | line not found |
| `2` | bad invocation, missing file or unreadable file |
| `3` | file (or stdin) is not valid UTF-8 |

Errors are printed to stderr. A missing file never prints `no`: it exits `2`.

## ⚙️ Behaviour

- Reads the file as UTF-8 and compares it line by line.
- A UTF-8 BOM at the start of the file is ignored.
- CRLF and LF line endings are both accepted.
- `--trim` strips whitespace from both sides of every file line and of `LINE`.
- `--ignore-case` compares case-insensitively.
- `FILE` may be `-` to read the file from stdin. If `LINE` is omitted, it is read from stdin instead. Both cannot come from stdin at once.

## 🧰 Development

```bash
python -m pytest -q
make test
```

The suite covers the happy path, an empty file, a single line, duplicates, CRLF, a BOM, trimming and all exit codes.

## 📄 License

MIT
