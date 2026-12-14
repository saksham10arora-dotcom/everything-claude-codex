"""Docs that must not drift from the code: README counts and the troubleshooting table."""
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


class ReadmeCounts(unittest.TestCase):
    def setUp(self):
        self.readme = read("README.md")

    def test_skill_count_matches_skills_folder(self):
        skills = [d for d in os.listdir(os.path.join(ROOT, "skills"))
                  if os.path.isfile(os.path.join(ROOT, "skills", d, "SKILL.md"))]
        self.assertIn(f"| Skills | **{len(skills)}** |", self.readme)
        self.assertIn(f"{len(skills)} skills:", self.readme)

    def test_hook_count_matches_installer(self):
        calls = len(re.findall(r"\badd_hooks\(", read("scripts", "install.py"))) - 1   # minus the def
        self.assertIn(f"| Hooks | **{calls}** |", self.readme)

    def test_test_count_is_a_floor_that_holds(self):
        claimed = {int(n) for n in re.findall(r"(\d+)\+ tests|\| Tests \| \*\*(\d+)\+\*\*", self.readme) for n in n if n}
        self.assertTrue(claimed, "README should state a test floor like 300+")
        found = sum(len(re.findall(r"^\s+def test_", read("tests", f), re.M))
                    for f in os.listdir(os.path.join(ROOT, "tests")) if f.startswith("test_") and f.endswith(".py"))
        for n in claimed:
            self.assertGreaterEqual(found, n)

    def test_linked_docs_exist(self):
        for link in re.findall(r"\]\((docs/[^)#]+)", self.readme):
            self.assertTrue(os.path.exists(os.path.join(ROOT, link)), link)


class WindowsPython(unittest.TestCase):
    def test_skills_that_run_python_say_what_to_type_on_windows(self):
        for skill in ("catchup", "watchdog"):
            text = read("skills", skill, "SKILL.md")
            self.assertIn("`python3`", text, skill)
            self.assertIn("(`python` on Windows", text, skill)


class Troubleshooting(unittest.TestCase):
    def test_every_doctor_line_is_listed(self):
        doc = read("docs", "troubleshooting.md").lower()
        # the name is check()'s second argument and warn()'s first
        names = re.findall(r'\b(?:check\([^\n]*?,\s*|warn\()f?"([^"]+)"', read("scripts", "doctor.py"))
        self.assertGreater(len(names), 10)
        for name in names:
            label = re.sub(r"\{[^}]*\}", "", name)   # drop f-string values
            label = re.sub(r"\(.*", "", label).strip(" :,").lower()
            if len(label) >= 3:
                self.assertIn(label, doc, f"doctor line '{name}' is missing from docs/troubleshooting.md")


if __name__ == "__main__":
    unittest.main()
