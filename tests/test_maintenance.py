"""Cross-check current installation instructions separately from historical study records."""

from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/beautiful-prose"


class Maintenance(unittest.TestCase):
    def test_current_versions(self):
        manifest = (ROOT / "pyproject.toml").read_text()
        runtime = (SKILL / "scripts/metrics.py").read_text()
        version = re.search(r'^version\s*=\s*"([^"]+)"', manifest, re.M)[1]
        self.assertIn(f'VERSION = "{version}"', runtime)
        pin = r"@the-open-engine-company/zeroshot@(\d+\.\d+\.\d+)"
        ci = (ROOT / ".github/workflows/ci.yml").read_text()
        versions = set(re.findall(pin, ci))
        self.assertEqual(len(versions), 1)
        for path in (
            ROOT / "packaging/INSTALL.md",
            SKILL / "references/integration.md",
            SKILL / "scripts/orchestration.py",
        ):
            with self.subTest(path=path):
                self.assertEqual(set(re.findall(pin, path.read_text())), versions)
        self.assertIn(
            "Zeroshot " + next(iter(versions)), (SKILL / "references/zeroshot.md").read_text()
        )

    def test_contributor_links(self):
        self.assertIn("## Unreleased\n", (ROOT / "CHANGELOG.md").read_text())
        self.assertIn("@AGENTS.md", (ROOT / "CLAUDE.md").read_text().splitlines())
        for name in ("README.md", "CHANGELOG.md", "AGENTS.md"):
            for link in re.findall(r"\]\(([^)]+)\)", (ROOT / name).read_text()):
                if ":" not in link and not link.startswith("#"):
                    self.assertTrue((ROOT / link.split("#")[0]).exists(), f"{name}: {link}")
