"""Inject one mixed edit into the native light competition graph."""

import sys
import json
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "skills/beautiful-prose/scripts"))
from run import Metrics, VERDICT, native
from native_checks import sha
from project import seal

definition = "We call the time between a book’s return and its next loan the shelf interval."
example = (
    "A book returned on Monday and borrowed again on Friday has a shelf interval of four days."
)
method = "We measured the shelf interval for every book in the study."
wordy = "For the purpose of calculating the median, we made use of the loan records."
clear = "We used the loan records to calculate the median."
original = " ".join([definition, example, method, wordy])
mixed = " ".join([method, example, definition, clear])


def settings():
    return SimpleNamespace(
        engine="codex",
        reviewer_engine=None,
        model=None,
        metrics=Metrics(),
        timeout=180,
        node_models={},
        topology="competition",
        ambition="balanced",
    )


def main():
    source = {"study.txt": original}
    spec = native.prepare(settings(), "light", VERDICT, None, source, source, {}, "", {})

    def inject(node):
        if isinstance(node, dict):
            if node.get("name") == "director" and "instructions" in node:
                node["instructions"] += " For this test use an empty focus."
            if node.get("name") == "final" and "instructions" in node:
                node["instructions"] = (
                    "Fictional test fixture. Replace the whole current file with exactly this text, without a trailing newline. Return one patch. "
                    + mixed
                )
            for v in node.values():
                inject(v)
        if isinstance(node, list):
            for v in node:
                inject(v)

    inject(spec[0])
    report = {}
    sem = {"rounds": []}
    result = native.execute(spec, report, sem)
    assert sem["rounds"][0]["candidate_sha256"] == seal({"study.txt": sha(mixed)})
    print(
        json.dumps(
            dict(
                original=original,
                mixed=mixed,
                final=result["current"][0]["text"],
                nodes=report["graphs"][0]["nodes"],
                rounds=sem["rounds"],
            ),
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
