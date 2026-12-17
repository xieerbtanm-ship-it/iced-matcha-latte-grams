#!/usr/bin/env python3
"""Write the perfect iced matcha latte entry to /output/entry.txt.

The bounty gate is 1-500 characters. This program validates the entry
against that gate before writing, creates /output if needed, and writes
atomically (temp file in the same directory, then rename) so a reader
never sees a partial file. Output is UTF-8 with a single trailing
newline and mode 0644. Standard library only.
"""

import os
import tempfile
from pathlib import Path

ENTRY = (
    "Ceremonial matcha iced latte: 4 g ceremonial matcha, 60 g water at "
    "75°C, 200 g cold milk, 12 g honey, 100 g ice. Whisk matcha and water "
    "until smooth; strain. Add honey to milk, pour over ice, then pour "
    "matcha over a spoon to layer. Tip: 1:15 matcha-to-water ratio; avoid "
    "boiling water."
)

OUTPUT_PATH = Path("/output/entry.txt")
MIN_CHARS = 1
MAX_CHARS = 500


def validate(entry: str) -> None:
    """Enforce the 1-500 character gate and reject embedded newlines."""
    if not MIN_CHARS <= len(entry) <= MAX_CHARS:
        raise ValueError(
            f"Entry length {len(entry)} outside {MIN_CHARS}-{MAX_CHARS} gate"
        )
    if "\n" in entry or "\r" in entry:
        raise ValueError("Entry must be a single line without newlines")
    if entry != entry.strip():
        raise ValueError("Entry must not have leading/trailing whitespace")


def write_entry(path: Path = OUTPUT_PATH, entry: str = ENTRY) -> None:
    validate(entry)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = (entry + "\n").encode("utf-8")
    fd, tmp_name = tempfile.mkstemp(dir=path.parent, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as tmp:
            tmp.write(payload)
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except FileNotFoundError:
            pass
        raise
    os.chmod(path, 0o644)


def main() -> None:
    write_entry()


if __name__ == "__main__":
    main()
