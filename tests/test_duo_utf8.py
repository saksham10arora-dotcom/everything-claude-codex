"""duo reads and writes its text files as UTF-8, whatever the system's default encoding is.

On Windows the default is the ANSI code page (cp1252 on most machines), so duo used to crash writing a report
with a character like "→" in it, and misread non-ASCII text in context files, plans, drafts and protected paths.
These tests run duo's code in a Python whose default file encoding isn't UTF-8: ASCII under the C locale on
macOS and Linux, the ANSI code page on Windows.
"""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest
from unittest import mock

from duo import duo as cli

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEXT = "Ky\u014dto \u2192 caf\u00e9 \u2713"   # "ō" is byte 0x8d in UTF-8, which cp1252 can't decode


def legacy(code, **env):
    """Run code where open() doesn't default to UTF-8, and return the JSON it prints."""
    env = {**os.environ, "LC_ALL": "C", "LANG": "C", "PYTHONUTF8": "0", "PYTHONCOERCECLOCALE": "0",
           "PYTHONIOENCODING": "utf-8", **env}
    r = subprocess.run([sys.executable, "-c", textwrap.dedent(code)], cwd=ROOT, env=env, capture_output=True,
                       text=True, encoding="utf-8", timeout=60)
    if r.returncode:
        raise AssertionError(r.stderr[-3000:])
    return json.loads(r.stdout)


def write(path, text):
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


class Utf8(unittest.TestCase):
    def test_the_default_encoding_here_is_not_utf8(self):
        enc = legacy("import json, os\nwith open(os.devnull) as f:\n    print(json.dumps(f.encoding))")
        self.assertNotIn(enc.lower().replace("-", ""), ("utf8", "utf8sig"))

    def test_report_keeps_text_the_default_encoding_cannot_hold(self):
        rd = tempfile.mkdtemp()
        write(os.path.join(rd, "summary.md"), TEXT)
        path = legacy(f"""
            import json, time
            from duo import report
            ev = [{{"seq": 1, "ts": time.time(), "agent": "codex", "kind": "tool", "name": "shell",
                    "detail": {ascii(TEXT)}, "status": "ok"}}]
            print(json.dumps(report.write({rd!r}, ev, {rd!r}, "done")))
        """)
        with open(path, encoding="utf-8") as f:
            self.assertGreaterEqual(f.read().count(TEXT), 2)   # the agents' summary, and the action log

    def make_repo(self):
        """A repo with one commit, returned with that commit's hash. Git runs with its own identity."""
        repo = os.path.realpath(tempfile.mkdtemp())
        subprocess.run(["git", "init", "-q", repo], check=True)
        self.git = ["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@example.com"]
        write(os.path.join(repo, "a.txt"), "a")
        subprocess.run([*self.git, "add", "a.txt"], check=True)
        subprocess.run([*self.git, "commit", "-q", "-m", "first"], check=True)
        base = subprocess.run([*self.git, "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
        return repo, base

    def test_report_shows_a_non_ascii_commit_message(self):
        # git writes UTF-8: a commit message with "o-macron" and "e-acute" must reach the report as written.
        repo, base = self.make_repo()
        write(os.path.join(repo, "b.txt"), "b")
        subprocess.run([*self.git, "add", "b.txt"], check=True)
        subprocess.run([*self.git, "commit", "-q", "-m", TEXT], check=True)
        rd = tempfile.mkdtemp()
        path = legacy(f"""
            import json, time
            from duo import report
            ev = [{{"seq": 1, "ts": time.time(), "agent": "duo", "kind": "status", "base": {base!r}}}]
            print(json.dumps(report.write({rd!r}, ev, {repo!r}, "done")))
        """)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        self.assertIn(TEXT, text)
        self.assertIn("café", text)
        self.assertNotIn("cafÃ©", text)   # e-acute in UTF-8, read as cp1252

    def test_snapshot_lists_a_file_with_a_non_ascii_name(self):
        # git lists the name as UTF-8 bytes in -z mode, so a file named "Kyo-macron-to.txt" must not stop duo.
        repo, _ = self.make_repo()
        name = "Kyōto.txt"
        write(os.path.join(repo, name), "x")
        files = legacy(f"""
            import json
            from duo import duo
            print(json.dumps(sorted(duo.snapshot({repo!r}))))
        """)
        self.assertIn(os.path.join(repo, name), files)

    def test_brief_reads_context_files_as_utf8(self):
        p = os.path.join(tempfile.mkdtemp(), "hot.md")
        write(p, TEXT)
        brief = legacy("""
            import json
            from duo import context
            print(json.dumps(context.brief("Claude", "Codex", "the goal", "Ada", "run")))
        """, ECX_DUO_CONTEXT=p, ECX_DUO_CATCHUP="0")
        self.assertIn(TEXT, brief)

    def test_claude_gets_its_brief_file_as_utf8(self):
        # The brief carries the catch-up of recent sessions, the goal and the context files: "→" is common.
        brief = legacy(f"""
            import asyncio, json
            from duo import claude_agent
            seen = {{}}

            async def fake_exec(*cmd, **kw):   # read the brief file the agent hands to claude, then stop
                with open(cmd[cmd.index("--append-system-prompt-file") + 1], encoding="utf-8") as f:
                    seen["brief"] = f.read()
                raise RuntimeError("stop here")

            async def go():
                claude_agent.asyncio.create_subprocess_exec = fake_exec
                try:
                    await claude_agent.ClaudeAgent(".", "sonnet", "medium").start({ascii(TEXT)}, "hi")
                except RuntimeError:
                    pass

            asyncio.run(go())
            print(json.dumps(seen.get("brief")))
        """)
        self.assertEqual(brief, TEXT)

    def test_protected_paths_with_non_ascii_names(self):
        home = tempfile.mkdtemp()
        os.makedirs(os.path.join(home, ".config", "ecx"))
        write(os.path.join(home, ".config", "ecx", "protected"), "~/J\u00f6rg/private\n")
        paths = legacy("""
            import json
            from duo import duo
            print(json.dumps(duo.protected_paths()))
        """, HOME=home, USERPROFILE=home, ECX_PROTECTED="")
        self.assertEqual(paths, [home + "/J\u00f6rg/private"])

    def test_protected_file_that_is_not_utf8_stops_duo(self):
        home = tempfile.mkdtemp()
        os.makedirs(os.path.join(home, ".config", "ecx"))
        with open(os.path.join(home, ".config", "ecx", "protected"), "wb") as f:
            f.write(b"~/J\xf6rg/private\n")   # "J\xf6rg" in cp1252, which isn't UTF-8
        with mock.patch.dict(os.environ, {"HOME": home, "USERPROFILE": home, "ECX_PROTECTED": ""}):
            with self.assertRaises(SystemExit) as e:
                cli.protected_paths()
        self.assertIn("UTF-8", str(e.exception))

    def test_allow_rule_warning_shows_non_ascii_rules(self):
        d = tempfile.mkdtemp()
        os.makedirs(os.path.join(d, ".claude"))
        write(os.path.join(d, ".claude", "settings.json"), json.dumps({"permissions": {"allow": [f"Read({TEXT})"]}},
                                                                      ensure_ascii=False))
        warnings = legacy(f"""
            import json
            from duo import duo
            print(json.dumps(duo.allow_rule_warnings({d!r})))
        """)
        self.assertTrue(any(TEXT in w for w in warnings), warnings)

    def test_exclude_file_with_non_ascii_lines(self):
        d = os.path.realpath(tempfile.mkdtemp())
        subprocess.run(["git", "init", "-q", d], check=True)
        exclude = os.path.join(d, ".git", "info", "exclude")
        write(exclude, f"{TEXT}/\n")
        legacy(f"""
            import json
            from duo import duo
            duo.add_exclude({d!r}); duo.add_exclude({d!r})
            print("null")
        """)
        with open(exclude, encoding="utf-8") as f:
            text = f.read()
        self.assertTrue(text.startswith(f"{TEXT}/\n"), text)
        self.assertEqual(text.splitlines().count(".duo/"), 1)

    def test_drafts_and_plan_reach_the_other_agent_and_the_card_intact(self):
        out = legacy(f"""
            import asyncio, json, os
            from duo.orchestrator import Limits
            from tests.duo_fakes import make, tick

            async def go():
                o, a, log, work, rd = make(limits=Limits(idle_delay=5), council=True)
                task = asyncio.ensure_future(o.run("the goal"))
                await tick()
                for n in ("claude", "codex"):
                    with open(os.path.join(rd, "draft-" + n + ".md"), "w", encoding="utf-8") as f:
                        f.write({ascii(TEXT)} + " from " + n)
                a["claude"].say("[[READY: draft]]")
                a["codex"].say("[[READY: draft]]")
                await tick()
                with open(os.path.join(rd, "plan.md"), "w", encoding="utf-8") as f:
                    f.write({ascii(TEXT)})
                a["claude"].say("[[READY: plan]]")
                a["codex"].say("[[READY: plan]]")
                await tick()
                cards = [e for e in log.all() if e["kind"] == "card_open"]
                task.cancel()
                return {{"codex_got": a["codex"].sent, "plan": cards[0]["plan"] if cards else None}}

            print(json.dumps(asyncio.run(go())))
        """)
        self.assertTrue(any(TEXT + " from claude" in s for s in out["codex_got"]), out["codex_got"])
        self.assertEqual(out["plan"], TEXT)

    def test_codex_mcp_server_names_come_from_a_utf8_config_toml(self):
        p = os.path.join(tempfile.mkdtemp(), "config.toml")
        write(p, f'# {TEXT}\n[mcp_servers.alpha]\ncommand = "a"\n\n[mcp_servers."caf\u00e9"]\ncommand = "b"\n')
        names = legacy(f"""
            import json
            from duo.codex_agent import mcp_servers
            print(json.dumps(mcp_servers({p!r})))
        """)
        self.assertEqual(names, ["alpha", "caf\u00e9"])

    def test_live_screen_serves_the_plan_as_utf8(self):
        rd = tempfile.mkdtemp()
        write(os.path.join(rd, "plan.md"), TEXT)
        plan = legacy(f"""
            import json, urllib.parse, urllib.request
            from duo.events import EventLog
            from duo.server import start_server
            url, stop = start_server(EventLog({os.path.join(rd, "events.jsonl")!r}), None, {rd!r})
            q = urllib.parse.urlparse(url)
            with urllib.request.urlopen(f"{{q.scheme}}://{{q.netloc}}/plan?{{q.query}}", timeout=10) as r:
                print(json.dumps(r.read().decode("utf-8")))
            stop()
        """)
        self.assertEqual(plan, TEXT)


if __name__ == "__main__":
    unittest.main()
