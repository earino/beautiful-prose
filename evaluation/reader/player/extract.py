"""Export only the fictional mixed fixture, elapsed times and public node names."""

import json
from pathlib import Path
import sys

HERE = Path(__file__).parent
fixture = json.loads((HERE.parent / "mixed.json").read_text())
history = json.load(sys.stdin)
events = history["events"]
zero = next(x["recordedAt"] for x in events if x["event"]["kind"] == "run_started")
nodes = {}
drafts = [fixture["original"]]
for entry in events:
    event = entry["event"]
    ms = entry["recordedAt"] - zero
    if event["kind"] == "node_started":
        ref = event["reference"]
        nodes[ref["execution"]] = dict(name=ref["node"], start=ms)
        if ref["node"] == "director":
            if event["input"]["original"][0]["text"] != fixture["original"]:
                raise ValueError("Unexpected director input")
    elif event["kind"] == "node_completed":
        completion = event["completion"]
        node = nodes[completion["reference"]["execution"]]
        node["end"] = ms
        if node["name"] in ("apply_craft", "apply_final"):
            drafts.append(completion["outcome"]["output"]["current"][0]["text"])
    elif event["kind"] == "terminal":
        duration = ms
if [x["name"] for x in nodes.values()] != fixture["nodes"] or drafts != [
    fixture["original"],
    fixture["final"].replace("median.", "median shelf interval."),
    fixture["mixed"],
    fixture["final"],
]:
    raise ValueError("The history does not match the public fixture")
data = dict(duration=duration, nodes=list(nodes.values()), drafts=drafts)
print("const recording = " + json.dumps(data, ensure_ascii=False, indent=2) + ";")
