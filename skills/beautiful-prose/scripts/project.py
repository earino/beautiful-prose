"""Filesystem snapshots, immutable identities and recoverable publication."""

import difflib
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import tempfile

IGNORE = {".git", ".hg", ".svn", ".venv", "__pycache__", "node_modules"}
TEXT = {".txt", ".md", ".tex", ".ltx"}


def read(path):
    return path.read_bytes().decode("utf-8")


def dump(path, data):
    atomic(path, (json.dumps(data, indent=2, ensure_ascii=False) + "\n").encode())


def atomic(path, data, mode=None):
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            if mode is not None:
                os.fchmod(f.fileno(), stat.S_IMODE(mode))
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        except BaseException:
            tmp.unlink(missing_ok=True)
            raise
    try:
        os.replace(tmp, path)
    finally:
        tmp.unlink(missing_ok=True)


def digest(path):
    with path.open("rb") as f:
        sha = hashlib.sha256()
        for b in iter(lambda: f.read(1024 * 1024), b""):
            sha.update(b)
        return sha.hexdigest()


def hash_tree(root):
    result = {}
    for p in sorted(root.rglob("*")):
        if p.is_symlink() or not (p.is_dir() or p.is_file()):
            raise ValueError(f"Unexpected special file {p}")
        if p.is_file():
            result[p.relative_to(root).as_posix()] = digest(p)
    return result


def project_files(root):
    """Match the snapshot selection without traversing excluded directories."""
    result = set()
    for folder, dirs, names in os.walk(root):
        dirs[:] = [d for d in dirs if d not in IGNORE]
        for name in dirs + names:
            if name in IGNORE:
                continue
            path = Path(folder) / name
            if path.is_symlink() or not (path.is_dir() or path.is_file()):
                raise ValueError(f"Unexpected special file {path}")
            if path.is_file():
                result.add(path.relative_to(root).as_posix())
    return result


def seal(mapping):
    return hashlib.sha256(
        json.dumps(mapping, sort_keys=True, ensure_ascii=True).encode()
    ).hexdigest()


def copy_project(root, entry, dest, whole):
    if not whole:
        dest.mkdir()
        shutil.copy2(root / entry, dest / entry)
        return
    if root in (Path.home(), Path(root.anchor)):
        raise ValueError("Select a dedicated project directory")

    def excluded(folder, names):
        drop = set(IGNORE).intersection(names)
        for name in set(names) - drop:
            p = Path(folder) / name
            if p.is_symlink() or not (p.is_dir() or p.is_file()):
                raise ValueError(
                    f"Project contains a symlink or special file: {p}. Stage a self-contained copy."
                )
        return drop

    shutil.copytree(root, dest, ignore=excluded)


def editable(root, entry, extra):
    result = {}

    def add(rel):
        p = (root / rel).resolve()
        name = p.relative_to(root.resolve()).as_posix()
        if name in result:
            return
        if p.suffix.lower() not in TEXT:
            raise ValueError(f"Unsupported editable file {rel}")
        result[name] = read(p)
        if p.suffix.lower() != ".tex":
            return
        for line in result[name].splitlines():
            line = re.split(r"(?<!\\)%", line, 1)[0]
            for target in re.findall(
                r"\\(?:input|include|subfile)\s*\{([^{}]+)\}", line
            ):
                if "\\" in target:
                    continue
                t = Path(target)
                if not t.suffix:
                    t = t.with_suffix(".tex")
                options = [root / t, p.parent / t]
                candidate = next((x for x in options if x.is_file()), None)
                if candidate:
                    add(candidate.resolve().relative_to(root.resolve()))

    add(entry)
    for path in extra:
        add(path)
    return result


def difference(original, edited):
    pieces = []
    hunks = {}
    for name in original:
        a, b = original[name], edited[name]
        if a == b:
            continue
        lines = list(
            difflib.unified_diff(
                a.splitlines(True),
                b.splitlines(True),
                fromfile="a/" + name,
                tofile="b/" + name,
            )
        )
        for line in lines:
            pieces.append(
                line
                if line.endswith("\n")
                else line + "\n\\ No newline at end of file\n"
            )
        for idx, line in enumerate(x for x in lines if x.startswith("@@ ")):
            hunks[f"{name}#{idx + 1}"] = line.strip()
    return "".join(pieces), hunks


def recover(out):
    journal = out / "in-place-journal.json"
    data = json.loads(read(journal))
    root = Path(data["root"])
    for name, pair in data["files"].items():
        target = root / name
        if (
            target.resolve() != target
            or not target.is_relative_to(root)
            or digest(target) not in pair
        ):
            raise ValueError(
                f"Concurrent or external edit; recover manually from backup: {target}"
            )
        if digest(out / "backup" / name) != pair[0]:
            raise ValueError("Backup hash mismatch")
    for name in data["files"]:
        target = root / name
        atomic(target, (out / "backup" / name).read_bytes(), target.stat().st_mode)
    journal.rename(out / "in-place-restored.json")


def install_in_place(root, out, initial, approved):
    changes = {
        k: [initial[k], approved[k]] for k in initial if initial[k] != approved[k]
    }
    if not changes:
        return
    for k in changes:
        dest = out / "backup" / k
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(root / k, dest)
        if digest(dest) != initial[k]:
            raise ValueError("Source changed during backup")
    dump(out / "in-place-journal.json", {"root": str(root), "files": changes})
    try:
        for k in changes:
            path = root / k
            if digest(path) != initial[k]:
                raise ValueError(f"Source changed: {path}")
            atomic(path, (out / "manuscript" / k).read_bytes(), path.stat().st_mode)
        for k, want in approved.items():
            if digest(root / k) != want:
                raise ValueError(f"In-place hash mismatch: {k}")
    except BaseException:
        recover(out)
        raise
    (out / "in-place-journal.json").rename(out / "in-place-applied.json")
