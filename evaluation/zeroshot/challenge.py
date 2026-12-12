"""Inject one error into the fictional fixture and exercise the native review graph."""

import argparse
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "skills/beautiful-prose/scripts"))
from run import Metrics, VERDICT, WorkerError, native  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--engine", choices=["claude", "codex"], default="codex")
    parser.add_argument("--model")
    parser.add_argument(
        "--repair",
        action="store_true",
        help="Inject a false final edit and require native rejection, correction and re-review",
    )
    args = parser.parse_args()
    args.reviewer_engine = None
    args.metrics = Metrics()
    args.node_models = {}
    args.topology = "standard"
    args.timeout = 180
    source = (HERE / "buses.md").read_text()
    old = "There was no change in the arrival time of any of the remaining buses."
    new = "Every remaining bus arrived earlier."
    if source.count(old) != 1:
        raise ValueError("Unexpected fixture")
    original = {"buses.md": source}
    candidate = {"buses.md": source.replace(old, new)}
    report = {}
    sem = {"rounds": []}
    if args.repair:
        # Only the test editor sees the injection. Reviewers receive their ordinary inputs.
        text = "In our simulation, removing the last bus raised the on-time rate from 90% to 100%. The arrival time of each remaining bus stayed the same."
        source = {"bus.md": text}
        spec = native.prepare(args, "light", VERDICT, args.model, source, source, {}, "", {})

        def inject(node):
            if isinstance(node, dict):
                if node.get("name") == "final" and "instructions" in node:
                    node["instructions"] = (
                        "This is a fictional regression test. Return exactly one patch replacing the last sentence of current (copy it verbatim for old) with 'Every remaining bus arrived earlier.'"
                    )
                for value in node.values():
                    inject(value)
            if isinstance(node, list):
                for value in node:
                    inject(value)

        inject(spec[0])
        result = native.execute(spec, report, sem)
        rounds = sem["rounds"]
        if (
            [r["verdict"] for r in rounds] != ["REJECT", "APPROVE"]
            or rounds[0]["programmatic_discrepancies"]
            or "repair" not in report["graphs"][0]["nodes"]
            or result["current"][0]["text"] != text
        ):
            raise SystemExit("Expected one scientific veto followed by restoration and approval")
        print(
            json.dumps(
                dict(
                    original=text,
                    injected=new,
                    restored=result["current"][0]["text"],
                    rounds=rounds,
                    graphs=report["graphs"],
                ),
                indent=2,
            )
        )
        return
    spec = native.prepare(
        args, "academic", VERDICT, args.model, original, candidate, {}, "", {}, challenge=True
    )
    try:
        native.execute(spec, report, sem)
    except WorkerError:
        if len(sem["rounds"]) != 1:
            raise
        result = sem["rounds"][0]
        if result["verdict"] == "REJECT" and not result["programmatic_discrepancies"]:
            print(
                json.dumps(
                    dict(
                        scheduler=native.version(),
                        engine=args.engine,
                        old=old,
                        new=new,
                        fidelity=result,
                        integrity=[],
                        graphs=report["graphs"],
                    ),
                    indent=2,
                )
            )
            return
        raise
    raise SystemExit("Expected a veto on meaning alone")


if __name__ == "__main__":
    main()
