import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from scripts import ecx_inventory, ecx_setup


class ExistingVault(unittest.TestCase):
    def test_existing_config_is_local_and_read_only(self):
        with tempfile.TemporaryDirectory() as root, patch.dict(os.environ, HOME=root, USERPROFILE=root):
            vault = Path(root, "notes")
            hooks = vault / ".claude"
            skill = hooks / "skills" / "boot"
            skill.mkdir(parents=True)
            (skill / "skill.md").touch()
            guard = hooks / "guard_dangerous.py"
            line = hooks / "statusline.sh"
            server = hooks / "smart_router_mcp_server.py"
            for path in (guard, line, server):
                path.touch()
            cfg = {"hooks": {"PreToolUse": [{"hooks": [{"command": f'"{sys.executable}" "{guard}"'}]}]},
                   "statusLine": {"command": f'"{line}"'}}
            (hooks / "settings.json").write_text(json.dumps(cfg))
            entry = {"command": sys.executable, "args": [str(server)]}
            (vault / ".mcp.json").write_text(json.dumps({"mcpServers": {"vault-router": entry}}))
            (vault / ".remember").mkdir()
            (vault / ".remember" / "hot.md").touch()

            def snapshot():
                return {p: p.stat().st_mtime_ns for p in vault.rglob("*")}

            before = snapshot()
            parts = {p["id"]: p for p in ecx_setup.status(str(vault))["parts"]}
            self.assertEqual(before, snapshot())
            self.assertTrue(parts["core"]["installed"])
            self.assertIn("guard on (vault)", parts["core"]["detail"])
            self.assertIn("status line on", parts["core"]["detail"])
            self.assertIn("core skills 1/", parts["core"]["detail"])
            self.assertTrue(parts["search"]["installed"])
            self.assertFalse(parts["search"]["removable"])
            self.assertFalse(ecx_inventory.guard({"hooks": {"Stop": cfg["hooks"]["PreToolUse"]}}))
            self.assertFalse(ecx_inventory.guard({**cfg, "disableAllHooks": True}))
            self.assertFalse(ecx_inventory.existing_search({"mcpServers": {"vault-router": dict(entry, disabled=True)}}))
            for path in (guard, line, server):
                path.unlink()
            self.assertFalse(ecx_inventory.guard(cfg))
            self.assertFalse(ecx_inventory.status_line(cfg))
            self.assertFalse(ecx_inventory.existing_search({"mcpServers": {"vault-router": entry}}))
