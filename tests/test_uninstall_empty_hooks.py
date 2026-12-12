"""Uninstall removes ECX hooks but leaves keys the user already had, even empty ones."""
import importlib.util
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))

SPEC = importlib.util.spec_from_file_location(
    "ecx_uninstall", os.path.join(os.path.dirname(__file__), "..", "scripts", "uninstall.py"))
un = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(un)
ECX_CMD = f'python3 "{un.ECX}/hooks/guard_dangerous.py"'


class EmptyHooksKept(unittest.TestCase):
    def test_user_empty_hooks_key_stays(self):
        cfg = {"hooks": {}, "model": "x"}
        self.assertEqual(un.strip_hooks(cfg), 0)
        self.assertEqual(cfg, {"hooks": {}, "model": "x"})

    def test_user_empty_event_stays(self):
        cfg = {"hooks": {"Stop": []}}
        un.strip_hooks(cfg)
        self.assertEqual(cfg, {"hooks": {"Stop": []}})

    def test_ecx_only_hooks_are_removed_with_their_key(self):
        cfg = {"hooks": {"PreToolUse": [{"matcher": "Bash", "hooks": [{"type": "command", "command": ECX_CMD}]}]}}
        self.assertEqual(un.strip_hooks(cfg), 1)
        self.assertEqual(cfg, {})

    def test_user_hook_beside_ecx_hook_stays(self):
        mine = {"type": "command", "command": "echo mine"}
        cfg = {"hooks": {"Stop": [{"hooks": [{"type": "command", "command": ECX_CMD}, mine]}], "Start": []}}
        self.assertEqual(un.strip_hooks(cfg), 1)
        self.assertEqual(cfg, {"hooks": {"Stop": [{"hooks": [mine]}], "Start": []}})

    def test_cursor_empty_hooks_key_stays(self):
        cfg = {"version": 1, "hooks": {}}
        self.assertEqual(un.strip_cursor(cfg), [])
        self.assertEqual(cfg, {"version": 1, "hooks": {}})

    def test_cursor_ecx_only_file_is_emptied(self):
        cfg = {"version": 1, "hooks": {"stop": [{"command": ECX_CMD}]}}
        self.assertEqual(un.strip_cursor(cfg), ["1 hook"])
        self.assertEqual(cfg, {})

    def test_clean_file_restores_empty_keys_from_backup(self):
        # Install filled the user's empty "hooks" and "Stop" with ECX hooks; uninstall empties them again.
        d = tempfile.mkdtemp()
        path = os.path.join(d, "settings.json")
        with open(path + ".ecx-bak", "w") as f:
            json.dump({"hooks": {"Stop": []}, "env": {}, "model": "x"}, f)
        with open(path, "w") as f:
            json.dump({"hooks": {"Stop": [{"hooks": [{"type": "command", "command": ECX_CMD}]}]},
                       "env": {}, "model": "x"}, f)
        un.clean_file(path)
        with open(path) as f:
            self.assertEqual(json.load(f), {"hooks": {"Stop": []}, "env": {}, "model": "x"})


if __name__ == "__main__":
    unittest.main()
