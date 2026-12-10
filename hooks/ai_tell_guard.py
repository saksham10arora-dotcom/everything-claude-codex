#!/usr/bin/env python3
"""PostToolUse (Write|Edit): flag classic AI-writing tells in anything you'll publish.

Run by ai_tell_guard.sh. Checks for the em dash and the phrases in ai_tells.txt (or the file in
ECX_AI_TELLS), only in folders listed in ECX_PUBLISH_DIRS (default: content, personal).
Warns, never blocks. One process, so it stays fast where starting processes is slow (Windows).
"""
import json
import os
import re
import sys

CURLY = "’"   # editors write ’; it matches a straight '


def tells(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as f:
            return [p.strip("\r\n").replace(CURLY, "'").lower() for p in f if p.strip("\r\n")]
    except OSError:
        return []


def main():
    data = json.loads(sys.stdin.buffer.read().decode("utf-8"))   # UTF-8, whatever the console uses
    f = (data.get("tool_input") or {}).get("file_path") or (data.get("tool_response") or {}).get("filePath") or ""
    if not f or not os.path.isfile(f):
        return
    path = f.replace("\\", "/")   # Windows paths use \; folders are matched with /
    dirs = (os.environ.get("ECX_PUBLISH_DIRS") or "content personal").split()
    if not any(f"/{d}/" in path for d in dirs):
        return
    name = os.path.basename(f)
    with open(f, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    msg = ""
    if "—" in text:
        msg = f"AI tell: em dash found in {name}. Rewrite those sentences before publishing."
    lc = text.replace(CURLY, "'").lower()
    here = os.path.dirname(os.path.abspath(__file__))
    found = []
    for p in tells(os.environ.get("ECX_AI_TELLS") or os.path.join(here, "ai_tells.txt")):
        # whole words/phrases only (like grep -w), so "delved" or "delivery" don't match "delve"
        if re.search(r"(?<!\w)" + re.escape(p) + r"(?!\w)", lc):
            found.append(p)
    if found:
        msg = (msg + " " if msg else "") + (f"AI tell: phrases found in {name}: {', '.join(found)}. "
                                           "Rewrite those sentences before publishing.")
    if msg:
        print(json.dumps({"systemMessage": msg}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
