#!/usr/bin/env python3
"""Write one self-incriminating bug-report subject line to entry.txt.

The whole entry is a single funny line, written as the subject line of a
software bug report in which the reporter is obviously the one at fault.
Running this script writes that line (plus a trailing newline) as UTF-8
to /output/entry.txt with mode 0644. Set ENTRY_OUTPUT_DIR to redirect
the output directory for local testing.
"""

import os
import sys
import unicodedata

LINE = (
    "[Bug] App deleted the file I selected, confirmed, and confirmed "
    "again — still no 'I was bluffing' button"
)

MAX_CHARS = 140
DEFAULT_OUTPUT_DIR = "/output"
FALLBACK_OUTPUT_DIR = os.path.join(".", "output")
OUTPUT_FILENAME = "entry.txt"
OUTPUT_MODE = 0o644


def validate(line):
    """Raise ValueError unless *line* is a clean single subject line."""
    if not line:
        raise ValueError("line must not be empty")
    if line != line.strip():
        raise ValueError("line must not have leading/trailing whitespace")
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError(
            "line is %d chars, over the %d-char limit" % (len(line), MAX_CHARS)
        )
    if "  " in line:
        raise ValueError("line must not contain double spaces")
    for char in line:
        if unicodedata.category(char) == "Cc":
            raise ValueError("line must not contain control characters")
    return line


def write_entry(output_dir, line):
    """Write *line* + newline into output_dir/entry.txt at mode 0644."""
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, OUTPUT_FILENAME)
    data = (line + "\n").encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, OUTPUT_MODE)
    try:
        os.fchmod(fd, OUTPUT_MODE)
        view = memoryview(data)
        while view:
            written = os.write(fd, view)
            view = view[written:]
    finally:
        os.close(fd)
    os.chmod(path, OUTPUT_MODE)
    return path


def verify_output(path, line):
    """Read the file back and confirm its bytes and permission bits."""
    with open(path, "rb") as handle:
        actual = handle.read()
    expected = (line + "\n").encode("utf-8")
    if actual != expected:
        raise IOError("written entry does not match the intended line")
    mode = os.stat(path).st_mode & 0o777
    if mode != OUTPUT_MODE:
        raise IOError("entry mode is %04o, expected %04o" % (mode, OUTPUT_MODE))


def main():
    line = validate(LINE)
    output_dir = os.environ.get("ENTRY_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    try:
        path = write_entry(output_dir, line)
    except PermissionError:
        path = write_entry(FALLBACK_OUTPUT_DIR, line)
    verify_output(path, line)
    print("Wrote %d-char line to %s" % (len(line), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
