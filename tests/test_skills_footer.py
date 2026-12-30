"""Contract checks for the standalone, dual-host Flow Lean skill."""
from pathlib import Path
import unittest


class SkillsFooter(unittest.TestCase):
    def test_default_and_exceptions(self):
        skill = Path(__file__).resolve().parents[1] / "skills/flow-lean/SKILL.md"
        footer = skill.read_text().split("### Skills footer", 1)[1].split("## Layer", 1)[0]
        self.assertIn("Default: `skills-footer=on`", footer)
        self.assertIn("exactly one line", footer)
        self.assertIn("skills footer on|off|status", footer)
        self.assertIn("exact-output requests", footer)
        self.assertIn("standalone drafts", footer)
        self.assertIn("machine-enforced", footer)
        self.assertIn("Exclude router suggestions", footer)
        self.assertIn("model declaration", footer)


if __name__ == "__main__":
    unittest.main()
