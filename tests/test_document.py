"""Lossless source indexing and cross-section movement tests."""

import random
import sys
import unittest
from fixture import ROOT

sys.path.insert(0, str(ROOT / "skills/beautiful-prose/scripts"))
from document import Document, DocumentError  # noqa: E402
from workers import sections  # noqa: E402


def move(key, anchor, side="before"):
    return dict(id=key, anchor=anchor, position=side, reason="Introduce a prerequisite")


class Layout(unittest.TestCase):
    def test_lossless_round_trip_and_stable_duplicates(self):
        rng = random.Random(12)
        for i in range(50):
            paragraphs = [
                rng.choice(["Same.", "Same.", "École.", "狗。", "Más texto."]) for _ in range(i)
            ]
            text = "\n\n" + "".join(
                p + rng.choice(["\n\n", "\r\n\r\n", "\n  \n", "\n\n\n"]) for p in paragraphs
            )
            before = Document({"a.md": text})
            after = Document({"a.md": "New first paragraph.\n\n" + text})
            self.assertEqual(len(before.blocks), i)
            self.assertEqual(before.files["a.md"], after.files["a.md"][1:])
            self.assertEqual(before.move([])[0]["a.md"], text)

    def test_cross_file_and_section_permutation(self):
        for suffix, heading in [("tex", r"\section{Intro}"), ("md", "# Intro")]:
            a, b = "a." + suffix, "b." + suffix
            doc = Document({a: heading + "\n\nStart.\n", b: "Keep.\n\nFirst.\n\nSecond."})
            start = doc.files[a][-1]
            keep, first, second = doc.files[b]
            output, history = doc.move([move(first, start), move(second, start)])
            self.assertEqual(output, {a: heading + "\n\nFirst.\n\nSecond.\n\nStart.\n", b: "Keep."})
            self.assertEqual(history[0]["destination_section"], doc.files[a][0])
            self.assertEqual(doc.files[b], [keep, first, second])

    def test_invalid_moves_are_atomic(self):
        doc = Document({"a.md": "# Header\n\nAlpha\n\nBeta", "b.md": "Solo", "z.txt": "Text"})
        heading, a, b = doc.files["a.md"]
        c = doc.files["b.md"][0]
        d = doc.files["z.txt"][0]
        snapshot = doc.render(doc.files)
        for ops in [
            [move(a, a)],
            [move(heading, a)],
            [move(a, heading)],
            [move(a, b), move(b, a)],
            [move(a, b), move(a, b)],
            [move(a, "unknown")],
            [move(a, b, "into")],
            [move(c, b)],
            [move(a, d)],
            ["bad"],
            None,
        ]:
            with self.assertRaises(DocumentError):
                doc.move(ops)
            self.assertEqual(doc.render(doc.files), snapshot)
        for bad in [[a, b], [a, b, b], [a, b, "unknown"]]:
            with self.assertRaises(DocumentError):
                doc.render(dict(doc.files, **{"a.md": bad}))

    def test_opaque_markup(self):
        samples = {
            "paper.md": "---\ntitle: X\n\nmetadata\n---\n\n~~~py\n\nunsafe\n\n~~~\n\n> quote\n\n# Header\n\n- item",
            "paper.tex": r"""\documentclass{article}

Preamble

\begin{document}

\begin{equation}

unsafe

\end{equation}

\caption{Words}

\end{document}""",
        }
        self.assertFalse(any(b.movable for b in Document(samples).blocks.values()))

    def test_large_document(self):
        paragraphs = [f"Sample {i}. " + ("Ω" * 160) for i in range(5000)]
        text = "\r\n\r\n".join(paragraphs)
        doc = Document({"essay.txt": text})
        ids = doc.files["essay.txt"]
        self.assertGreater(len(sections(text)), 40)
        output, _ = doc.move([move(ids[-1], ids[1])])
        self.assertEqual(
            output["essay.txt"].split("\r\n\r\n"),
            paragraphs[:1] + paragraphs[-1:] + paragraphs[1:-1],
        )
