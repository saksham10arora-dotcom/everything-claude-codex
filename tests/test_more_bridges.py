"""Check the installed hook formats and preserve custom settings on rollback."""

import json
import os
import subprocess
import unittest

import test_install_flow


@unittest.skipIf(os.name == "nt", "POSIX shell installer and Cline hook")
class MoreBridges(unittest.TestCase):
    def test_installed_hooks_and_rollback(self):
        inst = test_install_flow.InstallFlow()
        inst.setUp()
        self.addCleanup(inst.doCleanups)
        inst.env.update(
            XDG_CONFIG_HOME=str(inst.home / "config"),
            AGENT_SYNC_DIR=str(inst.home / ".agent-sync"),
            CLAUDE_CONFIG_DIR=str(inst.home / ".claude"),
            CODEX_HOME=str(inst.home / ".codex"),
        )
        gemini = inst.home / ".gemini/settings.json"
        copilot = inst.home / ".copilot/hooks/ecx-context.json"
        cline = inst.home / "Documents/Cline/Rules/Hooks/UserPromptSubmit"
        amp = inst.home / "config/amp/plugins/ecx-context.js"
        gemini.parent.mkdir()
        original = {"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "existing"}]}]}}
        gemini.write_text(json.dumps(original), encoding="utf-8")
        flags = ("--with-gemini", "--with-copilot", "--with-cline", "--with-amp")
        inst.install(*flags, "--dry-run")
        self.assertFalse(copilot.exists())
        inst.install(*flags)
        inst.install(*flags)
        entries = json.loads(gemini.read_text(encoding="utf-8"))["hooks"]["SessionStart"]
        self.assertEqual(len(entries), 2)
        cmds = json.loads(copilot.read_text(encoding="utf-8"))["hooks"]["sessionStart"]
        result = subprocess.run([cmds[0]["exec"], *cmds[0]["args"]], input="{}", text=True,
                                capture_output=True, env=inst.env, check=True, timeout=10)
        self.assertIn("--me copilot", json.loads(result.stdout)["additionalContext"])
        result = subprocess.run(entries[1]["hooks"][0]["command"], shell=True, input="{}", text=True,
                                capture_output=True, env=inst.env, check=True, timeout=10)
        self.assertIn("--me gemini", json.loads(result.stdout)["hookSpecificOutput"]["additionalContext"])
        result = subprocess.run([cline], input="{}", text=True, capture_output=True,
                                env=inst.env, check=True, timeout=10)
        self.assertIn("--me cline", json.loads(result.stdout)["contextModification"])
        self.assertIn("agent.start", amp.read_text(encoding="utf-8"))
        inst.invoke("--uninstall", "--vault", inst.vault)
        self.assertEqual(json.loads(gemini.read_text(encoding="utf-8")), original)
        self.assertFalse(copilot.exists())
        self.assertFalse(cline.exists())
        self.assertFalse(amp.exists())

    def test_gemini_reports_opt_outs_and_preserves_them_after_uninstall(self):
        inst = test_install_flow.InstallFlow()
        inst.setUp()
        self.addCleanup(inst.doCleanups)
        settings = inst.home / ".gemini/settings.json"
        settings.parent.mkdir()
        original = {
            "hooksConfig": {
                "enabled": False,
                "disabled": ["ecx-context", "another-hook"],
            },
        }
        settings.write_text(json.dumps(original), encoding="utf-8")

        result = inst.install("--with-gemini")
        self.assertIn("disabled in hooksConfig.enabled", result.stdout)
        self.assertIn("disabled in hooksConfig.disabled", result.stdout)
        installed = json.loads(settings.read_text(encoding="utf-8"))
        self.assertEqual(installed["hooksConfig"], original["hooksConfig"])
        self.assertEqual(len(installed["hooks"]["SessionStart"]), 1)

        inst.invoke("--uninstall", "--vault", inst.vault)
        self.assertEqual(json.loads(settings.read_text(encoding="utf-8")), original)
