#!/usr/bin/env python3
"""Entry program for the make.fun bounty "Funniest Late Excuse".

Reads the excuse stored in entry.txt beside this file, checks it
against the bounty gate (UTF-8 text of 1 to 199 characters, not only
whitespace, one single line), then writes it unchanged to
/output/entry.txt and reads the written file back to prove the bytes
on disk are exactly the bytes that were checked.

The excuse itself: a goldfish takes the car keys hostage and releases
them only for two flakes and a written apology. It says the lateness
in its first three words, escalates to an absurd hostage negotiation,
and saves the most ridiculous ransom item for the very end.
"""

from pathlib import Path
import re
import sys

LIMIT = 199
HERE = Path(__file__).resolve().parent
ENTRY_FILE = HERE / "entry.txt"
DESTINATIONS = [Path("/output/entry.txt"), HERE / "output" / "entry.txt"]


def read_entry() -> str:
    """Return the entry text; one trailing newline in the file is tolerated."""
    text = ENTRY_FILE.read_bytes().decode("utf-8")
    if text.endswith("\n"):
        text = text[:-1]
    return text


def validate(text: str) -> list[str]:
    """Collect every way the text breaks the gate or the brief."""
    issues = []
    if not text.strip():
        issues.append("entry is blank or whitespace only")
    if not 1 <= len(text) <= LIMIT:
        issues.append(
            f"entry has {len(text)} characters; the gate allows 1 to {LIMIT}"
        )
    if "\n" in text or "\r" in text:
        issues.append("entry must be a single line")
    # The brief scores an excuse for being late before anything else;
    # if a later edit drops the frame, fail here rather than submit a
    # line that is no longer an excuse.
    if not re.search(r"\blate\b", text.lower()):
        issues.append("entry never says it is late")
    # The brief also insists the joke land in one sentence: exactly one
    # sentence-ending mark, and it must close the line.
    if sum(text.count(mark) for mark in ".!?") != 1 or not text.endswith("."):
        issues.append("entry must be one sentence ending in a period")
    return issues


def write_out(text: str) -> Path:
    payload = text.encode("utf-8")
    last_error = None
    for dest in DESTINATIONS:
        try:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(payload)
            return dest
        except OSError as exc:
            last_error = exc
    raise OSError(f"could not write the entry anywhere: {last_error}")


def main() -> int:
    try:
        text = read_entry()
    except (OSError, UnicodeDecodeError) as exc:
        print(f"error: cannot read entry.txt: {exc}", file=sys.stderr)
        return 1
    issues = validate(text)
    if issues:
        for issue in issues:
            print(f"error: {issue}", file=sys.stderr)
        return 1
    try:
        dest = write_out(text)
    except OSError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    if dest.read_bytes() != text.encode("utf-8"):
        print("error: written file differs from the checked entry", file=sys.stderr)
        return 1
    print(text)
    print(f"({len(text)} characters, {len(text.encode('utf-8'))} bytes -> {dest})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
