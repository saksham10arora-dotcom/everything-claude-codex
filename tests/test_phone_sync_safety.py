"""sync.sh runs after every reply: it may push notes and nothing else, only to a private repo, and being offline is
not a conflict. Everything runs in a temporary home against a bare repo on disk."""
import os
import subprocess
import tempfile
import unittest

from tests.git_bash import BASH

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "phone-vault", "sync.sh").replace("\\", "/")
# sync.sh puts the system folders first on PATH, so the fakes are exported shell functions, which win over PATH.
FAKES = """
osascript() { echo "$*" >> "$HOME/notify.log"; }
gh() { echo "$FAKE_VISIBILITY"; }
export -f osascript gh
"""


class PhoneSync(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp()
        self.vault = os.path.join(self.home, "vault")
        self.remote = os.path.join(self.home, "remote.git")
        self.env = {k: v for k, v in os.environ.items() if not k.startswith(("GIT_", "ECX_"))}
        self.env.update(HOME=self.home, USERPROFILE=self.home, ECX_VAULT=self.vault, ECX_ALLOW_PUBLIC_VAULT="1",
                        FAKE_VISIBILITY="private")
        self.git("config", "--global", "user.name", "t", cwd=self.home)
        self.git("config", "--global", "user.email", "t@t", cwd=self.home)
        self.git("init", "-q", "--bare", self.remote, cwd=self.home)
        self.git("init", "-q", self.vault, cwd=self.home)
        self.git("checkout", "-q", "-B", "master")
        self.write(".remember/hot.md", "# hot\n")
        self.write("note.md", "one\n")
        self.write("app.py", "print(1)\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "first")
        self.git("remote", "add", "origin", self.remote)
        self.git("push", "-q", "origin", "master")

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.vault, env=self.env, check=True, capture_output=True,
                              text=True, encoding="utf-8").stdout

    def write(self, name, text):
        path = os.path.join(self.vault, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)

    def read(self, *path):
        try:
            with open(os.path.join(self.home, *path), encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            return ""

    def sync(self, fakes="", **env):
        return subprocess.run([BASH, "-c", FAKES + fakes + f"\nbash '{SCRIPT}'"], env={**self.env, **env},
                              capture_output=True, text=True, encoding="utf-8", timeout=120)

    def pushed(self):
        """{file: text} at the tip of the remote."""
        names = self.git("-c", "core.quotepath=off", "ls-tree", "-r", "--name-only", "master", cwd=self.remote).splitlines()
        return {n: self.git("show", f"master:{n}", cwd=self.remote) for n in names}

    def test_pushes_new_changed_and_deleted_notes(self):
        self.write("note.md", "two\n")
        self.write("विचार/नया नोट.md", "नमस्ते\n")
        self.sync()
        files = self.pushed()
        self.assertEqual(files["note.md"], "two\n")
        self.assertEqual(files["विचार/नया नोट.md"], "नमस्ते\n")
        self.assertEqual(files["context/hot.md"], "# hot\n")
        os.remove(os.path.join(self.vault, "note.md"))
        self.sync()
        self.assertNotIn("note.md", self.pushed())

    def test_files_you_staged_yourself_are_not_committed_or_pushed(self):
        self.write(".env", "TOKEN=abc\n")
        self.write("app.py", "print(2)\n")
        self.git("add", "-f", ".env", "app.py")
        self.write("note.md", "two\n")
        self.sync()
        files = self.pushed()
        self.assertEqual(files["note.md"], "two\n")
        self.assertNotIn(".env", files)
        self.assertEqual(files["app.py"], "print(1)\n")
        self.assertEqual(self.git("diff", "--cached", "--name-only").split(), [".env", "app.py"])   # still staged

    def test_offline_is_not_reported_as_a_conflict(self):
        self.git("remote", "set-url", "origin", os.path.join(self.home, "unplugged.git"))
        self.write("note.md", "two\n")
        self.sync()
        self.assertEqual(self.read("notify.log"), "")
        log = self.read(".vault-sync", "sync.log")
        self.assertNotIn("CONFLICT", log)
        self.assertIn("offline", log)
        self.git("remote", "set-url", "origin", self.remote)   # back online: the next reply pushes it
        self.sync()
        self.assertEqual(self.pushed()["note.md"], "two\n")

    def phone(self, name, text):
        clone = os.path.join(self.home, "phone")
        self.git("clone", "-q", "-b", "master", self.remote, clone, cwd=self.home)
        with open(os.path.join(clone, name), "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        self.git("add", "-A", cwd=clone)
        self.git("commit", "-q", "-m", "phone", cwd=clone)
        self.git("push", "-q", "origin", "master", cwd=clone)

    def test_takes_phone_notes_and_keeps_unfinished_work(self):
        self.phone("from-phone.md", "idea\n")
        self.write("app.py", "print('not committed yet')\n")
        self.write("note.md", "two\n")
        self.sync()
        self.assertEqual(self.read("vault", "from-phone.md"), "idea\n")
        self.assertEqual(self.read("vault", "app.py"), "print('not committed yet')\n")
        self.assertEqual(self.pushed()["note.md"], "two\n")

    def test_a_real_conflict_keeps_both_versions_and_says_so(self):
        self.phone("note.md", "from the phone\n")
        self.write("note.md", "from the laptop\n")
        self.sync()
        self.assertEqual(self.read("vault", "note.md"), "from the laptop\n")
        self.assertEqual(self.pushed()["note.md"], "from the phone\n")
        self.assertIn("CONFLICT", self.read(".vault-sync", "sync.log"))
        self.assertIn("conflict", self.read("notify.log"))

    def test_never_pushes_to_a_repo_that_is_not_private(self):
        # git reads and writes the bare repo, while sync.sh sees a github.com address, as in real life
        self.git("remote", "set-url", "origin", "https://github.com/ada/notes.git")
        self.git("config", f"url.{self.remote}.insteadOf", "https://github.com/ada/notes.git")
        self.write("note.md", "private thoughts\n")
        # insteadOf also changes what `git remote get-url` prints, so hand sync.sh the address it would see
        git = """
git() { if [ "$*" = "remote get-url --push --all origin" ]; then echo https://github.com/ada/notes.git; else command git "$@"; fi; }
export -f git
"""
        for visibility in ("public", "internal", "", "Private "):
            self.sync(git, ECX_ALLOW_PUBLIC_VAULT="0", FAKE_VISIBILITY=visibility)
            self.assertEqual(self.pushed()["note.md"], "one\n", visibility)
        self.sync(git, ECX_ALLOW_PUBLIC_VAULT="0", FAKE_VISIBILITY="private")
        self.assertEqual(self.pushed()["note.md"], "private thoughts\n", self.read(".vault-sync", "sync.log"))

    def test_memory_reaches_the_phone_without_rsync(self):
        # Git Bash on Windows has no rsync
        self.write(".remember/2026-12-25.md", "day\n")
        self.write(".remember/chat.jsonl", "raw chat\n")
        self.sync("rsync() { return 127; }\nexport -f rsync")
        files = self.pushed()
        self.assertEqual(files["context/remember/2026-12-25.md"], "day\n")
        self.assertNotIn("context/remember/chat.jsonl", files)
        os.remove(os.path.join(self.vault, ".remember", "2026-12-25.md"))
        self.sync("rsync() { return 127; }\nexport -f rsync")
        self.assertNotIn("context/remember/2026-12-25.md", self.pushed())


if __name__ == "__main__":
    unittest.main()
