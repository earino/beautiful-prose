"""Compare a fresh light edit with the passages the author wants to keep."""

import argparse
from difflib import unified_diff
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
RUNNER = HERE.parents[1] / "skills/beautiful-prose/scripts/run.py"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Fresh output directory for the live run")
    args = parser.parse_args()
    source = HERE / "approved.txt"
    subprocess.run(
        [sys.executable, RUNNER, source, "--mode", "light", "--out", args.output],
        check=True,
    )
    subprocess.run([sys.executable, RUNNER, "--verify", args.output], check=True)
    reference = source.read_text()
    candidate = (args.output / "manuscript" / source.name).read_text()
    print(
        "".join(
            unified_diff(
                reference.splitlines(True),
                candidate.splitlines(True),
                fromfile="approved",
                tofile="repeat",
            )
        )
    )
    cursor = 0
    for paragraph in reference.strip().split("\n\n"):
        if paragraph.startswith(
            (
                "I use LLMs",
                "If I put my name",
                "It reads the whole",
                "“We concluded",
                "“On this task",
                "Whichever version",
            )
        ):
            position = candidate.find(paragraph, cursor)
            if position < 0:
                sys.exit("Review voice or quotation change in: " + paragraph)
            cursor = position + len(paragraph)
    print("Selected passages preserved in order. Review any other differences above.")


if __name__ == "__main__":
    main()
