#!/usr/bin/env python3
"""Pitch a Game in One Line — make.fun entry.

Writes one original game pitch, a single line of at most 140
characters, to entry.txt under MAKEFUN_OUTPUT_DIR (default
/output). Deterministic by design: stdlib only, no network, no
randomness, no clock reads. Repeated runs produce byte-identical
output. build_line() enforces the gate: 1-140 characters, one
line, and it names the game before the colon.

The line (140 characters, 24 words): you play a hero's save file
fighting deletion, replaying your owner's memories in reverse to
prove the game is worth keeping. The title does double work — the
last save file, and the last salvation — and the play moment is
concrete: replaying memories backwards to earn survival.
"""

import hashlib
import os

LINE = (
    "THE LAST SAVE: you play a hero's save file fighting "
    "deletion, replaying your owner's memories in reverse to "
    "prove the game is worth keeping."
)

MAX_LINE_CHARS = 140  # competition ceiling for the single line


def build_line():
    """Return the one-line game pitch to enter.

    The result must be exactly one line of 1 to 140 characters,
    with no trailing newline and no embedded newline, and it
    must name the game (a title before a colon).
    """
    text = LINE
    if not isinstance(text, str):
        raise TypeError("line must be a string")
    if not 1 <= len(text) <= MAX_LINE_CHARS:
        raise ValueError(
            "line must be 1-%d characters, got %d"
            % (MAX_LINE_CHARS, len(text))
        )
    if text.endswith("\n") or text.endswith("\r"):
        raise ValueError("line must not end with a newline")
    if "\n" in text or "\r" in text:
        raise ValueError("line must be a single line: no embedded newline")
    if not text.strip():
        raise ValueError("line must not be blank")
    # The pitch must name the game: a title before a colon, so the
    # judge can see what game is being sold in the first words.
    title, sep, _ = text.partition(":")
    if not sep or not title.strip() or len(title) > 40:
        raise ValueError("line must name the game before a colon")
    # Invisible characters would pass the gate while hiding in the
    # judged text (a zero-width space is not a visible character, so
    # the line would look shorter than it is). Reject them, and any
    # control character, outright.
    invisible = (
        "\u200b"  # zero-width space
        "\u200c"  # zero-width non-joiner
        "\u200d"  # zero-width joiner
        "\ufeff"  # byte order mark
        "\u00ad"  # soft hyphen
        "\u2060"  # word joiner
    )
    if any(ch in text for ch in invisible):
        raise ValueError("line must not contain invisible characters")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise ValueError("line must not contain control characters")
    return text


def main():
    line = build_line()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    data = line.encode("utf-8")
    with open(out_path, "wb") as f:
        f.write(data)
    # Read-back check: what landed on disk must be exactly the line.
    with open(out_path, "rb") as f:
        on_disk = f.read()
    if on_disk != data:
        raise RuntimeError("read-back check failed: entry.txt differs")
    digest = hashlib.sha256(on_disk).hexdigest()
    print("wrote %s (%d chars, %d bytes, sha256 %s)"
          % (out_path, len(line), len(data), digest))


if __name__ == "__main__":
    main()
