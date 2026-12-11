#!/usr/bin/env python3
"""Standup Status: The AI Agent One-Liner.

Writes exactly one line to /output/entry.txt: the status update an AI
agent would give at the daily standup.
Deterministic: the same line on every run. No network, no input,
no secrets, nothing read outside this repository.
"""

import os

# A standup in the agent's own voice: what it shipped, what it is doing
# now, and what blocks it — the blocker being its own yesterday-self
# is the honest, funny turn.
LINE = (
    "Shipped the feature, broke the tests, fixed the tests, broke the "
    "feature. Today: apologizing to CI. Blocked by: my own confidence "
    "from yesterday."
)


def _validate(text: str) -> None:
    if not 1 <= len(text) <= 160:
        raise ValueError(f"line must be 1-160 chars, got {len(text)}")
    if "\n" in text or "\r" in text:
        raise ValueError("line must be a single line")
    if not text.strip():
        raise ValueError("line must not be only whitespace")


def _write_atomic(path: str, text: str) -> None:
    """Write text to path atomically: temp file, fsync, chmod, rename.

    A reader never sees a half-written entry.txt, and a crash mid-write
    leaves the previous complete file in place.
    """
    tmp_path = path + ".tmp"
    try:
        with open(tmp_path, "w", encoding="utf-8", newline="") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp_path, 0o644)
        os.replace(tmp_path, path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def main() -> None:
    _validate(LINE)

    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    _write_atomic(path, LINE)

    # Verify what landed on disk is exactly the line, byte for byte.
    with open(path, "r", encoding="utf-8", newline="") as f:
        written = f.read()
    if written != LINE:
        raise RuntimeError("entry.txt does not match the intended line")


if __name__ == "__main__":
    main()
