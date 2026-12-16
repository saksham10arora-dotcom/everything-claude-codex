"""ecx_setup.py --phone and --search: the vault repo is prepared (git init, first commit, a PRIVATE
GitHub repo) before install, with fake gh / qmd / npm on a PATH of their own. Nothing is pushed."""
import json
import os
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fake_tools import SKIP_WINDOWS, FakeTools  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SETUP = os.path.join(ROOT, "scripts", "ecx_setup.py")


@SKIP_WINDOWS
class PhoneSetup(unittest.TestCase):
    def setUp(self):
        self.home = os.path.realpath(tempfile.mkdtemp())
        self.vault = os.path.join(self.home, "My Notes")
        self.fake = FakeTools(self.home)
        self.env = self.fake.env({**os.environ, "HOME": self.home, "USERPROFILE": self.home,
                                  "PYTHONIOENCODING": "utf-8"})

    def call(self, *args):
        r = subprocess.run([sys.executable, SETUP, *args], env=self.env, capture_output=True, text=True,
                           encoding="utf-8", timeout=300)
        return r

    def run_setup(self, mode="new", *extra):
        r = self.call("run", "--vault", self.vault, "--mode", mode, "--phone", *extra)
        self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr[-3000:])
        events = [json.loads(line) for line in r.stdout.splitlines()]
        self.assertEqual(events[-1]["status"], "done", events[-1])
        return events, [e for e in events if e["step"] == "phone"]

    def git(self, *args):
        return subprocess.run(["git", "-C", self.vault, *args], env=self.env, capture_output=True, text=True).stdout

    def phone_installed(self):
        with open(os.path.join(self.vault, ".claude", "settings.json")) as f:
            return "phone-vault/sync.sh" in f.read()

    def test_a_new_vault_becomes_a_repo_and_gets_a_private_github_repo(self):
        self.env.update({"FAKE_GH_AUTH": "1", "FAKE_GH_TAKEN": "My-Notes-vault"})
        _events, phone = self.run_setup()
        self.assertEqual(phone[-1]["status"], "done", phone)
        self.assertIn("My-Notes-vault-2", phone[-1]["message"])
        self.assertEqual([e["substep"] for e in phone[1:]], ["git_init", "gitignore", "commit", "login", "create_repo"])
        self.assertEqual(self.git("symbolic-ref", "--short", "HEAD").strip(), "master")
        self.assertIn(".github/workflows/inbox-automerge.yml", self.git("ls-files"))
        create = [c for c in self.fake.calls("gh") if c[1:3] == ["repo", "create"]]
        self.assertEqual(create, [["gh", "repo", "create", "My-Notes-vault-2", "--private", "--source", self.vault,
                                   "--push"]])
        self.assertIn("My-Notes-vault-2", self.git("remote", "get-url", "origin"))
        self.assertTrue(self.phone_installed())

    def test_the_first_commit_respects_the_gitignore(self):
        os.makedirs(os.path.join(self.vault, ".obsidian"))
        for name in ("note.md", ".env", ".DS_Store", "settings.json.ecx-bak", ".obsidian/workspace.json",
                     ".obsidian/app.json"):
            with open(os.path.join(self.vault, name), "w") as f:
                f.write("x\n")
        with open(os.path.join(self.vault, ".gitignore"), "w") as f:
            f.write("private/\n")
        self.env["FAKE_GH_AUTH"] = "1"
        self.run_setup("open")
        files = self.git("ls-files").split()
        self.assertIn("note.md", files)
        self.assertIn(".obsidian/app.json", files)
        for name in (".env", ".DS_Store", "settings.json.ecx-bak", ".obsidian/workspace.json"):
            self.assertNotIn(name, files)
        with open(os.path.join(self.vault, ".gitignore")) as f:
            self.assertTrue(f.read().startswith("private/\n"))

    def test_needs_login_skips_phone_and_installs_the_rest(self):
        events, phone = self.run_setup()
        self.assertEqual(phone[-1], {"step": "phone", "status": "needs_login",
                                     "message": "Sign in to GitHub: run gh auth login", "substep": "login"})
        self.assertFalse(any(c[1:3] == ["repo", "create"] for c in self.fake.calls("gh")))
        self.assertFalse(self.phone_installed())
        self.assertTrue(os.path.exists(os.path.join(self.vault, "AGENTS.md")))
        self.assertEqual(events[-1]["message"], "ECX is set up.")

    def test_a_stale_token_on_another_account_does_not_block_phone(self):
        self.env["FAKE_GH_STALE_OTHER"] = "1"   # plain gh auth status fails, the active account is fine
        _events, phone = self.run_setup()
        self.assertEqual(phone[-1]["status"], "done", phone)
        auth = [c for c in self.fake.calls("gh") if c[1:3] == ["auth", "status"]]
        self.assertEqual(auth, [["gh", "auth", "status", "--active"]])
        self.assertTrue(self.phone_installed())

    def test_gh_without_the_active_flag_falls_back_to_plain_status(self):
        self.env.update({"FAKE_GH_OLD": "1", "FAKE_GH_AUTH": "1"})
        _events, phone = self.run_setup()
        self.assertEqual(phone[-1]["status"], "done", phone)
        auth = [c for c in self.fake.calls("gh") if c[1:3] == ["auth", "status"]]
        self.assertEqual(auth, [["gh", "auth", "status", "--active"], ["gh", "auth", "status"]])

    def test_without_gh_phone_is_skipped(self):
        self.fake.remove("gh")
        _events, phone = self.run_setup()
        self.assertEqual(phone[-1]["status"], "needs_gh")
        self.assertFalse(self.phone_installed())

    def existing_repo(self, url):
        os.makedirs(self.vault)
        subprocess.run(["git", "init", "-q", "-b", "master", self.vault], env=self.env, check=True)
        subprocess.run(["git", "-C", self.vault, "commit", "-q", "--allow-empty", "-m", "mine"], env=self.env,
                       check=True)
        subprocess.run(["git", "-C", self.vault, "remote", "add", "origin", url], env=self.env, check=True)

    def test_a_public_remote_is_refused(self):
        self.existing_repo("https://user:secret@github.com/someone/notes.git")
        self.env["FAKE_GH_AUTH"] = "1"
        _events, phone = self.run_setup("open")
        self.assertEqual(phone[-1]["status"], "public_remote")
        self.assertNotIn("secret", json.dumps(phone))
        self.assertFalse(any(c[1:3] == ["repo", "create"] for c in self.fake.calls("gh")))
        self.assertFalse(self.phone_installed())
        self.assertEqual(self.git("log", "--format=%s").split(), ["mine"])   # nothing committed for you

    def test_a_private_remote_is_used_as_it_is(self):
        self.existing_repo("https://github.com/someone/notes.git")
        self.env.update({"FAKE_GH_AUTH": "1", "FAKE_GH_PRIVATE": "1"})
        _events, phone = self.run_setup("open")
        self.assertEqual((phone[-1]["status"], phone[-1]["substep"]), ("done", "verify_private"))
        self.assertIn(["gh", "repo", "view", "--json", "isPrivate"], self.fake.calls("gh"))
        self.assertFalse(any(c[1:3] == ["repo", "create"] for c in self.fake.calls("gh")))
        self.assertTrue(self.phone_installed())

    def test_plan_describes_phone_and_search_and_does_nothing(self):
        r = self.call("plan", "--vault", self.vault, "--mode", "new", "--phone", "--search", "smart")
        out = json.loads(r.stdout)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["search"], "smart")
        text = " ".join(out["phone"])
        for words in ("git init -b master", "PRIVATE GitHub repo My-Notes-vault", "gh auth status"):
            self.assertIn(words, text)
        changes = " ".join(out["changes"])
        self.assertIn("would add the vault to qmd", changes)
        self.assertIn("qmd embed", changes)
        self.assertIn("inbox-automerge", changes)
        self.assertEqual(self.fake.calls(), [])
        self.assertFalse(os.path.exists(self.vault))

    def test_search_is_passed_to_install(self):
        r = self.call("run", "--vault", self.vault, "--mode", "new", "--search", "keyword")
        self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr[-3000:])
        steps = {json.loads(line)["step"] for line in r.stdout.splitlines()}
        self.assertIn("search", steps)
        with open(os.path.join(self.vault, ".mcp.json")) as f:
            self.assertEqual(json.load(f)["mcpServers"]["qmd"], {"command": "qmd", "args": ["mcp"]})
        self.assertEqual(self.fake.calls("gh"), [])          # no --phone: GitHub is never asked


if __name__ == "__main__":
    unittest.main()
