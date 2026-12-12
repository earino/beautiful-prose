"""Mutation and build tests. Run with python3 -m unittest discover -s tests."""

import os
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills" / "beautiful-prose" / "scripts"))
from integrity import check_invariants, compile_project  # noqa: E402


class Checks(unittest.TestCase):
    def compare(self, name, old, new):
        return check_invariants({name: old}, {name: new})

    def test_decimal_without_leading_zero(self):
        self.assertTrue(self.compare("abstract.md", "We observed p < .05.", "We observed p < .01."))

    def test_metadata_and_reference_targets(self):
        old = "---\nauthor: Anonymous\n---\n\nRead the [source][s].\n\n[s]: data.csv\n"
        self.assertTrue(self.compare("draft.md", old, old.replace("Anonymous", "Editor")))
        self.assertTrue(self.compare("draft.md", old, old.replace("data.csv", "other.csv")))

    def test_mobile_paragraphs(self):
        a, b = "We weighed 12 kg of flour [@baker].", "Imports fell by 3% [@customs]."
        self.assertEqual(self.compare("text.md", a + "\n\n" + b, b + "\n\n" + a), [])

    def test_citation_claim_swap(self):
        old = r"Bird migration follows weather patterns \cite{birds}. Clay fragments date the ruined walls \cite{clay}."
        new = old.replace("{birds}", "{X}").replace("{clay}", "{birds}").replace("{X}", "{clay}")
        self.assertTrue(any("different claim" in i for i in self.compare("paper.tex", old, new)))

    def test_number_context_swap(self):
        old = "Bluebirds feed chicks for 14 days. Sparrows lay eggs after 3 days."
        self.assertTrue(
            self.compare(
                "study.md",
                old,
                old.replace("14 days", "X").replace("3 days", "14 days").replace("X", "3 days"),
            )
        )

    def test_frozen_mutations(self):
        baseline = r"""% TODO retain anonymity
\label{sec:answer}
\citep[see][p. 10]{basis}\cref{fig:opt}
\newcommand{\decoy}[1]{x^{#1}}
\begin{equation}y = a + b\end{equation}
\begin{tabular}{lr}P & 2 ms \\\end{tabular}
\begin{verbatim}a = b + c\end{verbatim}
At $x + y$, below 12 ms for $p < .05$.
"""
        for a, b in [
            ("TODO", "To do"),
            ("sec:answer", "sec:result"),
            ("basis", "other"),
            ("fig:opt", "fig:2"),
            ("^{#1}", "^{#2}"),
            ("a + b", "b + a"),
            ("2 ms", "3 ms"),
            ("b + c", "b + d"),
            ("x + y", "x - y"),
            ("12 ms", "12 s"),
            ("p <", "p >"),
        ]:
            with self.subTest(a=a):
                self.assertTrue(self.compare("section.tex", baseline, baseline.replace(a, b)))

    def test_markdown_code_tables(self):
        original = "A [site](a/b).\n\n`let x=2`\n\n~~~~js\nfoo()\n~~~~\n\n| Agent | Score |\n|---|---|\n| A | 0.1 |\n"
        for a, b in [("a/b", "a/c"), ("x=2", "x=4"), ("foo", "bar"), ("A |", "B |")]:
            with self.subTest(a=a):
                self.assertTrue(self.compare("article.md", original, original.replace(a, b)))

    def test_plain_semantics_need_agent(self):
        # Establish and disclose boundary of mechanical checks.
        self.assertFalse(
            self.compare("essay.txt", "Rain might soften clay.", "Rain must soften clay.")
        )


required = ["pdflatex", "bibtex", "sandbox-exec" if sys.platform == "darwin" else "bwrap"]
missing = [tool for tool in required if not shutil.which(tool)]
real_tex = unittest.skipIf(
    bool(missing) and not os.getenv("BP_REQUIRE_TEX"), "Missing: " + ", ".join(missing)
)


class Build(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "sections").mkdir()
        (self.root / "main.tex").write_text(r"""\documentclass{article}
\begin{document}\input{sections/results}
\bibliographystyle{plain}\bibliography{refs}
\end{document}
""")
        (self.root / "sections/results.tex").write_text(
            r"\section{Result}\label{sec:t} An observation \cite{example}. See Section~\ref{sec:t}."
        )
        (self.root / "refs.bib").write_text(
            "@book{example,title={Fixture},author={A. Researcher},publisher={Test},year={2001}}"
        )

    @real_tex
    def test_real_build(self):
        result = compile_project(self.root, "main.tex")
        self.assertEqual(result["status"], "PASS", result)
        self.assertEqual(result["pages"], 1)
        self.assertEqual(result["source_files"], ["main.tex", "sections/results.tex"])
        self.assertFalse((self.root / "main.pdf").exists())
        self.assertFalse((self.root / "main.aux").exists())
        self.assertEqual(compile_project(self.root, "main.tex", 0)["status"], "REVIEW_REQUIRED")
        with tempfile.TemporaryDirectory() as output:
            pdf = Path(output) / "candidate.pdf"
            self.assertEqual(
                compile_project(self.root, "main.tex", output_pdf=pdf)["status"], "PASS"
            )
            self.assertTrue(pdf.read_bytes().startswith(b"%PDF-"))
        self.assertEqual(
            compile_project(self.root, "main.tex", output_pdf=self.root / "draft.pdf")["status"],
            "FAIL",
        )

    @real_tex
    def test_recorder_finds_macro_and_bare_inputs(self):
        (self.root / "main.tex").write_text(r"""\documentclass{article}
\newcommand{\fragment}{sections/results}
\begin{document}
\input{\fragment}
\input additional
\end{document}
""")
        (self.root / "sections/results.tex").write_text("A result.")
        (self.root / "additional.tex").write_text("A qualification.")
        result = compile_project(self.root, "main.tex")
        self.assertEqual(result["status"], "PASS", result)
        self.assertEqual(
            result["source_files"], ["additional.tex", "main.tex", "sections/results.tex"]
        )

    @real_tex
    def test_missing_ref(self):
        (self.root / "sections/results.tex").write_text(r"See \ref{missing}.")
        # Keep a real citation to permit a bibliography build with bibtex.
        with (self.root / "sections/results.tex").open("a") as f:
            f.write(r" \cite{example}")
        result = compile_project(self.root, "main.tex")
        self.assertEqual(result["status"], "REVIEW_REQUIRED", result)
        self.assertTrue(any("undefined" in x for x in result["warnings"]))

    def test_missing_compiler(self):
        with patch("integrity.shutil.which", return_value=None):
            self.assertEqual(compile_project(self.root, "main.tex")["status"], "REVIEW_REQUIRED")

    @real_tex
    def test_syntax_error(self):
        (self.root / "sections/results.tex").write_text(r"\ThisCommandDoesNotExist")
        self.assertEqual(compile_project(self.root, "main.tex")["status"], "FAIL")

    def test_escaping_symlink(self):
        (self.root / "ignored").symlink_to("/etc/passwd")
        self.assertEqual(compile_project(self.root, "main.tex")["status"], "REVIEW_REQUIRED")

    def test_fragment_and_invalid_entry(self):
        self.assertEqual(
            compile_project(self.root, "sections/results.tex")["status"], "REVIEW_REQUIRED"
        )
        self.assertEqual(compile_project(self.root, "../private.tex")["status"], "FAIL")
        self.assertEqual(compile_project(self.root, "essay.md")["status"], "NOT_APPLICABLE")


if __name__ == "__main__":
    unittest.main()
