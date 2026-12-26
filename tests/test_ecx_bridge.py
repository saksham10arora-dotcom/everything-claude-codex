"""agent-sync bridge for Antigravity, Cursor and OpenCode, and its install / uninstall."""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRIDGE = os.path.join(ROOT, "agent-sync", "ecx_bridge.py")
SYNC = os.path.join(ROOT, "agent-sync", "sync.py")


def ts(minutes_ago):
    return (datetime.now(timezone.utc) - timedelta(minutes=minutes_ago)).strftime("%Y-%m-%dT%H:%M:%S.000Z")


class Bridge(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.env = {**os.environ, "HOME": self.home, "USERPROFILE": self.home, "AGENT_SYNC_DIR": os.path.join(self.home, ".agent-sync")}
        for k in ("ECX_VAULT", "AGENT_SYNC_USER", "CLAUDE_CONFIG_DIR", "CODEX_HOME"):
            self.env.pop(k, None)
        claude = os.path.join(self.home, ".claude", "projects", "-tmp-proj", "s1.jsonl")
        os.makedirs(os.path.dirname(claude))
        with open(claude, "w") as f:
            f.write(json.dumps({"type": "user", "timestamp": ts(3), "cwd": "/tmp/proj",
                                "message": {"role": "user", "content": "the codeword is papaya"}}) + "\n")
        os.makedirs(self.env["AGENT_SYNC_DIR"])
        with open(os.path.join(self.env["AGENT_SYNC_DIR"], "config.json"), "w") as f:
            json.dump({"user": "Ada", "vault": "/notes"}, f)
        subprocess.run([sys.executable, SYNC, "send", "--from", "claude", "--to", "agy", "please check the plan"],
                       env=self.env, check=True, capture_output=True)

    def bridge(self, *args, stdin="{}"):
        out = subprocess.run([sys.executable, BRIDGE, *args], input=stdin, capture_output=True, text=True, env=self.env)
        self.assertEqual(out.returncode, 0, out.stderr)
        return out.stdout

    def test_agy_format_carries_turns_mail_and_name(self):
        ctx = json.loads(self.bridge("--me", "agy", "--format", "agy"))["injectSteps"][0]["systemMessage"]["systemMessage"]
        self.assertIn("the codeword is papaya", ctx)
        self.assertIn("please check the plan", ctx)
        self.assertIn("for Ada (notes vault: /notes)", ctx)
        self.assertIn("--from agy", ctx)

    def test_header_runs_the_python_that_runs_it_not_python3(self):
        # python3 only opens the Microsoft Store on Windows; the quoted sys.executable works everywhere.
        header = self.bridge("--me", "agy", "--format", "text").split("\n")[0]
        self.assertIn(f'"{sys.executable}" "', header)
        self.assertNotIn(" python3 ", header)   # the bare command that fails on Windows

    def test_mail_is_shown_once(self):
        self.bridge("--me", "agy", "--format", "agy")
        self.assertNotIn("please check the plan", self.bridge("--me", "agy", "--format", "agy"))

    def test_cursor_and_json_formats(self):
        self.assertIn("papaya", json.loads(self.bridge("--me", "cursor", "--format", "cursor"))["additional_context"])
        out = json.loads(self.bridge("--me", "opencode", "--format", "json"))
        self.assertEqual(sorted(out), ["header", "mail", "turns"])
        self.assertIn("papaya", out["turns"])

    def test_text_survives_a_cp1252_pipe(self):
        # Windows gives a pipe the cp1252 encoding; the context has "→" and "·" in it.
        self.env["PYTHONIOENCODING"] = "cp1252"
        self.assertIn("papaya", self.bridge("--me", "agy", "--format", "text"))

    def test_bad_input_never_breaks_the_session(self):
        self.assertIn("papaya", self.bridge("--me", "agy", "--format", "nonsense", stdin="not json"))
        os.remove(os.path.join(self.env["AGENT_SYNC_DIR"], "config.json"))
        with open(os.path.join(self.env["AGENT_SYNC_DIR"], "mail.jsonl"), "w") as f:
            f.write("{broken\n")
        self.bridge("--me", "agy", "--format", "agy", stdin="")       # exits 0, whatever it prints

    def test_agent_name_cannot_escape_the_state_folder(self):
        subprocess.run([sys.executable, SYNC, "send", "--from", "claude", "--to", "../../evil", "hi"],
                       env=self.env, check=True, capture_output=True)
        self.bridge("--me", "../../evil", "--format", "text")
        written = [os.path.join(d, n) for d, _, files in os.walk(self.home) for n in files if "evil" in n]
        self.assertTrue(all(os.path.dirname(w) == self.env["AGENT_SYNC_DIR"] for w in written), written)


class BridgeInstall(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.vault = os.path.join(self.home, "vault")
        self.env = {**os.environ, "HOME": self.home, "USERPROFILE": self.home}

    def run_script(self, name, *args):
        return subprocess.run([sys.executable, os.path.join(ROOT, "scripts", name), "--vault", self.vault, *args],
                              env=self.env, check=True, capture_output=True, text=True).stdout

    def path(self, *parts):
        return os.path.join(self.home, *parts)

    def load(self, *parts):
        with open(self.path(*parts)) as f:
            return json.load(f)

    def test_install_wires_all_three_and_reruns_add_nothing(self):
        for _ in range(2):
            self.run_script("install.py", "--name", "Ada", "--with-agy", "--with-cursor", "--with-opencode")
        agy = self.load(".gemini", "config", "hooks.json")["ecx-session-start"]["SessionStart"]
        self.assertEqual(len(agy), 1)
        self.assertIn("ecx_bridge.py --me agy --format agy", agy[0]["command"])
        self.assertNotIn("ECX_VAULT=", agy[0]["command"])           # no shell-only syntax
        cur = self.load(".cursor", "hooks.json")
        self.assertEqual(cur["version"], 1)
        self.assertEqual(len(cur["hooks"]["sessionStart"]), 1)
        with open(self.path(".config", "opencode", "plugin", "ecx.js")) as f:
            plugin = f.read()
        self.assertNotIn("__ECX_", plugin)
        self.assertIn(json.dumps(os.path.join(ROOT, "agent-sync", "ecx_bridge.py")), plugin)
        cfg = self.load(".agent-sync", "config.json")
        self.assertEqual((cfg["user"], cfg["vault"]), ("Ada", os.path.realpath(self.vault)))

    def test_uninstall_removes_bridges_and_keeps_your_own_hooks(self):
        os.makedirs(self.path(".cursor"))
        with open(self.path(".cursor", "hooks.json"), "w") as f:
            json.dump({"version": 1, "hooks": {"stop": [{"command": "./my-audit.sh"}]}}, f)
        self.run_script("install.py", "--name", "Ada", "--with-agy", "--with-cursor", "--with-opencode")
        self.run_script("uninstall.py")
        self.assertEqual(self.load(".cursor", "hooks.json"), {"version": 1, "hooks": {"stop": [{"command": "./my-audit.sh"}]}})
        self.assertFalse(os.path.exists(self.path(".gemini", "config", "hooks.json")))     # ECX made it; now empty
        self.assertFalse(os.path.exists(self.path(".config", "opencode", "plugin", "ecx.js")))

    def test_reading_the_opencode_plugin_closes_it(self):
        self.env["PYTHONWARNINGS"] = "always::ResourceWarning"
        # The second install finds the plugin the first one wrote; uninstall reads it before removing it.
        runs = [("install.py", "--name", "Ada", "--with-opencode")] * 2 + [("uninstall.py",)]
        for name, *args in runs:
            done = subprocess.run([sys.executable, os.path.join(ROOT, "scripts", name), "--vault", self.vault, *args],
                                  env=self.env, check=True, capture_output=True, text=True)
            self.assertNotIn("unclosed file", done.stderr, name)
        self.assertFalse(os.path.exists(self.path(".config", "opencode", "plugin", "ecx.js")))

    def test_someone_elses_opencode_plugin_is_left_alone(self):
        p = self.path(".config", "opencode", "plugin", "ecx.js")
        os.makedirs(os.path.dirname(p))
        with open(p, "w") as f:
            f.write("// my own plugin\n")
        self.run_script("install.py", "--name", "Ada", "--with-opencode")
        self.run_script("uninstall.py")
        with open(p) as f:
            self.assertEqual(f.read(), "// my own plugin\n")

    def test_with_opencode_keeps_plain_boot_command_without_claude_plugin(self):
        # a PATH without claude, or the real one registers the plugin here
        self.env["PATH"] = os.pathsep.join(d for d in os.environ["PATH"].split(os.pathsep)
                                           if not shutil.which("claude", path=d))
        out = self.run_script("install.py", "--name", "Ada", "--with-opencode")
        self.assertIn("say: /boot", out)
        self.assertNotIn("say: /ecx:boot", out)


if __name__ == "__main__":
    unittest.main()
