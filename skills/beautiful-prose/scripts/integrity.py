"""Conservative editorial checks and a disposable TeX build. Standard library only.

A clean lexical comparison cannot establish fidelity. The independent reviewer
must still check every material edit, including numbers reassigned within prose.
"""

from __future__ import annotations

import collections
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import sys
import tempfile

Counter = collections.Counter
NUMBER = re.compile(
    r"(?<![\w.])[+−-]?(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)(?:[eE][+-]?\d+)?(?!\d)"
)
UNIT = re.compile(
    r"\s*(?:\\%|%|‰|°[CF]|(?:ms|µs|μs|ns|s|min|h|KiB|MiB|GiB|TiB|KB|MB|GB|TB|mm|cm|km|m|mg|kg|g|mL|L|Hz|kHz|MHz|GHz|K|Pa|kPa|mV|V|W)\b)"
)
COMPARISON = re.compile(r"((?:<=|>=|≤|≥|≈|≠|[<>=])\s*)$")
MATH = re.compile(
    r"\\\[(?:.|\n)*?\\\]|\\\((?:.|\n)*?\\\)|(?<!\\)\$\$(?:.|\n)*?(?<!\\)\$\$|(?<![\\$])\$(?![\s$])[^$\n]*?(?<![\\\s])\$(?!\d)"
)
LATEX_COMMAND = re.compile(r"\\([A-Za-z@]+\*?)")
FENCE_START = re.compile(r"(?m)^[ \t]{0,3}(`{3,}|~{3,})[^\n]*$")
INLINE_CODE = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)", re.DOTALL)
FROZEN_ENV = re.compile(
    r"\\begin\{(equation\*?|align(?:ed|at)?\*?|gather(?:ed)?\*?|multline\*?|"
    r"displaymath|math|split|verbatim\*?|Verbatim|lstlisting|minted|algorithm\*?|algorithmic|"
    r"pseudocode|tabular\*?|tabularx|longtable|array|tikzpicture|picture|cases)\}"
    r"[\s\S]*?\\end\{\1\}"
)
STRUCTURAL = re.compile(
    r"(?:[a-zA-Z]*cite[a-zA-Z]*\*?|(?:auto|eq|page|v|c|C|name|hyper)?ref\*?|"
    r"label|includegraphics\*?|include|input|includeonly|bibliography|bibliographystyle|addbibresource|"
    r"newcommand\*?|renewcommand\*?|providecommand\*?|DeclareMathOperator\*?)\Z"
)
PROSE_WRAPPERS = {
    "section",
    "subsection",
    "subsubsection",
    "paragraph",
    "subparagraph",
    "chapter",
    "part",
    "title",
    "subtitle",
    "caption",
    "captionof",
    "emph",
    "textit",
    "textbf",
    "textrm",
    "textnormal",
    "textsc",
    "underline",
    "footnote",
    "footnotetext",
    "thanks",
}
COMMON = set(
    "a an and are as at be been by for from in into is it its of on or that the their there these this those to was were with".split()
)
ANCHOR_TOKEN = re.compile(r"[A-Za-z]{3,}")


def _group_end(text, start):
    """Consume nested TeX groups, including delimiters escaped by a backslash."""
    stack = [text[start]]
    end = start + 1
    while end < len(text):
        c = text[end]
        if c == "\\":
            end += 2
            continue
        if c == "{" or (c == "[" and stack[-1] == "["):
            stack.append(c)
        elif (stack[-1], c) in {("{", "}"), ("[", "]")}:
            stack.pop()
            if not stack:
                return end + 1
        end += 1
    return len(text)


def _command_end(text, pos):
    while True:
        between = re.match(r"[ \t]*(?:\n[ \t]*)?", text[pos:])
        start = pos + between.end()
        if start >= len(text) or text[start] not in "[{":
            return pos
        pos = _group_end(text, start)


def _mask(text, start, end):
    return text[:start] + re.sub(r"[^\n]", " ", text[start:end]) + text[end:]


def _consume(text, pattern, label, tokens):
    matches = list(pattern.finditer(text))
    for m in reversed(matches):
        tokens[label][m.group()] += 1
        text = _mask(text, *m.span())
    return text


def _fences(text, tokens):
    pos = 0
    while match := FENCE_START.search(text, pos):
        fence = match[1]
        close = re.compile(
            r"(?m)^[ \t]{0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}[ \t]*$"
        ).search(text, match.end())
        end = close.end() if close else len(text)
        tokens["code block"][text[match.start() : end]] += 1
        text = _mask(text, match.start(), end)
        pos = end
    return text


def _lexical_context(text, start, end):
    # Compare local words independently of position in the file. A mismatch is
    # diagnostic when the old words now surround a different protected item.
    before = re.split(r"(?<=[.!?])\s+|\n\s*\n", text[max(0, start - 180) : start])[-1]
    after = re.split(r"(?<=[.!?])\s+|\n\s*\n", text[end : end + 180])[0]
    return frozenset(
        w.lower()
        for w in ANCHOR_TOKEN.findall(before[-180:] + " " + after[:180])
        if w.lower() not in COMMON
    )


def _scan(files):
    tokens = collections.defaultdict(Counter)
    contexts = collections.defaultdict(list)
    for name, original in files.items():
        text = original
        if name.lower().endswith((".tex", ".ltx")):
            text = _consume(text, FROZEN_ENV, "protected TeX environment", tokens)
            text = _consume(
                text, re.compile(r"\\verb\*?([^\sA-Za-z]).*?\1"), "verbatim code", tokens
            )
            text = _consume(text, re.compile(r"(?<!\\)(?:\\\\)*%[^\n]*"), "TeX comment", tokens)
            body = re.search(r"\\begin\{document\}", text)
            if body:
                # The title may be prose; preamble changes otherwise require review.
                tokens["TeX preamble"][text[: body.start()].strip()] += 1
                text = _mask(text, 0, body.start())
            text = _consume(text, MATH, "math expression", tokens)
            original_commands = text
            pos = 0
            while match := LATEX_COMMAND.search(text, pos):
                cmd = match[1]
                pos = match.end()
                if cmd.rstrip("*") in PROSE_WRAPPERS:
                    continue
                end = _command_end(text, pos)
                item = text[match.start() : end]
                if STRUCTURAL.fullmatch(cmd):
                    label = (
                        "citation"
                        if "cite" in cmd.lower()
                        else "reference, label or protected command"
                    )
                else:
                    label = "TeX command or macro"
                tokens[label][item] += 1
                if label == "citation":
                    contexts["citation"].append(
                        (item, _lexical_context(original_commands, match.start(), end))
                    )
                text = _mask(text, match.start(), end)
                pos = end
        else:
            if name.lower().endswith((".md", ".markdown")):
                text = _consume(
                    text,
                    re.compile(r"\A---[ \t]*\r?\n.*?^(?:---|\.\.\.)[ \t]*\r?$", re.S | re.M),
                    "Markdown frontmatter",
                    tokens,
                )
                text = _consume(
                    text,
                    re.compile(r"(?m)^[ ]{0,3}\[[^]\n]+\]:[ \t]+\S+[^\n]*$"),
                    "reference definition",
                    tokens,
                )
            text = _fences(text, tokens)
            text = _consume(text, INLINE_CODE, "inline code", tokens)
            text = _consume(text, re.compile(r"<!--.*?-->", re.S), "comment", tokens)
            if name.lower().endswith((".md", ".markdown")):
                text = _consume(
                    text, re.compile(r"\]\((?:\\.|[^()\n]|\([^()]*\))*\)"), "link target", tokens
                )
                for m in re.finditer(r"(?<![\w.+-])@[\w][\w:.\-/]*", text):
                    item = m.group()
                    tokens["citation"][item] += 1
                    contexts["citation"].append((item, _lexical_context(text, *m.span())))
                # Preserve pipe tables as data. Separate captions can be edited.
                for table in re.finditer(
                    r"(?m)^.*\|.*\n[ \t]*\|?[ \t]*:?-+:?[ \t]*\|[^\n]*\n(?:[^\n]*\|[^\n]*(?:\n|$))+",
                    text,
                ):
                    tokens["Markdown table"][table.group().rstrip()] += 1
            for url in re.finditer(r"https?://[^\s<>`]+", text, re.I):
                tokens["bare URL"][url.group().rstrip(".,;:!?")] += 1
        text = _consume(text, MATH, "math expression", tokens)
        for m in NUMBER.finditer(text):
            op = COMPARISON.search(text[max(0, m.start() - 4) : m.start()])
            unit = UNIT.match(text, m.end())
            item = (
                (op[1].strip() if op else "") + m.group() + (unit.group().strip() if unit else "")
            )
            tokens["numeric value, unit or comparison"][item] += 1
            contexts["number"].append((item, _lexical_context(text, *m.span())))
    return tokens, contexts


def _similarity(left, right):
    return len(left & right) / len(left | right) if left or right else 0.0


def check_invariants(original: dict[str, str], edited: dict[str, str]) -> list[str]:
    """Report changed protected content, independent of paragraph or file order."""
    issues = []
    if original.keys() != edited.keys():
        issues.append("The set of manuscript paths changed.")
    a, left = _scan(original)
    b, right = _scan(edited)
    for category in sorted(set(a) | set(b)):
        for action, changed in (
            ("lost", a[category] - b[category]),
            ("gained", b[category] - a[category]),
        ):
            for value, count in sorted(changed.items()):
                sample = str(value).replace("\n", " ")[:160]
                issues.append(f"{category}: {action} {count} occurrence(s) of {sample!r}")
    for category, candidates in right.items():
        sources = left[category]
        if len({item for item, _ in sources}) < 2:
            continue
        for item, context in candidates:
            if len(context) < 2:
                continue
            same = max(
                (_similarity(context, words) for v, words in sources if v == item), default=0.0
            )
            if same >= 0.5:
                continue
            different = max(
                (_similarity(context, words) for v, words in sources if v != item), default=0.0
            )
            if different >= 0.65 and different > same + 0.25:
                issues.append(
                    f"{category} {item!r} appears attached to a different claim. Compare with the original."
                )
    return sorted(set(issues))


_BUILD_SUFFIXES = {
    ".aux",
    ".out",
    ".toc",
    ".log",
    ".blg",
    ".bcf",
    ".fls",
    ".synctex",
    ".fdb_latexmk",
    ".nav",
    ".snm",
    ".vrb",
}
_DIAGNOSTIC = re.compile(
    r"undefined (?:references|citations)|(?:Citation|Reference) .+ undefined|Rerun to get cross-references right|Label\(s\) may have changed|multiply[- ]defined|Please \(re\)run Biber",
    re.I,
)


def _sandbox(work):
    if sys.platform == "darwin" and shutil.which("sandbox-exec"):
        profile = "\n".join(
            [
                "(version 1)",
                "(allow default)",
                "(deny network*)",
                "(deny file-write*)",
                f'(allow file-write* (subpath {json.dumps(str(work))}) (literal "/dev/null"))',
                f"(deny file-read* (subpath {json.dumps(str(Path.home().resolve()))}))",
                f"(allow file-read* (subpath {json.dumps(str(work))}))",
            ]
        )
        return ["sandbox-exec", "-p", profile]
    if sys.platform.startswith("linux") and shutil.which("bwrap"):
        args = ["bwrap", "--unshare-all", "--die-with-parent", "--new-session"]
        for path in (
            "/usr",
            "/bin",
            "/sbin",
            "/lib",
            "/lib64",
            "/etc",
            "/var/lib/texmf",
            "/var/cache/fonts",
            "/opt",
        ):
            args.extend(["--ro-bind-try", path, path])
        return args + [
            "--proc",
            "/proc",
            "--dev",
            "/dev",
            "--tmpfs",
            "/tmp",
            "--bind",
            str(work),
            str(work),
            "--chdir",
            str(work),
        ]
    return None


def _build_command(args, cwd, env, prefix):
    with tempfile.TemporaryFile(dir=cwd, mode="w+") as output:
        p = subprocess.Popen(
            prefix + args,
            cwd=cwd,
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=subprocess.STDOUT,
            start_new_session=True,
        )
        try:
            rc = p.wait(timeout=90)
        except BaseException as e:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            p.wait()
            if isinstance(e, subprocess.TimeoutExpired):
                return 124, "Build step exceeded 90 seconds."
            raise
        output.seek(0, os.SEEK_END)
        output.seek(max(0, output.tell() - 5000))
        return rc, output.buffer.read().decode(errors="replace")


def compile_project(
    project: Path, entry: str, page_limit: int | None = None, *, output_pdf: Path | None = None
) -> dict:
    """Build a copied project; report unresolved references and overfull boxes."""
    result = {
        "status": "NOT_APPLICABLE",
        "engine": None,
        "pages": None,
        "warnings": [],
        "diagnostics": [],
        "source_files": [],
    }
    entry_path = Path(entry)
    if entry_path.suffix.lower() not in {".tex", ".ltx"}:
        return result

    def finish(status, reason):
        result["status"] = status
        result["diagnostics"].append(reason)
        return result

    project = Path(project).resolve()
    if entry_path.is_absolute() or ".." in entry_path.parts or entry_path.name.startswith("-"):
        return finish("FAIL", "LaTeX entry must be a project-relative source path.")
    src = project / entry_path
    if not src.is_file():
        return finish("FAIL", "LaTeX entry is missing.")
    source = src.read_text(encoding="utf-8")
    if not re.search(r"(?m)^\s*\\document(?:class|style)\b", source):
        return finish(
            "REVIEW_REQUIRED", "Entry is a fragment. Supply its top-level document to compile."
        )
    directive = re.search(r"(?im)^\s*%\s*!\s*TEX\s+(?:TS-)?program\s*=\s*(\S+)", source)
    engine = directive[1].lower() if directive else "pdflatex"
    if not directive and re.search(
        r"\\usepackage(?:\[[^]]*\])?\{(?:fontspec|polyglossia)\}", source
    ):
        engine = "xelatex"
    result["engine"] = engine
    if engine not in {"pdflatex", "xelatex", "lualatex"} or not shutil.which(engine):
        return finish("REVIEW_REQUIRED", f"Unsupported or unavailable TeX engine: {engine}.")
    with tempfile.TemporaryDirectory(prefix="beautiful-prose-tex-") as tmp:
        work = Path(tmp).resolve()
        prefix = _sandbox(work)
        result["sandbox"] = prefix[0] if prefix else "unavailable"
        if prefix is None:
            return finish(
                "REVIEW_REQUIRED",
                "A disposable OS sandbox requires sandbox-exec on macOS or bwrap on Linux.",
            )
        try:
            for directory, dirs, names in os.walk(project):
                dirs[:] = [d for d in dirs if d != ".git"]
                base = Path(directory)
                for name in dirs + names:
                    if (base / name).is_symlink():
                        return finish(
                            "REVIEW_REQUIRED",
                            f"Build resource is a symlink: {(base / name).relative_to(project)}.",
                        )
                dest = work / base.relative_to(project)
                dest.mkdir(parents=True, exist_ok=True)
                for name in names:
                    f = base / name
                    if f.suffix not in _BUILD_SUFFIXES and f != project / (
                        entry_path.stem + ".pdf"
                    ):
                        shutil.copyfile(f, dest / name)
            home = work / ".build-home"
            home.mkdir(exist_ok=True)
            env = {
                "PATH": os.defpath + os.pathsep + str(Path(shutil.which(engine)).parent),
                "HOME": str(home),
                "TMPDIR": str(work),
                "openin_any": "p",
                "openout_any": "p",
                "TEXMFOUTPUT": str(work),
                "TZ": "UTC",
                "LC_ALL": "C",
                "SOURCE_DATE_EPOCH": "946684800",
            }
            args = [
                shutil.which(engine),
                "-no-shell-escape",
                "-interaction=nonstopmode",
                "-halt-on-error",
                "-file-line-error",
                "-recorder",
                entry_path.as_posix(),
            ]
            stem = entry_path.stem
            previous = None
            for turn in range(5):
                rc, tail = _build_command(args, work, env, prefix)
                if rc:
                    return finish("FAIL", f"{engine} exited {rc}. {tail[-2700:]}")
                aux = work / f"{stem}.aux"
                if turn == 0:
                    bib = "biber" if (work / f"{stem}.bcf").is_file() else None
                    if not bib and aux.exists() and "\\bibdata" in aux.read_text(errors="replace"):
                        bib = "bibtex"
                    result["bibliography"] = bib or "not needed"
                    if bib:
                        tool = shutil.which(bib)
                        if not tool:
                            return finish(
                                "REVIEW_REQUIRED",
                                f"Required bibliography processor {bib} is unavailable.",
                            )
                        rc, tail = _build_command([tool, stem], work, env, prefix)
                        if rc:
                            return finish("FAIL", f"{bib} exited {rc}. {tail[-2200:]}")
                digest = hashlib.sha256()
                for path in sorted(work.rglob("*")):
                    if path.is_file() and path.suffix in {".aux", ".toc", ".out", ".bbl"}:
                        digest.update(
                            path.relative_to(work).as_posix().encode() + b"\0" + path.read_bytes()
                        )
                state = digest.digest()
                if previous == state:
                    break
                previous = state
            else:
                return finish(
                    "REVIEW_REQUIRED", "Cross-references failed to stabilize in five TeX passes."
                )
            recorder = work / f"{stem}.fls"
            if not recorder.is_file():
                return finish("REVIEW_REQUIRED", "Build produced no TeX file-use record.")
            sources = set()
            for line in recorder.read_text(errors="replace").splitlines():
                if not line.startswith("INPUT "):
                    continue
                path = (work / line[6:]).resolve()
                if path.is_relative_to(work) and path.suffix.lower() in {".tex", ".ltx"}:
                    sources.add(path.relative_to(work).as_posix())
            result["source_files"] = sorted(sources)
            log = (work / f"{stem}.log").read_text(errors="replace")
            result["warnings"] = sorted(
                set(
                    line.strip()
                    for line in log.splitlines()
                    if "Overfull" in line or _DIAGNOSTIC.search(line)
                )
            )
            pages = re.search(r"Output written on [\s\S]+?\((\d+) pages?[,)]", log)
            if not pages or not (work / f"{stem}.pdf").is_file():
                return finish("FAIL", "No verifiable PDF/page count after compilation.")
            result["pages"] = int(pages[1])
            if any(_DIAGNOSTIC.search(w) for w in result["warnings"]):
                return finish(
                    "REVIEW_REQUIRED", "Compilation left unresolved or duplicate references."
                )
            if page_limit is not None and result["pages"] > page_limit:
                return finish("REVIEW_REQUIRED", f"Document exceeds page limit of {page_limit}.")
            if output_pdf is not None:
                dest = Path(output_pdf).resolve()
                if dest.is_relative_to(project):
                    return finish("FAIL", "Build output must be outside the manuscript project.")
                with (work / f"{stem}.pdf").open("rb") as source_pdf, dest.open("xb") as target_pdf:
                    shutil.copyfileobj(source_pdf, target_pdf)
            result["status"] = "PASS"
            return result
        except (OSError, UnicodeError) as e:
            return finish("REVIEW_REQUIRED", f"Build could not be verified: {e}")
