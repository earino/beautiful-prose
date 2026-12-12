"""Blind, counterbalanced model preferences. Publish only the fictional fixtures."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path
import random
import subprocess
import sys

from experiment import CASES, LEVELS, ROOT, RUN

sys.path.insert(0, str(RUN.parent))
from ambition import labels  # noqa: E402
from orchestration import MODELS, selector_prompt  # noqa: E402
from workers import call  # noqa: E402

SEED = 719303
DRAFT_PROMPT = """Which version would you publish for a reader of this genre? Evaluate how easily the explanation unfolds, what keeps you reading, rhythm and the author's individual voice. Prefer precision over drama. Do not reward novelty, familiarity, length or polish for its own sake. Return one uppercase choice letter and a short reason comparing specific wording with its closest rival. Do not rewrite."""


def collect(root, case):
    mode, path = CASES[case]
    original = (ROOT / path).read_text()
    drafts = {"original": original}
    records = {}
    for level in LEVELS:
        folder = root / (case + "-" + level)
        report = json.loads((folder / "report.json").read_text())
        if (
            Path(report["input"]).resolve() != (ROOT / path).resolve()
            or report["ambition"] != level
            or report["editorial_mode"] != mode
        ):
            raise ValueError("Wrong run for " + folder.name)
        rounds = json.loads((folder / "semantic-verification.json").read_text())["rounds"]
        records[level] = dict(
            status=report["status"],
            rounds=rounds,
            contest=report.get("contest"),
            calls=report["metrics"]["call_count"],
            usage=report["graphs"][0]["usage"],
        )
        if report["status"] == "PASS":
            subprocess.run([sys.executable, str(RUN), "--verify", str(folder)], check=True)
            drafts[level] = (folder / "manuscript" / Path(path).name).read_text()
    pools = {"drafts": dict(versions=drafts, context="")}
    contest = records["radical"]["contest"]
    if contest and "options" in contest:
        versions = {contest["origins"][key]: text for key, text in contest["options"].items()}
        before, after = original.split(versions["original"])
        pools["selector"] = dict(
            versions=versions, context=before[-800:] + "[PASSAGE]" + after[:800]
        )
    return dict(case=case, mode=mode, records=records, pools=pools)


def ballot(data, kind, reverse):
    pool = data["pools"][kind]
    # Group byte-identical options before shuffling so duplicates cannot split a vote.
    unique = {}
    for origin, text in pool["versions"].items():
        unique.setdefault(text, []).append(origin)
    texts = list(unique)
    random.Random(str(SEED) + data["case"] + kind).shuffle(texts)
    if reverse:
        texts.reverse()
    letters = labels(len(texts))
    return dict(zip(letters, texts)), dict(zip(letters, [unique[text] for text in texts]))


def judge(folder, data, kind, engine, reverse):
    options, origins = ballot(data, kind, reverse)
    if len(options) == 1:
        return dict(identical=True)
    name = f"{data['case']}-{kind}-{engine}-{int(reverse)}.json"
    path = folder / name
    prompt = selector_prompt("".join(options)) if kind == "selector" else DRAFT_PROMPT
    packet = dict(mode=data["mode"], context=data["pools"][kind]["context"], options=options)
    if path.exists():
        saved = json.loads(path.read_text())
        if saved["input"] != packet or saved["prompt"] != prompt:
            raise ValueError("Stale vote cache in " + name)
        result = saved["result"]
    else:
        result = call(
            engine,
            "independent reader",
            prompt + " Return JSON with keys choice and reason.",
            packet,
            240,
            MODELS[engine],
        )
        path.write_text(
            json.dumps(dict(input=packet, prompt=prompt, result=result), ensure_ascii=False)
        )
    choice = result["choice"]
    if (
        choice not in options
        or not isinstance(result["reason"], str)
        or not result["reason"].strip()
    ):
        raise ValueError("Invalid ballot in " + name)
    return dict(
        model=MODELS[engine],
        reverse=reverse,
        order=origins,
        choice=choice,
        picked=origins[choice],
        reason=result["reason"],
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("--jobs", type=int, default=2)
    args = parser.parse_args()
    data = collect(args.root, args.case)
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for kind, group in data["pools"].items():
            jobs = list(product(("codex", "claude"), (False, True)))
            group["votes"] = list(pool.map(lambda pair: judge(args.root, data, kind, *pair), jobs))
    (args.root / (args.case + ".json")).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    )


if __name__ == "__main__":
    main()
