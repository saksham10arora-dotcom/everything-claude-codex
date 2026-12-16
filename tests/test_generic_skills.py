"""Verify each reusable skill is discoverable after the standard install."""

import os
import unittest

import test_install_flow


class GenericSkills(unittest.TestCase):
    @unittest.skipIf(os.name == "nt", "POSIX shell installer")
    def test_engineering_skills_have_frontmatter_and_are_linked(self):
        installation = test_install_flow.InstallFlow()
        installation.setUp()
        self.addCleanup(installation.doCleanups)
        installation.install()

        for name in ("handoff", "review-before-push", "explain-diff", "pr-description", "debug-loop", "changelog"):
            for target in (".claude", ".agents"):
                with self.subTest(name=name, target=target):
                    path = installation.home / target / "skills" / name / "SKILL.md"
                    frontmatter = path.read_text(encoding="utf-8").split("---", 2)[1]
                    self.assertIn(f"\nname: {name}\n", frontmatter)
                    self.assertRegex(frontmatter, r"\ndescription: \S")
