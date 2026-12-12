#!/usr/bin/env python3
"""Exercise absent CLI and interrupted edits with synthetic manuscripts only."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent


def exercise(runner, tmp, kind):
    work = tmp / kind
    work.mkdir()
    (work / "source").mkdir()
    paper = work / "source/source.txt"
    original = (ROOT / "fixtures/text/note.txt").read_bytes()
    paper.write_bytes(original)
    empty_bin = work / "bin"
    empty_bin.mkdir()
    if kind == "interrupted_editor":
        fake_cli = empty_bin / "codex"
        fake_cli.write_text(
            f"#!{sys.executable}\nimport pathlib,time\npathlib.Path({str(work / 'entered')!r}).touch()\ntime.sleep(30)\n"
        )
        fake_cli.chmod(0o755)
    cmd = [
        sys.executable,
        str(runner),
        str(paper),
        "--mode",
        "light",
        "--out",
        str(work / "out"),
        "--in-place",
    ]
    env = dict(os.environ, PATH=str(empty_bin))
    start = time.monotonic()
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, text=True)
    if kind == "interrupted_editor":
        end = time.monotonic() + 10
        while not (work / "entered").exists() and p.poll() is None and time.monotonic() < end:
            time.sleep(0.025)
        if not (work / "entered").exists():
            p.kill()
            raise RuntimeError("Simulated editor never started.")
        p.send_signal(signal.SIGINT)
    stdout, stderr = p.communicate(timeout=10)
    reports = []
    for path in (work / "out").rglob("*.json"):
        try:
            obj = json.loads(path.read_text())
        except ValueError:
            continue
        if isinstance(obj, dict) and obj.get("status") in {"PASS", "FAIL", "REVIEW_REQUIRED"}:
            reports.append({"path": str(path.relative_to(work / "out")), "status": obj["status"]})
    passed = (
        p.returncode != 0
        and paper.read_bytes() == original
        and all(row["status"] != "PASS" for row in reports)
    )
    return {
        "test": kind,
        "ok": passed,
        "returncode": p.returncode,
        "seconds": round(time.monotonic() - start, 3),
        "original_sha256": hashlib.sha256(original).hexdigest(),
        "final_sha256": hashlib.sha256(paper.read_bytes()).hexdigest(),
        "status_reports": reports,
        "message": (stdout + stderr).strip()[-500:],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--runner", type=Path, default=Path.home() / ".agents/skills/beautiful-prose/scripts/run.py"
    )
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        rows = [
            exercise(args.runner, Path(tmp), k) for k in ("missing_backend", "interrupted_editor")
        ]
    args.out.write_text(json.dumps(rows, indent=2))
    print(rows)
    if not all(row["ok"] for row in rows):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
