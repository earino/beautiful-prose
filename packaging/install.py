#!/usr/bin/env python3
"""Install an audited bundle offline, or reproduce its two variants from pinned sources."""

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
LOCK = BASE / "upstream-lock.json"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def source_bytes(item, path, source_dir):
    if source_dir:
        return (source_dir / item["repo"].split("/")[-1] / path).read_bytes()
    url = f"https://raw.githubusercontent.com/{item['repo']}/{item['commit']}/{path}"
    with urllib.request.urlopen(url, timeout=60) as response:
        return response.read()


def transform(item, inputs):
    """Keep editorial bodies byte-for-byte; apply only harness metadata and attribution."""
    skill = inputs["SKILL.md"].decode()
    front, body = skill.removeprefix("---\n").split("\n---\n", 1)
    if item.get("quote_description", False):
        # The colon-space inside the pinned, unquoted description is illegal YAML.
        front = re.sub(
            r"^description: (.+)$",
            lambda m: "description: " + json.dumps(m[1], ensure_ascii=False),
            front,
            flags=re.M,
        )
    front = re.sub(r"^disable-model-invocation: true\n?", "", front, flags=re.M).rstrip("\n")
    common = {k: v for k, v in inputs.items() if k not in {"SKILL.md", "agents/openai.yaml"}}
    if item.get("attribution"):
        common["ATTRIBUTION.md"] = (item["attribution"] + "\n").encode()
    codex = dict(common)
    codex["SKILL.md"] = f"---\n{front}\n---\n{body}".encode()
    policy = inputs.get("agents/openai.yaml", b"")
    if b"policy:" not in policy:
        policy = (
            policy.rstrip()
            + (b"\n" if policy else b"")
            + b"policy:\n  allow_implicit_invocation: false\n"
        )
    codex["agents/openai.yaml"] = policy
    claude = dict(common)
    claude["SKILL.md"] = f"---\n{front}\ndisable-model-invocation: true\n---\n{body}".encode()
    return {"skills": codex, "claude-skills": claude}


def check_dict(actual, expected, label):
    if actual != expected:
        differing = sorted(
            k for k in actual.keys() | expected.keys() if actual.get(k) != expected.get(k)
        )
        raise ValueError(
            f"{label} changed: {', '.join(differing)}. Refusing to replace custom files."
        )


def tree_hashes(root):
    if root.is_symlink() or not root.is_dir():
        raise ValueError(f"Expected bundle directory: {root}")
    hashes = {}
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink in upstream skill: {path}")
        if path.is_file():
            hashes[path.relative_to(root).as_posix()] = digest(path.read_bytes())
    return hashes


def materialize(root, data):
    root.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=root.parent) as temp:
        stage = Path(temp) / root.name
        stage.mkdir()
        for name, content in data.items():
            dest = stage / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(content)
        if os.path.lexists(root):
            check_dict(tree_hashes(root), tree_hashes(stage), str(root))
        else:
            stage.rename(root)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--rebuild", type=Path, help="reproduce audited upstream skill folders under this directory"
    )
    parser.add_argument(
        "--from-checkouts",
        type=Path,
        help="read inspected local source files from repo-named subdirectories",
    )
    parser.add_argument("--home", type=Path, default=Path.home(), help="home for discovery links")
    parser.add_argument(
        "--upstream-only",
        action="store_true",
        help="skip the original meta-skill during registration",
    )
    args = parser.parse_args()
    lock = json.loads(LOCK.read_text())
    if args.from_checkouts and not args.rebuild:
        parser.error("--from-checkouts requires --rebuild")
    if args.rebuild:
        for item in lock["skills"]:
            inputs = {}
            for dest, spec in item["sources"].items():
                data = source_bytes(item, spec["path"], args.from_checkouts)
                if digest(data) != spec["sha256"]:
                    raise ValueError(f"Source digest mismatch: {item['name']}/{dest}")
                inputs[dest] = data
            for harness, files in transform(item, inputs).items():
                check_dict(
                    {k: digest(v) for k, v in files.items()},
                    item["installed_files"][harness],
                    item["name"],
                )
                materialize(args.rebuild / harness / item["name"], files)
        print("Verified and reproduced five pinned skills for both clients.")
        return

    links = []
    for item in lock["skills"]:
        for folder, discovery in (("skills", ".agents"), ("claude-skills", ".claude")):
            src = BASE / folder / item["name"]
            check_dict(tree_hashes(src), item["installed_files"][folder], str(src))
            links.append((src, args.home / discovery / "skills" / item["name"]))
    if not args.upstream_only:
        original = BASE / "skills" / "beautiful-prose"
        if not (original / "SKILL.md").is_file():
            raise ValueError("Missing beautiful-prose/SKILL.md")
        for discovery in (".claude", ".agents"):
            links.append((original, args.home / discovery / "skills" / original.name))

    # Check every destination first, including dangling links. Other locations are user-owned.
    for src, dst in links:
        if os.path.lexists(dst) and (not dst.is_symlink() or dst.resolve() != src.resolve()):
            raise ValueError(f"Existing skill at {dst}; preserving it.")
    for src, dst in links:
        dst.parent.mkdir(exist_ok=True, parents=True)
        if not os.path.lexists(dst):
            dst.symlink_to(src, target_is_directory=True)
    print(f"Verified {len(links)} discovery links. Bundle matches the pinned checksums.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as exc:
        sys.exit(str(exc))
