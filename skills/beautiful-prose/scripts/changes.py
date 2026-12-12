"""Open a local, self-contained reading copy of a verified Beautiful Prose edit."""

import argparse
import difflib
import hashlib
from html import escape
import json
from pathlib import Path
import re
import secrets
import sys
import webbrowser

from document import Document
from project import atomic, read, TEXT
from run import verify

TEMPLATE = Path(__file__).with_name("changes.html")
TOKEN = re.compile(r"\w+(?:['’]\w+)*|[^\w\s]|\r\n|[^\S\r\n]+|[\r\n]")
MARKER = "<!doctype html>\n<!-- Beautiful Prose comparison -->"


def words(before, after):
    """Align words, punctuation and whitespace. Bound work on large or repetitive blocks."""
    a, b = TOKEN.findall(before), TOKEN.findall(after)
    if len(a) * len(b) > 4_000_000:
        return "rewrite", [(False, before, after)]
    matcher = difflib.SequenceMatcher(None, a, b, autojunk=False)
    spans = []
    common = 0
    for op, i, j, k, end in matcher.get_opcodes():
        x, y = "".join(a[i:j]), "".join(b[k:end])
        equal = op == "equal"
        if equal and x.strip():
            common += len(x)
        # Group neighboring replacements so punctuation and words read as one phrase.
        if not equal and len(spans) >= 2 and spans[-1] == (True, " ", " ") and x and y:
            _, old, new = spans[-2]
            if old and new:
                spans[-2:] = [(False, old + " " + x, new + " " + y)]
                continue
        spans.append((equal, x, y))
    similarity = 2 * common / max(1, len(before) + len(after))
    # A new sentence can dominate the length comparison even when most of
    # the shorter passage survives. Keep that common text in one reading flow.
    shorter = min(len(before), len(after))
    if shorter >= 60 and common >= 0.85 * shorter and sum(not same for same, _, _ in spans) <= 3:
        return "detail", spans
    if similarity < 0.35:
        return "rewrite", [(False, before, after)]
    small = (
        similarity >= 0.70
        and sum(not same for same, _, _ in spans) <= 6
        and max(len(before), len(after)) < 1400
    )
    return "detail" if small else "rewrite", spans


def mark(text, tag):
    if not text:
        return ""
    if not text.strip():
        text = text.replace(" ", "·").replace("\t", "⇥").replace("\r", "␍").replace("\n", "↵\n")
    return f"<{tag}>{escape(text)}</{tag}>"


def passage(before, after):
    kind, spans = words(before, after)
    inline, left, right = [], [], []
    for same, x, y in spans:
        old, new = (escape(x), escape(y)) if same else (mark(x, "del"), mark(y, "ins"))
        left.append(old)
        right.append(new)
        inline.append(old if same else old + new)
    label = (
        "Added"
        if not before
        else "Removed"
        if not after
        else "Spacing"
        if "".join(before.split()) == "".join(after.split())
        else "Small edit"
        if kind == "detail"
        else "Rewrite"
    )
    # A missing side or a short phrase doesn't need a second column.
    if not before or not after or max(len(before), len(after)) < 90:
        kind = "detail"
    columns = "".join(
        f'<div><b>{title}</b><div class="prose">{"".join(parts) or "—"}</div></div>'
        for title, parts in [("Before", left), ("After", right)]
    )
    return (
        kind,
        label,
        f'<div class="inline prose">{"".join(inline)}</div><div class="columns">{columns}</div>',
    )


def comparison(name, original, edited, checks, offset=0, moves=()):
    """Use exactly the line groups and context of project.difference for reviewer IDs."""
    a, b = original.splitlines(True), edited.splitlines(True)
    # Preserve literal examples in fenced code, even when a diff splits a fence.
    markdown = name.lower().endswith(".md") and not any(
        re.search(r"(?m)^\s*(```|~~~)", text) for text in (original, edited)
    )
    context_name = name if markdown else ""
    render = markdown_passage if markdown else passage
    rows = []
    matcher = difflib.SequenceMatcher(None, a, b)
    cursor = 0
    count = 0
    for n, group in enumerate(matcher.get_grouped_opcodes(3), 1):
        key = f"{name}#{n}"
        start = group[0][1]
        if start > cursor:
            rows.append(context(context_name, a[cursor:start]))
        rows.append('<section class="group">')
        first = offset + count + 1
        for op, i, j, k, end in group:
            cursor = j
            if op == "equal":
                rows.append(context(context_name, a[i:j]))
                continue
            count += 1
            index = offset + count
            kind, label, body = render("".join(a[i:j]), "".join(b[k:end]))
            for start_line, end_line, reason in moves:
                if i < end_line and start_line < j:
                    body += f'<details class="reason"><summary>Why this paragraph moved</summary><p>{escape(reason)}</p></details>'
            line = f"Before L{i + 1}" if i != j else ""
            dest = f"After L{k + 1}" if end != k else ""
            where = " · ".join(filter(None, [line, dest]))
            info = escape(f"{name} · {where}")
            rows.append(
                f'<article class="{kind}" id="edit-{index}" tabindex="-1" data-location="{info}" '
                f'aria-label="Change {index} · {label}"><button type="button" class="marker" '
                f'title="{label} · {info}" aria-label="Notes for change {index} · {label}" '
                f'aria-controls="margin" aria-expanded="false">{index:02}</button>{body}</article>'
            )
        if checks.get(key):
            scope = f"change {first}" if first == index else f"changes {first}–{index}"
            rows.append(
                f'<details class="review"><summary>Fidelity review for {scope} · {escape(key)}</summary><p>{escape(checks[key])}</p></details>'
            )
        rows.append("</section>")
    if cursor < len(a):
        rows.append(context(context_name, a[cursor:]))
    return "".join(rows), count


ANCHOR = re.compile(r"""[ \t]*<a\s+(?:id|name)=["'][^"'<>]+["']\s*></a>[ \t]*""", re.I)
LINK = re.compile(r"(?<!!)\[([^\[\]\n]+)\]\(([^()\s]+)\)")
PREFIX = re.compile(r"^(#{1,6}|>)[ \t]+")
BOLD = re.compile(r"\*\*([^*\n]+)\*\*")


def reading(text):
    """Recognize common prose markup without interpreting any user HTML."""
    lines = []
    markers = []
    for line in text.splitlines(True):
        if ANCHOR.fullmatch(line.rstrip("\r\n")):
            markers.append(line.strip())
            continue
        prefix = PREFIX.match(line)
        if prefix:
            markers.append(prefix[1])
            line = line[prefix.end() :]
        markers.extend(m[2] for m in LINK.finditer(line))
        markers.extend("bold" for _ in BOLD.finditer(line))
        line = LINK.sub(r"\1", line)
        lines.append(BOLD.sub(r"\1", line))
    return "".join(lines), markers


def markdown_passage(before, after):
    a, old_marks = reading(before)
    b, new_marks = reading(after)
    raw = passage(before, after)
    if a == before and b == after:
        return raw
    if a == b or (before and after and (not a.strip() or not b.strip())):
        # A destination or formatting change must remain visible in the comparison.
        return raw
    kind, label, body = passage(a, b)
    if PREFIX.match(before or after) and max(len(a.splitlines()), len(b.splitlines())) == 1:
        body = f'<div class="heading">{body}</div>'
    if before and after and old_marks != new_marks:
        body += '<button type="button" class="markup">Markup also changed · Show source</button>'
    return kind, label, f'<div class="reading">{body}</div><div class="source">{raw[2]}</div>'


def context(name, lines):
    text = "".join(lines).strip("\r\n")
    if not text.strip():
        return ""
    literal = '<div class="context prose">' + escape(text) + "</div>"
    if not name.lower().endswith(".md"):
        return literal
    _, marks = reading(text)
    if not marks:
        return literal
    parts = []
    for block in re.split(r"(?:\r?\n){2,}", text):
        plain, _ = reading(block)
        if not plain.strip():
            continue
        kind = "prose"
        if block.startswith("#") and PREFIX.match(block):
            kind = "heading title" if block.startswith("# ") else "heading"
        elif block.startswith("> "):
            kind = "quote prose"
        elif BOLD.fullmatch(block):
            kind = "heading"
        parts.append(f'<div class="context {kind}">{escape(plain)}</div>')
    return (
        '<div class="reading">' + "".join(parts) + '</div><div class="source">' + literal + "</div>"
    )


def checked_text(root, name, expected):
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()) or Path(name).suffix.lower() not in TEXT:
        raise ValueError("Unexpected manuscript path")
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Changed or missing source bytes: {name}")
    return data.decode("utf-8")


def move_lines(name, source, moves):
    """Match only logged paragraph identities in the original file."""
    relevant = [move for move in moves if move["source"] == name]
    if not relevant:
        return
    doc = Document({name: source})
    cursor = 0
    for ident in doc.files[name]:
        text = doc.blocks[ident].text
        start = source.index(text, cursor)
        cursor = start + len(text)
        for move in relevant:
            if move["id"] == ident:
                line = len(source[:start].splitlines())
                yield line, line + len(text.splitlines()), move["reason"]


def notes(report, sources):
    sections = []
    moves = report.get("document", {}).get("moves", [])
    if moves:
        blocks = Document(sources).blocks
        for move in moves:
            block = blocks.get(move["id"])
            quote = f"<blockquote>{escape(block.text)}</blockquote>" if block else ""
            sections.append(
                f"<h3>Recorded move · {escape(move['source'])} → {escape(move['destination'])}</h3>{quote}<p>{escape(move['reason'])}</p>"
            )
    for title, key in [
        ("Editor’s change log", "material_structural_changes"),
        ("Editorial observations", "observations"),
    ]:
        items = report.get(key, [])
        if items:
            sections.append(
                f"<h3>{title}</h3><ul>"
                + "".join(f"<li>{escape(item)}</li>" for item in items)
                + "</ul>"
            )
    if not sections:
        return ""
    return (
        '<details id="notes"><summary>Editor’s notes</summary><p>These notes cover the editing process. Some proposals may have changed during review. The comparison below shows the approved result.</p>'
        + "".join(sections)
        + "</details>"
    )


def build(out):
    verify(out)
    report = json.loads(read(out / "report.json"))
    last = json.loads(read(out / "semantic-verification.json"))["rounds"][-1]
    root = out / "backup" if report["in_place"] else Path(report["project_root"])
    originals, approved = report["original_files"], report["approved_files"]
    if originals.keys() != approved.keys():
        raise ValueError("File membership differs")
    rows, sources = [], {}
    count = 0
    for name in sorted(originals):
        if originals[name] == approved[name]:
            continue
        before = checked_text(root, name, originals[name])
        after = checked_text(out / "manuscript", name, approved[name])
        sources[name] = before
        moves = list(move_lines(name, before, report.get("document", {}).get("moves", [])))
        body, num = comparison(name, before, after, last["checks"], count, moves)
        count += num
        entry = "entry" if name == Path(report["input"]).name else "chapter"
        rows.append(f'<div class="file"><h2 class="{entry}">{escape(name)}</h2>{body}</div>')
    nonce = secrets.token_hex(16)
    page = read(TEMPLATE).replace("@nonce@", nonce).replace("@count@", str(count))
    body = (
        notes(report, sources) + "".join(rows)
        if count
        else '<p class="empty">The approved manuscript is identical to the original.</p>'
    )
    if count:
        body += (
            '<details id="raw"><summary>Exact unified diff</summary><pre>'
            + escape(read(out / "changes.diff"))
            + "</pre></details>"
        )
    target = out / "changes.html"
    if target.is_symlink() or (target.exists() and not read(target).startswith(MARKER)):
        raise ValueError("Refusing to overwrite an unrelated changes.html")
    fields = {"@body@": body, "@title@": escape(Path(report["input"]).name)}
    atomic(target, re.sub("@body@|@title@", lambda m: fields[m[0]], page).encode())
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="Approved editorial output directory")
    parser.add_argument(
        "--no-open", action="store_true", help="Generate the comparison without opening a browser"
    )
    args = parser.parse_args()
    target = build(args.output.expanduser().resolve())
    print(target.as_uri())
    if not args.no_open and not webbrowser.open(target.as_uri(), new=2):
        print("No browser available. Open the file above.", file=sys.stderr)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        sys.exit(f"Cannot show changes: {error}")
