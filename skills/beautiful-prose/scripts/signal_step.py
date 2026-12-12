"""Private Zeroshot script binding. Manuscript bytes never cross this interface."""

import json
import os
from pathlib import Path
import sys
import time

if __name__ == "__main__":
    folder, name, parent = sys.argv[1:]
    root = Path(folder)
    json.load(sys.stdin)
    (root / (name + ".start")).touch(exist_ok=False)
    while not (root / (name + ".done")).exists():
        if not root.exists() or (root / "abort").exists():
            sys.exit(1)
        os.kill(int(parent), 0)
        time.sleep(0.05)
    print("null")
