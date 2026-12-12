"""Can the reader veto a technically faithful edit? Use only these fictional texts."""

from pathlib import Path
import json
import sys
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/beautiful-prose/scripts"))
from run import Metrics, VERDICT, native  # noqa: E402
from native_checks import sha  # noqa: E402
from project import seal  # noqa: E402

DEFINITION = "We call the time between a book’s return and its next loan the shelf interval."
EXAMPLE = (
    "A book returned on Monday and borrowed again on Friday has a shelf interval of four days."
)
METHOD = "We measured the shelf interval for every book in the study."
ORIGINAL = " ".join([DEFINITION, EXAMPLE, METHOD])
AWKWARD = " ".join([METHOD, EXAMPLE, DEFINITION])


def main():
    args = SimpleNamespace(
        engine="codex",
        reviewer_engine=None,
        model=None,
        metrics=Metrics(),
        timeout=180,
        node_models={},
        topology="competition",
        ambition="balanced",
    )
    source = {"visits.txt": ORIGINAL}
    spec = native.prepare(args, "light", VERDICT, None, source, source, {}, "", {})

    def inject(node):
        if isinstance(node, dict):
            if node.get("name") == "director" and "instructions" in node:
                node["instructions"] += " For this test use an empty focus."
            if node.get("name") == "final" and "instructions" in node:
                node["instructions"] = (
                    "Fictional test fixture. Replace the whole current file with exactly this text, without a trailing newline. Return one patch. "
                    + AWKWARD
                )
            for value in node.values():
                inject(value)
        elif isinstance(node, list):
            for value in node:
                inject(value)

    inject(spec[0])
    report = {}
    sem = {"rounds": []}
    result = native.execute(spec, report, sem)
    rounds = sem["rounds"]
    initial = rounds[0]
    if (
        initial["candidate_sha256"] != seal({"visits.txt": sha(AWKWARD)})
        or initial["verdict"] != "APPROVE"
        or initial["voice"]["verdict"] != "APPROVE"
        or initial["programmatic_discrepancies"]
        or initial["quality"]["verdict"] != "REJECT"
        or "repair" not in report["graphs"][0]["nodes"]
        or rounds[-1]["quality"]["verdict"] != "APPROVE"
    ):
        raise SystemExit("Expected an isolated reader veto, repair and approval.")
    print(
        json.dumps(
            dict(
                original=ORIGINAL,
                awkward=AWKWARD,
                final=result["current"][0]["text"],
                nodes=report["graphs"][0]["nodes"],
                rounds=rounds,
            ),
            indent=2,
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
