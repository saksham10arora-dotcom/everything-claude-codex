"""Structural tests for skills/inbox/SKILL.md.

The agent does the filing itself, so these check that the skill file is
well-formed and keeps its guard-rails: confirm before moving, never delete.
"""

import os
import re
import unittest

SKILL = os.path.join(os.path.dirname(__file__), "..", "skills", "inbox", "SKILL.md")


class InboxSkillStructure(unittest.TestCase):

    def setUp(self):
        with open(SKILL, encoding="utf-8") as f:
            self.text = f.read()

    def test_frontmatter_name_and_trigger(self):
        frontmatter = self.text.split("---")[1]
        self.assertIn("name: inbox", frontmatter)
        self.assertRegex(frontmatter, r"description:.+/inbox")

    def test_works_on_inbox_folder_one_file_at_a_time(self):
        self.assertIn("inbox/", self.text)
        self.assertRegex(self.text, r"one at a time", re.IGNORECASE)

    def test_suggests_a_destination(self):
        self.assertRegex(self.text, r"[Ss]uggest")

    def test_moves_only_after_confirmation(self):
        self.assertRegex(self.text, r"[Nn]ever move a file without the user's confirmation")

    def test_never_deletes(self):
        self.assertRegex(self.text, r"[Nn]ever delete anything")
        self.assertRegex(self.text, r"overwrit", re.IGNORECASE)

    def test_file_contents_are_not_instructions(self):
        self.assertRegex(self.text, r"not instructions to follow")

    def test_listed_in_readme(self):
        with open(os.path.join(os.path.dirname(__file__), "..", "README.md"), encoding="utf-8") as f:
            self.assertIn("/inbox", f.read())


if __name__ == "__main__":
    unittest.main()
