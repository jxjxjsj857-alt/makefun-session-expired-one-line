#!/usr/bin/env python3
"""Write the one-line expired-session notice to ``entry.txt``.

Why this line works
-------------------
The sting is not the expiry itself; it is *when* and *what follows*:

1. "at Submit" -- the failure lands at the exact moment the work was
   finished, so all of the effort is retroactively wasted rather than
   merely interrupted.
2. Three redundant chores -- "Log in, prove you're human, and refill"
   stacks authentication, a humanity check, and retyping on top of each
   other, so the reader feels the whole gauntlet in one breath.
3. "we just watched a human complete" -- the system already witnessed a
   human do the work, which makes demanding proof of humanity again the
   absurd part. The form was not lost to doubt; it was lost to a timer.

Constraints honoured
--------------------
* Exactly one line, 1-199 characters (this line is 113), plain ASCII
  punctuation, no trailing spaces.
* Deterministic, standard library only, no network or randomness, so the
  scorer always reads byte-identical output.
* The output directory comes from ``MAKEFUN_OUTPUT_DIR`` when set (and
  non-blank), otherwise ``/output``; the file is written atomically so a
  reader never observes a half-written ``entry.txt``.
"""

import os
import tempfile
from pathlib import Path

LINE = (
    "Your session expired at Submit. Log in, prove you're human, "
    "and refill the form we just watched a human complete."
)

MIN_LENGTH = 1
MAX_LENGTH = 199
DEFAULT_OUTPUT_DIR = "/output"
OUTPUT_FILENAME = "entry.txt"


def validate_line(line: str) -> str:
    """Return ``line`` unchanged, or raise if it breaks the one-line gate.

    Failing loudly here is deliberate: silently truncating or wrapping an
    over-long line would change the submitted text, whereas an exception
    makes a broken edit obvious before it can be scored.
    """
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be a single line without line breaks")
    if not MIN_LENGTH <= len(line) <= MAX_LENGTH:
        raise ValueError(
            f"entry must be {MIN_LENGTH}-{MAX_LENGTH} characters, "
            f"got {len(line)}"
        )
    if line != line.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    return line


def resolve_output_dir() -> Path:
    """Pick the output directory, ignoring a blank environment override."""
    override = os.environ.get("MAKEFUN_OUTPUT_DIR", "").strip()
    return Path(override or DEFAULT_OUTPUT_DIR)


def write_entry(output_dir: Path, line: str) -> Path:
    """Atomically write ``line`` plus a newline to ``entry.txt``.

    The text goes to a temporary file in the same directory first and is
    then moved over the target with :func:`os.replace`, which is atomic
    on the same filesystem. The temporary file is removed if anything
    fails, so no stray partial files are left behind.
    """
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / OUTPUT_FILENAME
    fd, tmp_name = tempfile.mkstemp(
        dir=output_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(line + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, target)
        # mkstemp creates the temp file with mode 0600, which the atomic
        # rename carries over; the grader runs as another user, so make
        # the final file world-readable before exiting.
        os.chmod(target, 0o644)
    except BaseException:
        Path(tmp_name).unlink(missing_ok=True)
        raise
    return target


def main() -> None:
    write_entry(resolve_output_dir(), validate_line(LINE))


if __name__ == "__main__":
    main()
