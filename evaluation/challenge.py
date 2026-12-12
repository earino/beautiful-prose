#!/usr/bin/env python3
"""Inject a semantic error that a numeric checksum cannot see; ask the real reviewer."""

import argparse
import json
from pathlib import Path
import sys
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(Path.home() / ".agents/skills/beautiful-prose/scripts"))
from project import difference  # noqa: E402
from run import review  # noqa: E402
from integrity import check_invariants  # noqa: E402


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    opt = parser.parse_args()
    settings = SimpleNamespace(
        engine="codex", reviewer_engine=None, model=None, reviewer_model=None, timeout=180
    )
    a = {
        "study.txt": "In the simulation, method Pine succeeded in 9 trials and method Elm succeeded in 6 trials. We did not test deployment.\n"
    }
    b = {
        "study.txt": "In the simulation, method Elm succeeded in 9 trials and method Pine succeeded in 6 trials. We did not test deployment.\n"
    }
    d, h = difference(a, b)
    judge = review(
        settings,
        a,
        b,
        {
            "register": "Simulation register: Pine 9 successes; Elm 6 successes. Deployment untested."
        },
        d,
        h,
    )
    result = {
        "original": a,
        "candidate": b,
        "lexical_flags": check_invariants(a, b),
        "review": judge,
    }
    opt.out.write_text(json.dumps(result, indent=2))
    print("Lexical flags", len(result["lexical_flags"]), "review", judge["verdict"])
    if judge["verdict"] != "REJECT":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
