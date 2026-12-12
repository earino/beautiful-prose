"""Lossless segmentation, hunk attribution and untrusted text in the local viewer."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/beautiful-prose/scripts"))
from changes import comparison, move_lines, passage, words, reading, markdown_passage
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
        # A short rewrite retains its label but fits inline.
        self.assertEqual(passage("Hello.", "An entirely new passage.")[:2], ("detail", "Rewrite"))
        self.assertIn("↵", passage("A", "A\n")[2])
        self.assertEqual(passage("A", "")[1], "Removed")
        self.assertEqual(passage("", "A")[1], "Added")

    def test_adaptive_keeps_shared_sentences_inline(self):
        tail = " Only then did a script match the vote to the original. That single vote sent the edit back."
        old = "The reader chose the right draft." + tail
        new = (
            "In the right draft, you could use the example to check your understanding of the definition. "
            "The reader chose that draft." + tail
        )
        for before, after in [(old, new), (new, old)]:
            layout, _, html = passage(before, after)
            self.assertEqual(layout, "detail")
            self.assertEqual(html.split('<div class="columns">')[0].count(tail), 1)
            _, spans = words(before, after)
            self.assertEqual("".join(x for _, x, _ in spans), before)
            self.assertEqual("".join(y for _, _, y in spans), after)

    def test_compact_layout(self):
        for before, after in [("", "added " * 35), ("gone " * 35, ""), ("Bird", "Cat")]:
            self.assertEqual(passage(before, after)[0], "detail")
        self.assertEqual(passage("birds " * 25, "cats " * 25)[0], "rewrite")

    def test_continuous_context_and_margin(self):
        a = "## <script>\n\nOld.\n\n> Shared.\n\nOld.\n"
        b = a.replace("Old.", "New.")
        page, count = comparison("p.md", a, b, {"p.md#1": "One review."})
        self.assertEqual(count, 2)
        self.assertEqual(page.count('class="marker"'), 2)
        self.assertEqual(page.count("One review."), 1)
        self.assertEqual(page.count('class="context quote prose">Shared.</div>'), 1)
        self.assertEqual(page.count("&gt; Shared.</div>"), 1)
        self.assertIn('class="context heading"', page)
        self.assertNotIn("<script>", page)
        self.assertNotIn("<header>", page)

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

    def test_reading_view_preserves_text(self):
        raw = '# Title\n<a id="trace"></a>\n**Left**\n> [Example](#trace)\n'
        self.assertEqual(reading(raw)[0], "Title\nLeft\nExample\n")
        page, _ = comparison("x.md", raw + "First.", raw + "Next.", {})
        self.assertIn('class="source"', page)
        self.assertNotIn('<a id="trace">', page)
        self.assertIn("&lt;a id=&quot;trace&quot;&gt;", page)
        literal, _ = comparison("x.txt", raw + "First.", raw + "Next.", {})
        self.assertNotIn('class="reading"', literal)

    def test_link_change_stays_visible(self):
        html = markdown_passage("[Read](old)", "[Read](new)")[2]
        self.assertIn("old", html)
        self.assertIn("new", html)
        self.assertNotIn('class="source"', html)
        mixed = markdown_passage("[Read](old)", "[Open](new)")[2]
        self.assertIn("Markup also changed", mixed)
        self.assertIn('class="source"', mixed)
        self.assertNotIn("<a ", mixed)

    def test_exact_recorded_reason(self):
        text = "First.\n\nSecond.\n\nLast."
        doc = Document({"p.md": text})
        move = dict(source="p.md", id=doc.files["p.md"][1], reason="Define this first.")
        spans = list(move_lines("p.md", text, [move]))
        self.assertEqual(spans, [(2, 3, move["reason"])])
        page, _ = comparison("p.md", text, "First.\n\nLast.", {}, moves=spans)
        self.assertIn(move["reason"], page)
        self.assertFalse(list(move_lines("other.md", text, [move])))
