import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from skill_md_lint import lint, main  # noqa: E402

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


class LintTests(unittest.TestCase):
    def test_good_skill_passes(self):
        self.assertEqual(lint(EXAMPLES / "good-skill" / "SKILL.md"), [])
        self.assertEqual(main([str(EXAMPLES / "good-skill")]), 0)

    def test_bad_skill_is_blocked(self):
        findings = lint(EXAMPLES / "bad-skill" / "SKILL.md")
        codes = {f.code for f in findings}
        self.assertTrue(
            {"NAME002", "NAME003", "DESC002", "TOOL001", "BODY002", "REF001"}
            <= codes)
        self.assertEqual(main([str(EXAMPLES / "bad-skill")]), 1)

    def test_missing_path_is_usage_error(self):
        self.assertEqual(main(["/nonexistent/path"]), 2)

    def test_missing_frontmatter_and_strict_warnings(self):
        with tempfile.TemporaryDirectory() as tmp:
            skill_dir = Path(tmp) / "demo-skill"
            skill_dir.mkdir()
            (skill_dir / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: short\n---\n\n"
                "# Demo\n\nDo the thing.\n", encoding="utf-8")
            # Only a warning: passes normally, fails under --strict.
            self.assertEqual(main([str(skill_dir)]), 0)
            self.assertEqual(main([str(skill_dir), "--strict"]), 1)

            (skill_dir / "SKILL.md").write_text(
                "# No frontmatter\n\nBody.\n", encoding="utf-8")
            codes = {f.code for f in lint(skill_dir / "SKILL.md")}
            self.assertIn("FM001", codes)


if __name__ == "__main__":
    unittest.main()
