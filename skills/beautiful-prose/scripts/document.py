"""Lossless source blocks and a constrained, simultaneous paragraph move operation."""

from collections import Counter, defaultdict
from dataclasses import dataclass
import hashlib
from pathlib import Path
import re


class DocumentError(ValueError):
    pass


GAP = re.compile(r"(\r?\n(?:[ \t]*\r?\n)+)")
HEADING = re.compile(r"(?m)^[ \t]*(?:#{1,6}\s+|\\(?:part|chapter|(?:sub)*section)\*?\{)")
STRUCTURAL = re.compile(r"(?m)^(?:[ \t]|#{1,6}(?:\s|$)|[-+*>~`|]|\d+[.)]\s|={2,}|\[.+?\]:)")
ENV = re.compile(r"\\(begin|end)\s*\{([^{}]+)\}")


def identity(*fields):
    return hashlib.sha256("\0".join(fields).encode()).hexdigest()[:16]


def split(text):
    """Retain leading/trailing whitespace and every inter-paragraph gap."""
    pieces = GAP.split(text)
    indexes = [i for i in range(0, len(pieces), 2) if pieces[i].strip()]
    if not indexes:
        return text, [], ""
    prefix = "".join(pieces[: indexes[0]])
    suffix = "".join(pieces[indexes[-1] + 1 :])
    blocks = []
    previous = indexes[0]
    for i in indexes:
        blocks.append(("".join(pieces[previous:i]), pieces[i]))
        previous = i + 1
    gap, last = blocks[-1]
    end = len(last.rstrip("\r\n"))
    blocks[-1] = (gap, last[:end])
    return prefix, blocks, last[end:] + suffix


class Boundaries:
    """Only plain prose outside recognized markup can be moved or used as an anchor."""

    def __init__(self, path, text):
        self.format = Path(path).suffix.lower()
        self.tex = self.format in (".tex", ".ltx")
        self.preamble = self.tex and "\\begin{document}" in text
        self.frontmatter = self.format == ".md" and text.split("\n", 1)[0].strip() == "---"
        self.started = False
        self.fence = None
        self.depth = 0
        self.closed = False
        self.html_block = None

    def plain(self, text):
        if self.tex:
            inside = self.preamble or self.depth != 0 or self.closed
            for line in text.splitlines():
                line = re.split(r"(?<!\\)%", line, maxsplit=1)[0]
                for command, name in ENV.findall(line):
                    if name == "document":
                        self.preamble = False
                        self.closed = command == "end"
                    else:
                        self.depth += 1 if command == "begin" else -1
                self.depth += line.count("{") - line.count("}")
            return not inside and self.depth == 0 and not re.search(r"[\\{}$%&#~^_]", text)
        if self.format == ".md":
            blocked = (
                self.frontmatter
                or self.fence is not None
                or self.depth != 0
                or self.html_block is not None
            )
            for line in text.splitlines():
                if self.frontmatter:
                    if line.strip() in {"---", "..."} and self.started:
                        self.frontmatter = False
                    self.started = True
                    continue
                if not self.fence:
                    tag = re.search(r"<(pre|script|style|textarea|table|div)(?:\s|>)", line, re.I)
                    if tag:
                        self.html_block = tag[1].lower()
                    if self.html_block:
                        blocked = True
                        if f"</{self.html_block}>" in line.lower():
                            self.html_block = None
                        continue
                fence = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)", line)
                if fence:
                    blocked = True
                    if self.fence is None:
                        self.fence = fence[1]
                    elif fence[1].startswith(self.fence) and not fence[2].strip():
                        self.fence = None
                if self.fence is None:
                    self.depth += line.count("<!--") - line.count("-->")
            return (
                not blocked
                and self.depth == 0
                and not STRUCTURAL.search(text)
                and not re.search(r"[<>`|$\\]", text)
            )
        return True


@dataclass(frozen=True)
class Block:
    id: str
    path: str
    section: str
    gap: str
    text: str
    movable: bool


class Document:
    def __init__(self, sources):
        self.blocks = {}
        self.files = {}
        self.edges = {}
        self.headings = {}
        self.separators = {}
        for path, text in sources.items():
            state = Boundaries(path, text)
            prefix, parts, suffix = split(text)
            self.edges[path] = (prefix, suffix)
            self.separators[path] = "\r\n\r\n" if "\r\n" in text else "\n\n"
            ids = self.files[path] = []
            section = identity(path, "start")
            counts = Counter()
            for gap, body in parts:
                identifier = identity(path, body, str(counts[body]))
                counts[body] += 1
                if identifier in self.blocks:
                    raise DocumentError("Duplicate paragraph identity")
                plain = state.plain(body)
                headings = list(HEADING.finditer(body))
                if headings:
                    section = identifier
                    self.headings[section] = body[headings[-1].start() :].splitlines()[0][:160]
                ids.append(identifier)
                self.blocks[identifier] = Block(
                    identifier, path, section, gap, body, plain and not headings
                )
        if self.render(self.files) != sources:
            raise DocumentError("Document index did not preserve the source")

    def index(self):
        return {
            path: [
                dict(id=k, section=self.blocks[k].section, movable=self.blocks[k].movable)
                for k in ids
            ]
            for path, ids in self.files.items()
        }

    def packet(self):
        return {
            path: [
                dict(id=k, text=self.blocks[k].text, movable=self.blocks[k].movable) for k in ids
            ]
            for path, ids in self.files.items()
        }

    def render(self, order):
        seen = Counter(k for ids in order.values() for k in ids)
        if set(order) != set(self.files) or seen != Counter(self.blocks.keys()):
            raise DocumentError("Paragraph missing, duplicated or unknown")
        result = {}
        for path, ids in order.items():
            prefix, suffix = self.edges[path]
            if not ids and self.files[path]:
                raise DocumentError("Move would empty a file")
            pieces = [prefix]
            for i, key in enumerate(ids):
                block = self.blocks[key]
                if i:
                    pieces.append(
                        block.gap if block.gap and block.path == path else self.separators[path]
                    )
                pieces.append(block.text)
            text = "".join(pieces) + suffix
            if [b for _, b in split(text)[1]] != [self.blocks[k].text for k in ids]:
                raise DocumentError("Move changed paragraph boundaries")
            result[path] = text
        return result

    def move(self, moves):
        if not isinstance(moves, list):
            raise DocumentError("Expected a list of paragraph moves")
        if not moves:
            return self.render(self.files), []
        moving = set()
        anchors = set()
        insertions = defaultdict(list)
        journal = []
        for move in moves:
            if (
                not isinstance(move, dict)
                or set(move) != {"id", "anchor", "position", "reason"}
                or any(not isinstance(v, str) or not v.strip() for v in move.values())
            ):
                raise DocumentError("Malformed paragraph move")
            key, anchor, side = move["id"], move["anchor"], move["position"]
            src, dest = self.blocks.get(key), self.blocks.get(anchor)
            if not src or not dest or not src.movable or not dest.movable:
                raise DocumentError("Unknown or protected paragraph")
            if side not in ("before", "after") or key in moving:
                raise DocumentError("Invalid position or duplicate move")
            if Path(src.path).suffix.lower() != Path(dest.path).suffix.lower():
                raise DocumentError("Cross-format move refused")
            moving.add(key)
            anchors.add(anchor)
            insertions[anchor, side].append(key)
            journal.append(
                dict(
                    move,
                    source=src.path,
                    destination=dest.path,
                    source_section=src.section,
                    destination_section=dest.section,
                )
            )
        if moving & anchors:
            raise DocumentError("A moved paragraph cannot anchor another move")
        order = {}
        for path, ids in self.files.items():
            dest = order[path] = []
            for key in ids:
                if key not in moving:
                    dest.extend(insertions.get((key, "before"), []))
                    dest.append(key)
                    dest.extend(insertions.get((key, "after"), []))
        return self.render(order), journal
