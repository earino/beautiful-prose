"""Lossless segmentation, hunk attribution and untrusted text in the local viewer."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/beautiful-prose/scripts"))
from changes import comparison, move_lines, passage, words
from document import Document
from project import difference


class Comparison(unittest.TestCase):
    def test_tokens_preserve_both_sides(self):
        for a, b in [
            ("She’s here.\r\n", "She’s there.\n"),
            ("abc\tdef", "abc  def"),
            ("", "word"),
            ("π ≈ 3.14。\n", "π ≈ 3.14!\n"),
            ("hello " * 4000, "hello " * 3000),
        ]:
            _, spans = words(a, b)
            self.assertEqual(a, "".join(x for _, x, y in spans))
            self.assertEqual(b, "".join(y for _, x, y in spans))

    def test_layout_and_markup(self):
        self.assertEqual(passage("This bird is blue.", "This bird is red.")[0], "detail")
        self.assertEqual(passage("Hello.", "An entirely new passage.")[0], "rewrite")
        self.assertIn("↵", passage("A", "A\n")[2])
        self.assertEqual(passage("A", "")[1], "Removed")
        self.assertEqual(passage("", "A")[1], "Added")

    def test_hunk_ids_and_escaping(self):
        name = "chapters/one<em>.tex"
        a = "First\n" + "Same\n" * 12 + "Last\n"
        b = "<img src=x>\n" + "Same\n" * 12 + "After\n"
        _, keys = difference({name: a}, {name: b})
        checks = {k: "</script> note " + k for k in keys}
        page, count = comparison(name, a, b, checks, 7)
        self.assertEqual(len(keys), 2)
        self.assertEqual(count, 2)
        self.assertIn("edit-9", page)
        self.assertEqual(page.count("Fidelity review"), 2)
        self.assertNotIn("<em>", page)
        self.assertNotIn("<img", page)
        self.assertNotIn("</script>", page)

    def test_exact_recorded_reason(self):
        text = "First.\n\nSecond.\n\nLast."
        doc = Document({"p.md": text})
        move = dict(source="p.md", id=doc.files["p.md"][1], reason="Define this first.")
        spans = list(move_lines("p.md", text, [move]))
        self.assertEqual(spans, [(2, 3, move["reason"])])
        page, _ = comparison("p.md", text, "First.\n\nLast.", {}, moves=spans)
        self.assertIn(move["reason"], page)
        self.assertFalse(list(move_lines("other.md", text, [move])))
