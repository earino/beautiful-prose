"""Install a minimal, offline bundle in an isolated copy of the real runner."""

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def bundle(root):
    shutil.copytree(
        ROOT / "skills/beautiful-prose",
        root / "skills/beautiful-prose",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    shutil.copytree(ROOT / "packaging", root / "packaging")
    lock = json.loads((ROOT / "upstream-lock.json").read_text())
    for item in lock["skills"]:
        for folder, files in item["installed_files"].items():
            for name in files:
                content = f"Test resource {item['name']} {name}\n".encode()
                dest = root / folder / item["name"] / name
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(content)
                files[name] = hashlib.sha256(content).hexdigest()
    (root / "upstream-lock.json").write_text(json.dumps(lock))


def install(root, home, check=True):
    return subprocess.run(
        [sys.executable, root / "packaging/install.py", "--home", home],
        check=check,
        capture_output=True,
        text=True,
    )


def script_agents(spec, worker, case):
    """Replace every model binding before the real engine runs."""

    def strip_prompts(value):
        if isinstance(value, dict):
            value.pop("instructions", None)
            for child in value.values():
                strip_prompts(child)
        elif isinstance(value, list):
            for child in value:
                strip_prompts(child)

    strip_prompts(spec[0])
    for k, binding in list(spec[1]["nodes"].items()):
        if binding["kind"] == "agent":
            spec[1]["nodes"][k] = dict(
                kind="script", command=[sys.executable, str(worker.resolve()), k, case]
            )
