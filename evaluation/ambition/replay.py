"""Recompute the website data and check votes, seals and veto records offline."""

import argparse
import hashlib
import json
from pathlib import Path
from experiment import CASES, LEVELS, ROOT
from compare import ballot

HERE = Path(__file__).resolve().parent
RECORDS = HERE / "records"
WEB = ROOT / "docs/ambition-data.js"


def sha(s):
    return hashlib.sha256(s.encode()).hexdigest()


def verify_records(row):
    drafts = row["pools"]["drafts"]["versions"]
    _, path = CASES[row["case"]]
    original = (ROOT / path).read_text()
    if drafts["original"] != original:
        raise ValueError("Original differs from fixture")
    for level in LEVELS:
        record = row["records"][level]
        if record["status"] != "PASS":
            if level in drafts:
                raise ValueError("Held text cannot appear as approved")
            continue
        last = record["rounds"][-1]

        def seal(text):
            return sha(json.dumps({Path(path).name: sha(text)}, sort_keys=True))

        if last["original_sha256"] != seal(original) or last["reviewed_text_sha256"] != seal(
            drafts[level]
        ):
            raise ValueError("Recorded text differs from reviewed bytes")
        if (
            last["programmatic_discrepancies"]
            or last["objections"]
            or any(x["verdict"] != "APPROVE" for x in (last, last["voice"], last["quality"]))
        ):
            raise ValueError("Unresolved veto")


def display_pool(row, kind):
    pool = row["pools"][kind]
    options, order = ballot(row, kind, False)
    models = {}
    if len(options) > 1:
        for vote in pool["votes"]:
            expected = ballot(row, kind, vote["reverse"])[1]
            if vote["order"] != expected or expected[vote["choice"]] != vote["picked"]:
                raise ValueError("Incorrect vote mapping")
            name = vote["model"]
            key = next(k for k, v in order.items() if v == vote["picked"])
            pair = models.setdefault(name, [None, None])
            index = int(vote["reverse"])
            if pair[index] is not None:
                raise ValueError("Duplicated judgment")
            pair[index] = key
        if len(models) != 2 or any(None in v for v in models.values()):
            raise ValueError("Incomplete paired vote")
    return dict(order=order, versions=pool["versions"], picks=models)


def render():
    pages = {}
    for case in CASES:
        row = json.loads((RECORDS / (case + ".json")).read_text())
        verify_records(row)
        pages[case] = dict(pools={kind: display_pool(row, kind) for kind in row["pools"]})
    challenge = json.loads((RECORDS / "quality.json").read_text())
    first, last = challenge["rounds"][0], challenge["rounds"][-1]
    if (
        first["verdict"] != "APPROVE"
        or first["voice"]["verdict"] != "APPROVE"
        or first["quality"]["verdict"] != "REJECT"
        or last["quality"]["verdict"] != "APPROVE"
        or challenge["original"] != challenge["final"]
    ):
        raise ValueError("Unexpected reader challenge result")
    pages["challenge"] = {k: challenge[k] for k in ("original", "awkward", "final")}
    return "const study = " + json.dumps(pages, indent=2, ensure_ascii=False) + ";\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    text = render()
    if args.write:
        WEB.write_text(text)
    elif WEB.read_text() != text:
        raise SystemExit("Stale replay data")
    print("Verified manuscript seals, reader decisions and ballot assignments.")
