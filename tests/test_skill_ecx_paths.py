"""Verify every $ECX/... path referenced in skills/*/SKILL.md exists in the repository."""

import glob
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ECX_PATH_RE = re.compile(r"\$\{?ECX\}?/([A-Za-z0-9_./-]+)")


class SkillEcxPaths(unittest.TestCase):
    def test_all_skill_ecx_paths_exist(self):
        skill_files = sorted(glob.glob(os.path.join(ROOT, "skills", "*", "SKILL.md")))
        self.assertTrue(skill_files, "Expected at least one skills/*/SKILL.md file")
        checked = []
        for path in skill_files:
            with open(path, encoding="utf-8") as f:
                text = f.read()
            rel_skill = os.path.relpath(path, ROOT)
            for match in ECX_PATH_RE.finditer(text):
                rel_target = match.group(1).rstrip(".,:;)")
                target = os.path.join(ROOT, rel_target)
                self.assertTrue(
                    os.path.exists(target),
                    f"{rel_skill} references $ECX/{rel_target}, which does not exist at {target}",
                )
                checked.append((rel_skill, rel_target))
        self.assertGreater(len(checked), 0, "Expected at least one $ECX/... path in skills/*/SKILL.md")

    def test_video_notes_skill_uses_ecx_env_and_requirements(self):
        path = os.path.join(ROOT, "skills", "video-notes", "SKILL.md")
        with open(path, encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn("~/.ecx/watch-notes", text)
        self.assertIn("$ECX/watch-notes/wn_gather.py", text)
        self.assertIn("$ECX/watch-notes/requirements.txt", text)
        self.assertIn("yt-dlp", text)
        self.assertIn("ffmpeg", text)


if __name__ == "__main__":
    unittest.main()
