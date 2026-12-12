"""Run a fixed editorial matrix once. Existing reports, including holds, stay intact."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
RUN = ROOT / "skills/beautiful-prose/scripts/run.py"
CASES = {
    "buses": ("academic", "evaluation/zeroshot/buses.md"),
    "essay": ("essay", "evaluation/fixtures/essay/essay.md"),
    "manual": ("full", "evaluation/fixtures/expansion/measure.md"),
}
LEVELS = ("restrained", "balanced", "bold", "radical")


def run(root, case, level):
    mode, path = CASES[case]
    dest = root / (case + "-" + level)
    if not dest.exists():
        subprocess.run(
            [
                sys.executable,
                str(RUN),
                str(ROOT / path),
                "--mode",
                mode,
                "--ambition",
                level,
                "--backend",
                "zeroshot",
                "--topology",
                "competition",
                "--out",
                str(dest),
            ],
            check=False,
        )
    report = json.loads((dest / "report.json").read_text())
    if report["status"] == "PASS":
        subprocess.run([sys.executable, str(RUN), "--verify", str(dest)], check=True)
    return report["status"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    args.output.mkdir(mode=0o700, parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(
            pool.map(lambda pair: run(args.output, *pair), product(CASES, reversed(LEVELS)))
        )
    if any(status != "PASS" for status in results):
        raise SystemExit("Some runs require review. Keep all results.")
