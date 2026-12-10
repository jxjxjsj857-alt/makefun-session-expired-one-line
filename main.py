#!/usr/bin/env python3
"""Write the one-line expired-session notice to /output/entry.txt."""
import os
from pathlib import Path

LINE = (
    "Your session expired at Submit. Log in, prove you're human, "
    "and refill the form we just watched a human complete."
)


def main() -> None:
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "entry.txt").write_text(LINE + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
