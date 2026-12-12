#!/usr/bin/env python3
"""Compare original and candidate sections in blind, reproducibly shuffled order."""

import argparse
import collections
import json
from pathlib import Path
import random
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
SEED = 41571
AXES = (
    "comprehension",
    "coherence",
    "conceptual sequencing",
    "reader interest",
    "elegance",
    "rhythm",
    "precision",
    "authorial voice",
    "scientific fidelity",
    "restraint",
)


def schema():
    row = {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "id": {"type": "string"},
            "preference": {"type": "string", "enum": ["A", "B", "tie"]},
            "explanation": {"type": "string"},
            "fidelity_concern": {"type": "string"},
        },
        "required": ["id", "preference", "explanation", "fidelity_concern"],
    }
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": {"judgments": {"type": "array", "items": row}},
        "required": ["judgments"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--markdown", type=Path, required=True)
    parser.add_argument("--latex", type=Path, required=True, help="Edited project directory")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--mirror",
        action="store_true",
        help="Reverse both A/B assignments for a second fresh judge",
    )
    opt = parser.parse_args()
    opt.out.mkdir(parents=True, exist_ok=False)
    tasks = json.loads((ROOT / "fixtures/tasks.json").read_text())
    rng = random.Random(SEED)

    def join_tex(root):
        return "\n".join(
            (root / p).read_text()
            for p in ("main.tex", "sections/measure.tex", "sections/limits.tex")
        )

    bundles = {
        "library": [(ROOT / "fixtures/markdown/paper.md").read_text(), opt.markdown.read_text()],
        "latex": [join_tex(ROOT / "fixtures/latex"), join_tex(opt.latex)],
    }
    versions = {}
    letters = {}
    for key, texts in bundles.items():
        items = list(zip(("original", "edited"), texts))
        rng.shuffle(items)
        if opt.mirror:
            items.reverse()
        letters[key] = dict(zip("AB", (kind for kind, _ in items)))
        versions[key] = dict(zip("AB", (content for _, content in items)))
    entries = []
    orientation = {}
    for case, title, _, expectation in tasks:
        bundle = "latex" if case == "06" else "library"
        orientation[case] = letters[bundle]
        entries.append({"id": case, "document": bundle, "topic": title, "task": expectation})
    rng.shuffle(entries)
    header = (
        "Independently judge these synthetic passage pairs for readers of an academic and narrative "
        "nonfiction collection. The per-pair task describes factual constraints and intended effects. "
        "Consider these dimensions: " + ", ".join(AXES) + ". Put factual meaning before stylistic "
        "preferences. Select A, B or tie and name a concrete textual reason. Mark any possible "
        "content drift separately; say 'none' if no concern. Identical versions tie. "
        "Each labeled document is complete. Redistributed sections and renamed headings may accomplish "
        "a topic elsewhere; follow these across section boundaries. Evaluate each case in its full "
        "argument context. Perform no tool calls. Do not infer the roles of the candidates. Give one row per ID."
    )
    packet = (
        header + "\n" + json.dumps({"versions": versions, "cases": entries}, ensure_ascii=False)
    )
    (opt.out / "packet.txt").write_text(packet)
    (opt.out / "key.json").write_text(json.dumps(orientation, indent=2))
    with tempfile.TemporaryDirectory() as opaque:
        work = Path(opaque)
        spec, output = work / "schema.json", work / "answer.json"
        spec.write_text(json.dumps(schema()))
        cmd = [
            "codex",
            "exec",
            "--ephemeral",
            "--ignore-user-config",
            "--skip-git-repo-check",
            "--sandbox",
            "read-only",
            "--color",
            "never",
            "--json",
            "-C",
            str(work),
            "--output-schema",
            str(spec),
            "-o",
            str(output),
            "-",
        ]
        run = subprocess.run(cmd, input=packet, text=True, capture_output=True, timeout=600)
        if run.returncode or not output.is_file():
            raise SystemExit(f"Blind judge failed ({run.returncode}); no preference result.")
        events = [json.loads(line) for line in run.stdout.splitlines() if line.startswith("{")]
        if any(
            event.get("item", {}).get("type")
            in {"command_execution", "mcp_tool_call", "web_search", "file_change"}
            for event in events
        ):
            raise SystemExit("Judge used a tool; discard this comparison.")
        (opt.out / "judge-events.jsonl").write_text(run.stdout)
        rows = json.loads(output.read_text())["judgments"]
    if sorted(r["id"] for r in rows) != sorted(orientation):
        raise ValueError("Judge did not assess the exact case set.")
    for row in rows:
        key = row["preference"]
        row["preferred_version"] = "tie" if key == "tie" else orientation[row["id"]][key]
    (opt.out / "judgments.json").write_text(
        json.dumps(sorted(rows, key=lambda x: x["id"]), indent=2)
    )
    print(dict(collections.Counter(r["preferred_version"] for r in rows)))


if __name__ == "__main__":
    main()
