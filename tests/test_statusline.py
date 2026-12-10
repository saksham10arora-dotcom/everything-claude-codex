"""statusline.sh: colour by default, none when NO_COLOR is set (https://no-color.org)."""

import json
import os
import subprocess
import tempfile
import unittest

from tests.git_bash import BASH

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "statusline", "statusline.sh")
ESC = "\x1b["


def run(no_color=None, custom_mail=False, percent=42, pipe_encoding=None):
    """Run the script on a 42% context sample, with one unread mail from Codex."""
    with tempfile.TemporaryDirectory() as home:
        sync = os.path.join(home, "custom-mail" if custom_mail else ".agent-sync")
        os.makedirs(sync)
        with open(os.path.join(sync, "mail.jsonl"), "w") as fh:
            if custom_mail:
                fh.write("invalid row\n")
            fh.write(json.dumps({"id": 1, "to": "claude"}) + "\n")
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


if __name__ == "__main__":
    unittest.main()
