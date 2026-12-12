"""Recompute the display from the blind ballots and check the recorded mixed repair."""

import argparse
import json
from itertools import combinations
from pathlib import Path
from mixed import definition, example, method, clear, mixed, original
from measure import HERE, schedule
from native_checks import transform, sha
from project import difference, seal


def load(folder):
    ballots = []
    for row, label, turn, left in schedule():
        path = folder / f"{row['id']}-{label}-{turn}.json"
        ballots.append(json.loads(path.read_text()))
    return ballots


def replay(ballots):
    pairs = {}
    agenda = list(schedule())
    assert len(agenda) == len(ballots) == 80
    for (row, label, turn, left), item in zip(agenda, ballots):
        assert (item["id"], item["label"], item["turn"]) == (row["id"], label, turn)
        assert item["slot"] == ("LEFT" if left else "RIGHT")
        decoded = transform(
            "quality",
            dict(candidate_slot=item["slot"], preference=item["preference"], advice=item["advice"]),
        )
        assert item["outcome"] == decoded["output"]["reader_outcome"]
        pairs.setdefault((row["id"], label), []).append(item["outcome"])
    assert len(pairs) == 20 and all(len(x) == 4 for x in pairs.values())
    for label in ["defect", "control"]:
        subset = [v for (_, k), v in pairs.items() if k == label]
        print(
            label,
            "first",
            sum(v[0] == "original" for v in subset),
            "/10",
            "all",
            sum(x == "original" for v in subset for x in v),
            "/40",
        )
        for (case, k), votes in pairs.items():
            if k == label:
                print(case, " ".join(x[0] for x in votes))
    for label, decision in [("vote", lambda x: x), ("veto", lambda x: x == "original")]:
        counts = [0, 0]
        for votes in pairs.values():
            for i, j in combinations(range(4), 2):
                counts[(i - j) % 2] += decision(votes[i]) != decision(votes[j])
        print(
            label,
            "unstable pairs",
            sum(len(set(map(decision, v))) > 1 for v in pairs.values()),
            "/20",
            "same side",
            counts[0],
            "/40",
            "reversed",
            counts[1],
            "/80",
            "total",
            sum(counts),
            "/120",
        )


def repair():
    data = json.loads((HERE / "mixed.json").read_text())
    assert data["original"] == original and data["mixed"] == mixed
    assert data["final"] == " ".join([definition, example, method, clear])
    assert len(data["rounds"]) == 2 and data["nodes"].count("repair") == 1
    for record, text, preferred in zip(
        data["rounds"], [mixed, data["final"]], ["original", "candidate"]
    ):
        source = {"study.txt": text}
        patch, hunks = difference({"study.txt": original}, source)
        assert patch and sha(patch) == record["diff_sha256"]
        assert seal({"study.txt": sha(text)}) == record["candidate_sha256"]
        assert set(hunks) == set(record["checks"])
        assert record["quality"]["preferred"] == preferred
        assert record["verdict"] == record["voice"]["verdict"] == "APPROVE"
        assert not record["programmatic_discrepancies"]
    path = HERE.parents[1] / "docs/recording.js"
    recording = json.loads(
        path.read_text().strip().removeprefix("const recording = ").removesuffix(";")
    )
    assert [n["name"] for n in recording["nodes"]] == data["nodes"]
    assert recording["duration"] == 45831
    assert all(0 <= n["start"] <= n["end"] <= recording["duration"] for n in recording["nodes"])
    assert recording["drafts"] == [
        original,
        data["final"].replace("median.", "median shelf interval."),
        mixed,
        data["final"],
    ]
    print("Both nonempty diffs, candidate hashes and replay snapshots verified.")


def matrix(data):
    from html import escape

    labels = [
        "Late definition",
        "Redundancy",
        "Scrambled syntax",
        "Ambiguous pronoun",
        "Nominalization",
        "Buried finding",
        "Choppy steps",
        "Jargon",
        "Digression",
        "Negative phrasing",
    ]
    symbols = {
        "original": ("veto", "V", "Veto"),
        "candidate": ("keep", "E", "Edit"),
        "tie": ("tie", "=", "Tie"),
    }

    def row(case, key):
        ballots = [b for b in data if b["id"] == case["id"] and b["label"] == key]
        result = []
        for b in ballots:
            css, symbol, title = symbols[b["outcome"]]
            result.append(f'<i class="{css}" title="{title}">{symbol}</i>')
        return '<span class="votes">' + "".join(result) + "</span>"

    lines = [
        '<div id="ballots">',
        '<div class="matrix-head label"><span>Test</span><span>Planted</span><span>Control</span></div>',
    ]
    for label, case in zip(labels, json.loads((HERE / "cases.json").read_text()), strict=True):
        lines.append(
            f"<details><summary><span>{label}</span>{row(case, 'defect')}{row(case, 'control')}</summary>"
        )
        for name, key in [("Original", "original"), ("Planted", "defect"), ("Control", "control")]:
            lines.append(f"<p><b>{name}</b> · {escape(case[key])}</p>")
        lines.append("</details>")
    return "\n".join(lines + ["</div>"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--collect", type=Path, help="Summarize a new directory of votes")
    args = parser.parse_args()
    data = load(args.collect) if args.collect else json.loads((HERE / "ballots.json").read_text())
    replay(data)
    repair()
    if not args.collect:
        assert matrix(data) in (HERE.parents[1] / "docs/graph.html").read_text()


if __name__ == "__main__":
    main()
