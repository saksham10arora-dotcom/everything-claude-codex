#!/usr/bin/env python3
"""Replay every Bash command in your own Claude Code transcripts through the guard.

Prints counts only, never the commands, so the output is safe to share. Past repo
state is unknown, so commands that discard work are scored as if the tree were clean.

    python3 bench/guard/history.py              # ~/.claude/projects
    python3 bench/guard/history.py --show ask   # print the commands that asked (yours only)
"""
import collections
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from incidents import load_guard  # noqa: E402


def commands(root):
    for path in glob.glob(os.path.join(root, "**", "*.jsonl"), recursive=True):
        with open(path, encoding="utf-8", errors="ignore") as f:
            for line in f:
                if '"Bash"' not in line:
                    continue
                try:
                    content = (json.loads(line).get("message") or {}).get("content")
                except ValueError:
                    continue
                for block in content if isinstance(content, list) else []:
                    if isinstance(block, dict) and block.get("type") == "tool_use" and block.get("name") == "Bash":
                        cmd = (block.get("input") or {}).get("command")
                        if cmd:
                            yield cmd


def main():
    show = sys.argv[sys.argv.index("--show") + 1] if "--show" in sys.argv else None
    root = os.path.join(os.environ.get("CLAUDE_CONFIG_DIR") or os.path.expanduser("~/.claude"), "projects")
    guard = load_guard()
    unique = list(dict.fromkeys(commands(root)))
    decisions = collections.Counter()
    reasons = collections.Counter()
    for cmd in unique:
        decision, reason = guard.decide(cmd, dirty=lambda: False)
        decisions[decision or "allow"] += 1
        if decision:
            reasons[reason.split(".")[0]] += 1
        if show and decision == show:
            print(cmd.replace("\n", " ")[:160])
    total = len(unique) or 1
    print(f"unique commands: {len(unique)}")
    for d in ("allow", "ask", "deny"):
        print(f"  {d:<5} {decisions[d]:>6}  ({100 * decisions[d] / total:.1f}%)")
    for reason, n in reasons.most_common():
        print(f"  {n:>6}  {reason}")


if __name__ == "__main__":
    main()
