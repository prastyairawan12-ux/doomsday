#!/usr/bin/env python3
"""Doomsday prediction entry for make.fun.

Writes the chosen one-line joke to ``/output/entry.txt``:

    The world ends on a Tuesday, because the universe forgot to save
    its work and the autosave failed.

The humour is the mundane-IT explanation for the apocalypse: the
universe did not end in fire or ice, it ended because nobody saved
and the autosave — the one safety net — failed too. Tuesday is
picked because it is the most forgettable weekday, the day least
likely to be remembered as the end of everything.

The entry must stay inside the bounty gate of 1-200 characters
(it is 98 characters) and must be written verbatim, UTF-8 encoded,
with no trailing newline or extra whitespace.
"""

import hashlib
from pathlib import Path

EXPECTED = "The world ends on a Tuesday, because the universe forgot to save its work and the autosave failed."
OUTPUT_PATH = Path("/output/entry.txt")
MIN_CHARS = 1
MAX_CHARS = 200


def check_gate(text: str) -> int:
    """Validate *text* against the 1-200 character gate.

    Returns the character count on success. Raises ValueError with
    a specific message naming the actual count and the allowed
    range, so a gate failure is never ambiguous about what went wrong.
    """
    char_count = len(text)
    if char_count < MIN_CHARS:
        raise ValueError(
            f"gate check failed: entry is empty ({char_count} chars); "
            f"gate requires {MIN_CHARS}-{MAX_CHARS} chars"
        )
    if char_count > MAX_CHARS:
        raise ValueError(
            f"gate check failed: entry is {char_count} chars, "
            f"{char_count - MAX_CHARS} over the {MAX_CHARS}-char limit "
            f"(gate: {MIN_CHARS}-{MAX_CHARS} chars)"
        )
    return char_count


def sha256_hex(data: bytes) -> str:
    """Return the lowercase hex SHA-256 digest of *data*."""
    return hashlib.sha256(data).hexdigest()


def verify_after_write(expected_text: str, path: Path) -> tuple[int, int, str]:
    """Re-read *path* and verify it is byte-identical to *expected_text*.

    Checks, in order: the file exists, its bytes decode as UTF-8,
    its character count matches, its byte length matches, and its
    exact bytes match. Each failure raises SystemExit with a message
    naming the specific check that failed and the values observed.

    Returns ``(char_count, byte_count, sha256_hex)`` of the written
    file on success.
    """
    if not path.is_file():
        raise SystemExit(
            f"verify-after-write failed: {path} does not exist after writing"
        )
    try:
        written_bytes = path.read_bytes()
    except OSError as exc:
        raise SystemExit(
            f"verify-after-write failed: could not read {path}: {exc}"
        ) from exc
    expected_bytes = expected_text.encode("utf-8")
    if len(written_bytes) != len(expected_bytes):
        raise SystemExit(
            "verify-after-write failed: byte length mismatch: "
            f"wrote {len(written_bytes)} bytes, expected {len(expected_bytes)} bytes"
        )
    try:
        written_text = written_bytes.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SystemExit(
            f"verify-after-write failed: {path} is not valid UTF-8: {exc}"
        ) from exc
    if len(written_text) != len(expected_text):
        raise SystemExit(
            "verify-after-write failed: character count mismatch: "
            f"wrote {len(written_text)} chars, expected {len(expected_text)} chars"
        )
    if written_bytes != expected_bytes:
        raise SystemExit(
            "verify-after-write failed: content mismatch: "
            f"{path} bytes differ from the expected entry text"
        )
    return len(written_text), len(written_bytes), sha256_hex(written_bytes)


def main() -> None:
    char_count = check_gate(EXPECTED)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        OUTPUT_PATH.write_bytes(EXPECTED.encode("utf-8"))
    except OSError as exc:
        raise SystemExit(
            f"write failed: could not write {char_count} chars to {OUTPUT_PATH}: {exc}"
        ) from exc
    written_chars, written_bytes, digest = verify_after_write(EXPECTED, OUTPUT_PATH)
    print(
        f"Wrote {written_chars} chars ({written_bytes} bytes) "
        f"to {OUTPUT_PATH} (sha256: {digest})"
    )


if __name__ == "__main__":
    main()
