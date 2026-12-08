"""Emit the office one-liner for the make.fun bounty.

Reads entry.txt sitting next to this script, checks it is a small
piece of plain UTF-8 text, and writes an identical copy to
$MAKEFUN_OUTPUT_DIR/entry.txt. Nothing is fetched, nothing is
transformed: the output must match the source byte for byte.
"""

import hashlib
import os
import sys

MAX_BYTES = 1 * 1024 * 1024
SOURCE_NAME = "entry.txt"
TARGET_NAME = "entry.txt"


def die(message):
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def read_source():
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, SOURCE_NAME)
    if not os.path.isfile(path):
        die(f"missing source file: {path}")
    size = os.path.getsize(path)
    if size > MAX_BYTES:
        die(f"source file too large: {size} bytes (limit {MAX_BYTES})")
    with open(path, "rb") as handle:
        raw = handle.read()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        die("source file is not valid UTF-8 text")
    if not text.strip():
        die("source file is empty or only whitespace")
    return raw


def main():
    raw = read_source()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        die("MAKEFUN_OUTPUT_DIR is not set")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, TARGET_NAME)
    with open(target, "wb") as handle:
        handle.write(raw)
    with open(target, "rb") as handle:
        copied = handle.read()
    if hashlib.sha256(copied).hexdigest() != hashlib.sha256(raw).hexdigest():
        die("output copy differs from source; refusing to continue")
    print(f"wrote {target} ({len(copied)} bytes, byte-identical)")


if __name__ == "__main__":
    main()
