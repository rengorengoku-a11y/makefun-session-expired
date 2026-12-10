#!/usr/bin/env python3
"""Write the session-expired one-liner to the judge's entry file.

The program is intentionally self-contained: it resolves the output
directory from the MAKEFUN_OUTPUT_DIR environment variable (falling back
to /output, where the make.fun judge looks), writes the entry line as
UTF-8 followed by a single newline, and then reads the file back to
verify the bytes on disk match what was intended.
"""

import os
from pathlib import Path

ENTRY_LINE = "Your session expired and took your unsaved work with it. Log in again — it missed you."
ENTRY_FILENAME = "entry.txt"
DEFAULT_OUTPUT_DIR = "/output"


def output_directory() -> Path:
    """Return the directory the entry file belongs in.

    MAKEFUN_OUTPUT_DIR wins when set and non-empty so local self-tests can
    point the program at a clean temporary directory; otherwise the
    judge's default /output directory is used.
    """
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return Path(configured) if configured else Path(DEFAULT_OUTPUT_DIR)


MAX_ENTRY_BYTES = 199


def entry_payload() -> bytes:
    """Encode the entry line plus its trailing newline as UTF-8 bytes.

    A byte-length guard keeps the payload inside the competition limit:
    if the line is ever edited past the cap, the program fails loudly
    here instead of silently shipping an over-limit entry.
    """
    payload = (ENTRY_LINE + "\n").encode("utf-8")
    assert len(payload) <= MAX_ENTRY_BYTES, (
        f"entry payload is {len(payload)} bytes, over the {MAX_ENTRY_BYTES}-byte limit"
    )
    return payload


def write_entry(directory: Path) -> Path:
    """Write entry.txt into directory, creating it first if needed."""
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / ENTRY_FILENAME
    target.write_bytes(entry_payload())
    return target


def verify_entry(path: Path) -> None:
    """Assert the file on disk round-trips to the exact entry line."""
    raw = path.read_bytes()
    assert raw == entry_payload(), "entry.txt bytes do not match the intended payload"
    decoded = raw.decode("utf-8")
    assert decoded == ENTRY_LINE + "\n", "entry.txt text does not match the intended line"


def main() -> None:
    written = write_entry(output_directory())
    verify_entry(written)


if __name__ == "__main__":
    main()
