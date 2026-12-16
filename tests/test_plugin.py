"""The Claude Code and Codex plugins ship a copy of the danger guard and a setup skill."""

import filecmp
import json
import os
import unittest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")


class Plugin(unittest.TestCase):
    def test_plugin_guard_is_the_same_file_as_the_hook(self):
        self.assertTrue(filecmp.cmp(os.path.join(ROOT, "hooks", "guard_dangerous.py"),
                                    os.path.join(ROOT, "plugin", "hooks", "guard_dangerous.py"), shallow=False),
                        "copy hooks/guard_dangerous.py to plugin/hooks/ after changing it")

    def test_manifests_parse_and_point_at_the_plugin(self):
        load = lambda *p: json.load(open(os.path.join(ROOT, *p), encoding="utf-8"))
        self.assertEqual(load(".claude-plugin", "marketplace.json")["plugins"][0]["source"], "./plugin")
        self.assertEqual(load(".agents", "plugins", "marketplace.json")["plugins"][0]["source"]["path"], "./plugin")
        version = open(os.path.join(ROOT, "VERSION")).read().strip().split("+")[0]
        for manifest in ((".claude-plugin", "plugin.json"), (".codex-plugin", "plugin.json")):
            self.assertEqual(load("plugin", *manifest)["version"], version, manifest)
        hook = load("plugin", "hooks", "hooks.json")["hooks"]["PreToolUse"][0]
        self.assertEqual(hook["matcher"], "Bash")
        self.assertIn("${CLAUDE_PLUGIN_ROOT}/hooks/guard_dangerous.py", hook["hooks"][0]["command"])
        self.assertTrue(os.path.isfile(os.path.join(ROOT, "plugin", "skills", "setup", "SKILL.md")))

    def test_directory_listing_is_the_setup_skill_without_hooks(self):
        # The Claude plugin directory takes hooks and scripts only from Verified organizations,
        # and refuses set-up steps that fetch unpinned code, so directory/ ships a guide that points to the
        # install page; plugin/ keeps the guard and the hands-on setup for GitHub installs.
        guide = open(os.path.join(ROOT, "directory", "skills", "setup", "SKILL.md"), encoding="utf-8").read()
        self.assertIn("https://github.com/saksham10arora-dotcom/everything-claude-codex#install-in-30-seconds", guide)
        self.assertNotIn("git clone", guide)
        self.assertNotIn("install.sh", guide)
        with open(os.path.join(ROOT, "README.md"), encoding="utf-8") as f:
            self.assertIn("## Install in 30 seconds", f.read())
        manifest = json.load(open(os.path.join(ROOT, "directory", ".claude-plugin", "plugin.json"), encoding="utf-8"))
        self.assertEqual(manifest["version"], open(os.path.join(ROOT, "VERSION")).read().strip().split("+")[0])
        self.assertFalse(os.path.exists(os.path.join(ROOT, "directory", "hooks")))
