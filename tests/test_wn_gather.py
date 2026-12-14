"""wn_gather reads .info.json and writes transcripts as UTF-8, even when the default encoding is not UTF-8."""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WATCH_NOTES = os.path.join(ROOT, "watch-notes")


def legacy(code):
    """Run code where open() doesn't default to UTF-8, and return the JSON it prints."""
    env = {
        **os.environ,
        "LC_ALL": "C",
        "LANG": "C",
        "PYTHONUTF8": "0",
        "PYTHONCOERCECLOCALE": "0",
        "PYTHONIOENCODING": "utf-8",
    }
    r = subprocess.run(
        [sys.executable, "-"],
        input=textwrap.dedent(code),
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
    )
    if r.returncode:
        raise AssertionError(r.stderr[-3000:])
    return json.loads(r.stdout)


class WnGatherUtf8Test(unittest.TestCase):
    def test_meta_reads_utf8_info_json(self):
        title = "Beyonc\u00e9 \u2014 live"
        uploader = "\u65e5\u672c\u8a9e\u30c1\u30e3\u30f3\u30cd\u30eb"
        with tempfile.TemporaryDirectory() as td:
            info_path = os.path.join(td, "v.info.json")
            with open(info_path, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "title": title,
                        "uploader": uploader,
                        "webpage_url": "https://example.com/watch?v=abc",
                        "id": "abc",
                        "duration": 42,
                    },
                    f,
                    ensure_ascii=False,
                )
            got = legacy(f"""
                import json, sys, types
                sys.path.insert(0, {WATCH_NOTES!r})
                sys.modules["wn_frames"] = types.ModuleType("wn_frames")
                import wn_gather
                print(json.dumps(wn_gather.meta({td!r}), ensure_ascii=False))
            """)
        self.assertEqual(got["title"], title)
        self.assertEqual(got["author"], uploader)

    def test_transcript_writes_utf8_captions(self):
        captions = ["\u266a Intro music \u266a", "Beyonc\u00e9 \u2014 \u65e5\u672c\u8a9e"]
        with tempfile.TemporaryDirectory() as td:
            out_path = os.path.join(td, "transcript.txt")
            lang = legacy(f"""
                import json, sys, types
                sys.path.insert(0, {WATCH_NOTES!r})
                sys.modules["wn_frames"] = types.ModuleType("wn_frames")

                mod = types.ModuleType("youtube_transcript_api")

                class Snippet:
                    def __init__(self, start, text):
                        self.start = start
                        self.text = text

                class Track:
                    language_code = "en"
                    def fetch(self):
                        return [Snippet(0, {captions[0]!r}), Snippet(35, {captions[1]!r})]

                class YouTubeTranscriptApi:
                    def list(self, vid):
                        return iter([Track()])

                mod.YouTubeTranscriptApi = YouTubeTranscriptApi
                sys.modules["youtube_transcript_api"] = mod

                import wn_gather
                print(json.dumps(wn_gather.transcript("abc", {out_path!r})))
            """)
            with open(out_path, encoding="utf-8") as f:
                content = f.read()
        self.assertEqual(lang, "en")
        for line in captions:
            self.assertIn(line, content)


if __name__ == "__main__":
    unittest.main()
