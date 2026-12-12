import random
from pathlib import Path
import sys
import tempfile
import unittest
from fixture import ROOT, bundle, install

sys.path.insert(0, str(ROOT / "skills/beautiful-prose/scripts"))
from workers import apply_edits, WorkerError, sections  # noqa: E402
from integrity import check_invariants  # noqa: E402


class Installation(unittest.TestCase):
    def test_clean_repeat_collision_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "source"
            home = Path(tmp) / "home"
            bundle(root)
            collision = home / ".claude/skills/beautiful-prose"
            collision.mkdir(parents=True)
            self.assertNotEqual(install(root, home, False).returncode, 0)
            self.assertFalse((home / ".agents").exists())
            collision.rmdir()
            install(root, home)
            install(root, home)
            self.assertEqual(len([p for p in home.glob(".*/skills/*") if p.is_symlink()]), 12)
            source = root / "skills/humanizer/SKILL.md"
            source.write_text("customized")
            self.assertNotEqual(install(root, home, False).returncode, 0)
            self.assertEqual(source.read_text(), "customized")


class Properties(unittest.TestCase):
    def test_batches_use_original_coordinates(self):
        def replace(s, *pairs):
            return apply_edits(s, {"edits": [dict(old=a, new=b) for a, b in pairs]})

        for text, edits in [
            ("abc", [("ab", "X"), ("bc", "Y")]),
            ("aaa", [("aa", "A")]),
            ("abc", [("a", "d"), ("d", "e")]),
            ("abc", [("b", "x"), ("b", "y")]),
        ]:
            with self.assertRaises(WorkerError):
                replace(text, *edits)
        self.assertEqual(replace("abc", ("a", "b"), ("b", "a")), "bac")

    def test_generated_preservation_and_mutations(self):
        rng = random.Random(938)
        for i in range(100):
            atoms = [
                f"{i} kg",
                f"[@ref{i}]",
                f"$x_{i}$",
                f"`print({i})`",
                f"[source](paper-{i}.pdf)",
            ]
            rng.shuffle(atoms)
            prefix = "".join(rng.choices("éΖ你🌎", k=8))
            text = prefix + "\r\n\r\n" + "\n\n".join(atoms)
            self.assertEqual("".join(sections(text, rng.randint(1, 80))), text)
            original = {"a.md": text}
            self.assertFalse(
                check_invariants(original, {"a.md": text.replace(prefix, "A sentence.")})
            )
            for atom in atoms:
                self.assertTrue(check_invariants(original, {"a.md": text.replace(atom, "")}))


if __name__ == "__main__":
    unittest.main()
