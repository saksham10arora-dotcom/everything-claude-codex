"""statusline.sh: colour by default, none when NO_COLOR is set (https://no-color.org)."""

import json
import os
import subprocess
import tempfile
import unittest

from tests.git_bash import BASH

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "statusline", "statusline.sh")
ESC = "\x1b["


def run(no_color=None, custom_mail=False, percent=42, pipe_encoding=None, mail=None, read_last=None):
    """Run the script on a context sample with configurable mail state."""
    with tempfile.TemporaryDirectory() as home:
        sync = os.path.join(home, "custom-mail" if custom_mail else ".agent-sync")
        os.makedirs(sync)
        if mail is not False:
            rows = [{"id": 1, "to": "claude"}] if mail is None else mail
            with open(os.path.join(sync, "mail.jsonl"), "w") as fh:
                if custom_mail:
                    fh.write("invalid row\n")
                for row in rows:
                    fh.write(json.dumps(row) + "\n")
        if read_last is not None:
            with open(os.path.join(sync, "mail-read-claude.json"), "w") as fh:
                json.dump({"last": read_last}, fh)
        env = {k: v for k, v in os.environ.items() if k not in {"NO_COLOR", "AGENT_SYNC_DIR"}}
        env["HOME"] = env["USERPROFILE"] = home
        if custom_mail:
            env["AGENT_SYNC_DIR"] = sync
        if no_color is not None:
            env["NO_COLOR"] = no_color
        if pipe_encoding:
            env["PYTHONIOENCODING"] = pipe_encoding
        result = subprocess.run(
            [BASH, SCRIPT],
            input=json.dumps({"context_window": {"used_percentage": percent}}) + "\n",
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
            check=True,
        )
    return result.stdout


class StatusLineColour(unittest.TestCase):
    def test_colours_the_bar_and_the_mail_count_by_default(self):
        out = run()
        self.assertIn("ctx [████░░░░░░] 42%", out)
        self.assertIn("✉ 1 from Codex", out)
        self.assertIn(ESC, out)

    def test_no_color_prints_the_same_text_without_escape_codes(self):
        out = run("1")
        self.assertNotIn(ESC, out)
        self.assertEqual(out, "ctx [████░░░░░░] 42%  ·  ✉ 1 from Codex")

    def test_an_empty_no_color_keeps_the_colours(self):
        self.assertIn(ESC, run(""))

    def test_reads_custom_mail_dir_and_skips_invalid_rows(self):
        self.assertIn("✉ 1 from Codex", run(custom_mail=True))

    def test_bar_survives_a_cp1252_pipe(self):
        # Windows gives a pipe the cp1252 encoding, which has no block characters.
        self.assertIn("ctx [████░░░░░░] 42%", run(pipe_encoding="cp1252"))

    def test_clamps_the_percent_and_bar_width(self):
        self.assertIn("ctx [██████████] 100%", run(percent=105))
        self.assertIn("ctx [░░░░░░░░░░] 0%", run(percent=-10))

    def test_80_percent_sample(self):
        self.assertIn("ctx [████████░░] 80%", run(percent=80))

    def test_hides_mail_when_no_file_or_no_unread(self):
        for mail in (False, []):
            out = run(no_color="1", mail=mail)
            self.assertEqual(out, "ctx [████░░░░░░] 42%")
            self.assertNotIn("✉", out)

    def test_ignores_mail_for_other_recipients(self):
        out = run(no_color="1", mail=[{"id": 1, "to": "codex"}, {"id": 2, "to": "claude"}])
        self.assertEqual(out, "ctx [████░░░░░░] 42%  ·  ✉ 1 from Codex")

    def test_ignores_already_read_mail(self):
        out = run(
            no_color="1",
            mail=[{"id": 1, "to": "claude"}, {"id": 2, "to": "claude"}, {"id": 3, "to": "claude"}],
            read_last=2,
        )
        self.assertEqual(out, "ctx [████░░░░░░] 42%  ·  ✉ 1 from Codex")

    def test_names_who_the_mail_is_from(self):
        cursor, codex = {"id": 1, "to": "claude", "from": "cursor"}, {"id": 2, "to": "claude", "from": "codex"}
        self.assertTrue(run(no_color="1", mail=[cursor]).endswith("✉ 1 from Cursor"))
        self.assertTrue(run(no_color="1", mail=[cursor, codex]).endswith("✉ 2 from other agents"))

    def test_odd_input_prints_nothing_or_zero_and_never_fails(self):
        zero = "ctx [░░░░░░░░░░] 0%"
        for data, want in (("", ""), ("not json", ""), ("[]", ""), ("null", ""), ("{}", zero),
                           ('{"context_window": null}', zero), ('{"context_window": {"used_percentage": null}}', zero),
                           ('{"context_window": {"used_percentage": NaN}}', ""), ('{"context_window": 5}', ""),
                           ('{"context_window": {"used_percentage": 1e999}}', ""),
                           ('{\n  "context_window": {\n    "used_percentage": "7.9"\n  }\n}\n', zero.replace("0%", "7%"))):
            with tempfile.TemporaryDirectory() as home:
                env = {k: v for k, v in os.environ.items() if k != "AGENT_SYNC_DIR"}
                env.update(HOME=home, USERPROFILE=home, NO_COLOR="1", COLUMNS="3")
                r = subprocess.run([BASH, SCRIPT], input=data, capture_output=True, text=True, encoding="utf-8", env=env)
            self.assertEqual((r.returncode, r.stdout, r.stderr), (0, want, ""), data)


if __name__ == "__main__":
    unittest.main()
