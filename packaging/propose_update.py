#!/usr/bin/env python3
"""Stage a candidate upstream update from a previously reviewed local commit."""

import argparse
import datetime
import json
import re
import subprocess
import tempfile
from pathlib import Path

import yaml

from install import LOCK, digest, materialize, transform


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    parser.add_argument("checkout", type=Path)
    parser.add_argument("commit", help="full, previously reviewed 40-character commit")
    parser.add_argument("destination", type=Path, help="new staging directory")
    args = parser.parse_args()
    lock = json.loads(LOCK.read_text())
    selected = next((x for x in lock["skills"] if x["name"] == args.name), None)
    if not selected or not re.fullmatch(r"[a-f0-9]{40}", args.commit):
        parser.error("Provide an installed upstream skill name and a full commit SHA")
    if args.destination.exists() or args.destination.is_symlink():
        parser.error("Use a new staging directory")
    git = ["git", "-C", str(args.checkout)]
    sha = subprocess.check_output(git + ["rev-parse", args.commit + "^{commit}"], text=True).strip()
    if sha != args.commit:
        parser.error("Expected a commit object")
    inputs = {}
    for dest, spec in selected["sources"].items():
        path = spec["path"]
        mode = subprocess.check_output(git + ["ls-tree", sha, "--", path], text=True)
        if not mode.startswith("100644 blob "):
            parser.error(f"Missing, renamed or executable resource: {path}. Review the allowlist.")
        data = subprocess.check_output(git + ["show", f"{sha}:{path}"])
        spec["sha256"] = digest(data)
        inputs[dest] = data
    text = inputs["SKILL.md"].decode()
    front = text.split("---\n", 2)[1]
    try:
        yaml.safe_load(front)
    except yaml.YAMLError:
        if selected["name"] != "style-editing":
            raise
        selected["quote_description"] = True
    else:
        selected.pop("quote_description", None)
        selected["local_modifications"] = [
            s for s in selected["local_modifications"] if not s.startswith("JSON-quote")
        ]
    selected["commit"] = sha
    selected["installation_date"] = datetime.date.today().isoformat()
    # Do not silently drop newly added companion material in subdirectory skills.
    if selected["path"] != ".":
        files = subprocess.check_output(
            git + ["ls-tree", "-r", "--name-only", sha, "--", selected["path"]], text=True
        ).splitlines()
        unseen = set(files) - {s["path"] for s in selected["sources"].values()}
        if unseen:
            parser.error(
                f"Review new upstream files before updating the allowlist: {sorted(unseen)}"
            )
    output = transform(selected, inputs)
    with tempfile.TemporaryDirectory(dir=args.destination.absolute().parent) as tmp:
        stage = Path(tmp) / "candidate"
        for harness, rendered in output.items():
            fm = yaml.safe_load(rendered["SKILL.md"].decode().split("---\n", 2)[1])
            if (
                fm.get("name") != args.name
                or not isinstance(fm.get("description"), str)
                or not fm["description"]
            ):
                raise ValueError(f"{harness}: invalid skill identity or description")
            if harness == "claude-skills" and fm.get("disable-model-invocation") is not True:
                raise ValueError("Missing Claude invocation policy")
            if (
                harness == "skills"
                and yaml.safe_load(rendered["agents/openai.yaml"])["policy"][
                    "allow_implicit_invocation"
                ]
                is not False
            ):
                raise ValueError("Missing Codex invocation policy")
            selected["installed_files"][harness] = {k: digest(v) for k, v in rendered.items()}
            materialize(stage / harness / args.name, rendered)
        (stage / LOCK.name).write_text(json.dumps(lock, indent=2) + "\n")
        stage.rename(args.destination)
    print(f"Candidate available in {args.destination}. Installed files were not touched.")


if __name__ == "__main__":
    main()
