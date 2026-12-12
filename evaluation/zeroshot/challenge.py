"""Inject one error into the fictional fixture and exercise the real review graph."""

import argparse
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "skills/beautiful-prose/scripts"))
from run import Graph, Metrics, assess, difference, review, version  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", choices=["claude", "codex"], default="codex")
    parser.add_argument("--model")
    args = parser.parse_args()
    args.reviewer_engine = args.reviewer_model = None
    args.metrics = Metrics()
    args.backend = "zeroshot"
    args.timeout = 180
    source = (HERE / "buses.md").read_text()
    old = "There was no change in the arrival time of any of the remaining buses."
    new = "Every remaining bus arrived earlier."
    if source.count(old) != 1:
        raise ValueError("Unexpected fixture")
    original = {"buses.md": source}
    candidate = {"buses.md": source.replace(old, new)}
    patch, hunks = difference(original, candidate)
    trace = []
    engine = version()
    with Graph(args, trace, [("fidelity", "integrity")]) as graph:
        result = assess(
            args,
            graph,
            lambda: review(args, original, candidate, {}, patch, hunks),
            original,
            candidate,
            "",
            args.model,
            False,
        )
    print(
        json.dumps(dict(scheduler=engine, engine=args.engine, old=old, new=new, **result), indent=2)
    )
    if result["integrity"] or result["fidelity"]["verdict"] != "REJECT":
        raise SystemExit("Expected a veto on meaning alone")


if __name__ == "__main__":
    main()
