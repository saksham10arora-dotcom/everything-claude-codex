"""Tests for watch-notes/wn_transcript.py."""

from __future__ import annotations

import pathlib
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "watch-notes"))

import wn_transcript  # noqa: E402

FIXTURE_VTT = ROOT / "tests" / "fixtures" / "sample.vtt"


class WnTranscriptTests(unittest.TestCase):
    def test_parse_vtt_dedups_rolling_captions_and_chunks(self) -> None:
        out = wn_transcript.parse_vtt(str(FIXTURE_VTT), chunk_seconds=30)
        self.assertEqual(
            out,
            "[00:01]\nhello world this is a test\n[00:35]\nof chunking captions",
        )

    def test_find_and_parse_returns_empty_when_no_vtt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(wn_transcript.find_and_parse(tmp), "")

    def test_find_and_parse_prefers_manual_over_orig_vtt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            d = pathlib.Path(tmp)
            (d / "video.en-orig.vtt").write_text(
                "WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nauto caption\n",
                encoding="utf-8",
            )
            (d / "video.en.vtt").write_text(
                "WEBVTT\n\n00:00:01.000 --> 00:00:02.000\nmanual caption\n",
                encoding="utf-8",
            )
            self.assertEqual(
                wn_transcript.find_and_parse(str(d)),
                "[00:01]\nmanual caption",
            )


if __name__ == "__main__":
    unittest.main()
