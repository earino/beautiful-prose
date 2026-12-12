"""Fresh native reader sessions. Store one raw ballot per pair and presentation."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from mixed import settings, native, VERDICT
from native_checks import files, transform

HERE = Path(__file__).parent


def isolate():
    graph, runtime = native.build(settings(), "light", VERDICT, None)

    def find(obj):
        if isinstance(obj, dict):
            if obj.get("name") == "reader" and "instructions" in obj:
                return obj
            obj = list(obj.values())
        if isinstance(obj, list):
            for item in obj:
                found = find(item)
                if found:
                    return found

    reader = find(graph)
    graph["initialInput"] = reader["input"]
    state = {**reader["input"]["fields"], **reader["output"]["fields"]}
    root = graph["root"]
    root["state"]["fields"] = state
    root["children"] = [
        reader,
        dict(
            kind="succeed",
            name="ballot",
            output=reader["output"],
            bindings=native.inputs(["preference", "advice"]),
        ),
    ]
    runtime["nodes"] = {"reader": runtime["nodes"]["reader"]}
    return graph, runtime


def vote(left, right):
    graph, runtime = isolate()
    packet = dict(mode="light", left=files({"study.txt": left}), right=files({"study.txt": right}))
    env = dict(os.environ, BEAUTIFUL_PROSE_WORKER="1")
    for key in ["OPENAI_API_KEY", "ANTHROPIC_API_KEY", "ANTHROPIC_AUTH_TOKEN"]:
        env.pop(key, None)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder / "work").mkdir()
        for key, data in zip(["graph", "runtime", "input"], [graph, runtime, packet]):
            (folder / key).write_text(json.dumps(data))
        command = [
            "zeroshot",
            "run",
            "--title",
            "Blind reading",
            "--workspace",
            "--cwd",
            "work",
            "--no-environment",
            "--graph",
            "graph",
            "--runtime-config",
            "runtime",
            "--input",
            "input",
        ]
        result = subprocess.run(command, cwd=tmp, capture_output=True, env=env, timeout=240)
        if result.returncode:
            raise RuntimeError("Zeroshot reader failed")
        status = [
            json.loads(line)["status"]
            for line in result.stdout.splitlines()
            if line.startswith(b"{") and "status" in json.loads(line)
        ][-1]
        assert status["phase"] == "finished" and status["terminalResult"]["status"] == "succeeded"
        return status["terminalResult"]["output"]


def schedule():
    for turn in range(4):
        for i, row in enumerate(json.loads((HERE / "cases.json").read_text())):
            for j, label in enumerate(["defect", "control"]):
                left = (i + j + turn) % 2 == 0
                yield row, label, turn, left


def main():
    folder = Path(sys.argv[1])
    folder.mkdir(exist_ok=True)

    def trial(task):
        row, label, turn, left = task
        path = folder / f"{row['id']}-{label}-{turn}.json"
        if path.exists():
            return
        pair = [row[label], row["original"]]
        reply = vote(*(pair if left else pair[::-1]))
        slot = "LEFT" if left else "RIGHT"
        decoded = transform("quality", dict(reply, candidate_slot=slot))
        data = dict(
            id=row["id"],
            label=label,
            turn=turn,
            slot=slot,
            **reply,
            outcome=decoded["output"]["reader_outcome"],
        )
        path.write_text(json.dumps(data, ensure_ascii=False))
        print(path.stem, data["outcome"], flush=True)

    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(trial, schedule()))


if __name__ == "__main__":
    main()
