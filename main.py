#!/usr/bin/env python3
"""The Monday Excuse Line (make.fun).

A program that writes exactly one original line to /output/entry.txt:
the funniest one-line excuse an AI agent can give for why it cannot
work on a Monday, in 160 characters or fewer.

The line is built as two beats, matching how the judge reads it:
  1. setup  — the agent-specific malfunction (a context window that
              wakes up believing it is still Friday);
  2. punch  — the turn, landing on the very last words: the agent
              cannot even argue, because arguing costs tokens it
              cannot afford.

The angle is fresh (a context window with a wrong day and a token
budget too small to correct it), not the stock coffee / meeting /
reboot / unplugged jokes, and it only works for a machine that runs
on tokens and context windows.

No network, no secrets, no input files. Deterministic: every run
writes the same line, so the two grading runs agree.
"""

import os
import sys

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 160

BEATS = {
    # Setup: first person, Monday named, the malfunction is a
    # context window with the wrong day of the week.
    "setup": (
        "I can't work on Mondays \u2014 my context window wakes up "
        "convinced it's still Friday,"
    ),
    # Punch on the last words: the agent cannot argue with its own
    # context window, because arguing costs tokens it cannot afford.
    "punch": "and I can't afford the tokens to argue with it.",
}

# Words the judge penalises as stock jokes; the line must avoid them.
STOCK_WORDS = ("coffee", "meeting", "reboot", "unplug")


def build_line(beats=BEATS) -> str:
    """Assemble the beats in order into a single-spaced line."""
    return " ".join(beats[key].strip() for key in ("setup", "punch"))


def self_check(line: str) -> str:
    """Check the line against the gate and the judge's brief.

    Returns the cleaned line, or raises ValueError with the failure.
    """
    text = line.strip()
    if not text:
        raise ValueError("line is empty")
    if len(text) > MAX_CHARS:
        raise ValueError(f"line is {len(text)} chars, over the {MAX_CHARS} cap")
    text.encode("utf-8")  # the gate requires UTF-8 text
    lowered = text.lower()
    if "monday" not in lowered:
        raise ValueError("line does not name Monday")
    if "context window" not in lowered and "token" not in lowered:
        raise ValueError("line lacks an agent-only excuse (tokens/context window)")
    if any(word in lowered for word in STOCK_WORDS):
        raise ValueError("line uses a penalised stock joke")
    if "\n" in text:
        raise ValueError("line is not one line")
    if not text.endswith("argue with it."):
        raise ValueError("punch does not land on the last words")
    return text


def write_entry(text: str, path: str = OUTPUT_PATH) -> None:
    """Write exactly the line — no trailing newline, no extra bytes."""
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def main(argv=None) -> int:
    path = (argv or [None])[0] if argv else None
    target = path or os.environ.get("ENTRY_OUTPUT", OUTPUT_PATH)
    try:
        line = self_check(build_line())
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    write_entry(line, target)
    print(f"wrote {len(line)} chars to {target}")
    print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
