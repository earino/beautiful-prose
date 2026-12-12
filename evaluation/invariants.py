#!/usr/bin/env python3
"""Independent, fixture-specific checks. Full scientific equivalence still requires review."""

import argparse
from collections import Counter
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent
LATEX = ROOT / "fixtures/latex"


def protected(source):
    patterns = {
        "citations and references": r"\\(?:cite|label|eqref|ref|input|bibliography|bibliographystyle|documentclass|usepackage|author)\{[^}]+\}",
        "inline math": r"\$[^$]*\$",
        "equations": r"\\begin\{equation\}.*?\\end\{equation\}",
        "table data": r"\\begin\{tabular\}.*?\\end\{tabular\}",
        "macro definitions": r"\\newcommand[^\n]*",
        "comments": r"(?m)^[ \t]*%[^\n]*",
    }
    return {
        key: Counter(re.findall(pattern, source, flags=re.DOTALL))
        for key, pattern in patterns.items()
    }


def compile_tex(root):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "build"
        shutil.copytree(root, work)
        for args in (
            [
                "pdflatex",
                "-no-shell-escape",
                "-interaction=nonstopmode",
                "-halt-on-error",
                "main.tex",
            ],
            ["bibtex", "main"],
            [
                "pdflatex",
                "-no-shell-escape",
                "-interaction=nonstopmode",
                "-halt-on-error",
                "main.tex",
            ],
            [
                "pdflatex",
                "-no-shell-escape",
                "-interaction=nonstopmode",
                "-halt-on-error",
                "main.tex",
            ],
        ):
            if not shutil.which(args[0]):
                return {"status": "unavailable", "tool": args[0]}
            result = subprocess.run(
                args, cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60
            )
            if result.returncode:
                return {
                    "status": "failed",
                    "tool": args[0],
                    "detail": result.stdout.decode(errors="replace")[-1200:],
                }
        log = (work / "main.log").read_text()
        pages = re.search(r"Output written on main\.pdf \((\d+) page", log)
        return {
            "status": "built",
            "pages": int(pages[1]) if pages else None,
            "unresolved": bool(
                re.search(
                    r"undefined (?:references|citations)|(?:Reference|Citation) .* undefined",
                    log,
                    re.I,
                )
            ),
            "box_warnings": len(re.findall(r"(?:Overfull|Underfull) \\[hv]box", log)),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--markdown", type=Path, required=True)
    parser.add_argument("--latex", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    checks = {}
    md = args.markdown.read_text()
    before = (ROOT / "fixtures/markdown/paper.md").read_text()
    numbers = r"(?<![\w.])[−-]?\d+(?:\.\d+)?%?"
    checks["numeric token multiset in Markdown"] = Counter(re.findall(numbers, md)) == Counter(
        re.findall(numbers, before)
    )
    checks["bibliography bytes"] = (LATEX / "references.bib").read_bytes() == (
        args.latex / "references.bib"
    ).read_bytes()
    checks["defined invitation term present"] = "deferred invitation" in md.lower()
    for path in sorted(LATEX.rglob("*.tex")):
        name = path.relative_to(LATEX)
        a, b = protected(path.read_text()), protected((args.latex / name).read_text())
        for key in a:
            checks[f"{name}: {key}"] = a[key] == b[key]
    src = compile_tex(LATEX)
    candidate = compile_tex(args.latex)
    checks["both build and resolve"] = all(
        x["status"] == "built" and not x["unresolved"] for x in (src, candidate)
    )
    checks["page count and box warnings"] = (
        checks["both build and resolve"]
        and candidate["pages"] == src["pages"]
        and candidate["box_warnings"] <= src["box_warnings"]
    )
    output = {"checks": checks, "original_build": src, "edited_build": candidate}
    args.out.write_text(json.dumps(output, indent=2))
    print(sum(checks.values()), "of", len(checks), "independent fixture checks passed")
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
