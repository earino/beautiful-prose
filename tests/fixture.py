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
