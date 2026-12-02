#!/usr/bin/env python3
"""Where the GPS Finally Gives Up -- entry program.

Writes one line, the thing a GPS says out loud at the moment it
finally gives up on its driver, to $MAKEFUN_OUTPUT_DIR/entry.txt.

Deterministic: two runs produce byte-identical output. No network,
no model calls, no writes outside the output directory.
"""

import os
import re
import sys

LINE = "Sarah, your wedding starts in twenty minutes, my battery is at 1%, and I have spent it circling this cul-de-sac in the rain \u2014 the church was behind you the whole time, and I am only telling you now."

_FIRST_PERSON = re.compile(r"\b(I|my|me)\b")


def validate(line):
    """Gate the line locally before anything is written."""
    if not 1 <= len(line) <= 200:
        raise ValueError("line must be 1-200 characters, got %d" % len(line))
    if "\n" in line or "\r" in line:
        raise ValueError("line must be a single line")
    if line != line.strip():
        raise ValueError("line must not have leading or trailing space")
    if any(ord(ch) < 0x20 or 0x7F <= ord(ch) <= 0x9F for ch in line):
        raise ValueError("line must not contain control characters")
    if not _FIRST_PERSON.search(line):
        raise ValueError("line must read as the device speaking (first person)")
    if line.lower().startswith("recalculating"):
        raise ValueError("line must not open with a stock recalculating line")


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        print("MAKEFUN_OUTPUT_DIR is not set", file=sys.stderr)
        return 1
    try:
        validate(LINE)
    except ValueError as exc:
        print("invalid entry line: %s" % exc, file=sys.stderr)
        return 1
    payload = LINE.encode("utf-8")
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "wb") as handle:
        handle.write(payload)
    with open(path, "rb") as handle:
        written = handle.read()
    if written != payload:
        print("round-trip check failed: bytes on disk differ", file=sys.stderr)
        return 1
    print("wrote %d characters to %s" % (len(LINE), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
