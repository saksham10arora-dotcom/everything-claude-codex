#!/usr/bin/env python3
"""
PostCompact hook: reads compaction summary from stdin, updates hot.md automatically.
Fired by Claude Code after every /compact.
"""
import os
import json, sys, re
from datetime import datetime
from pathlib import Path

ECX_VAULT = os.path.expanduser(os.environ.get("ECX_VAULT", "~/vault"))   # your notes folder
ECX_DATA = os.path.expanduser(os.environ.get("ECX_DATA", "~/.ecx/index"))  # where indexes live

HOT = Path(ECX_VAULT) / ".remember" / "hot.md"
TMP = Path(ECX_VAULT) / ".remember" / "tmp" / "last-compaction.md"
TMP.parent.mkdir(parents=True, exist_ok=True)

# Claude Code sends UTF-8. Read bytes: Windows decodes a pipe as cp1252, and the cp1252 text then failed to
# write back for a summary with characters like "ō" or many emoji.
try:
    raw = sys.stdin.buffer.read().decode("utf-8", "replace").strip()
    d = json.loads(raw) if raw else {}
except Exception:
    d = {}

summary = d.get("compact_summary", "").strip()
ts = datetime.now().strftime("%Y-%m-%d %H:%M")

# Always save to last-compaction.md
TMP.write_text(f"# Compaction {ts}\n\n{summary}\n", encoding="utf-8")

if not summary:
    sys.exit(0)

# Truncate summary to keep hot.md lean
snippet = summary[:2500] + ("..." if len(summary) > 2500 else "")

# Build replacement block. It ends with an explicit marker, so a summary that has its own
# "---" line in it can't cut the block short and leave stray text behind.
END = "<!-- /last-session -->"
block = f"\n## LAST SESSION (auto-updated)\n_{ts}_\n\n{snippet}\n\n{END}\n---\n\n"

if not HOT.exists():
    sys.exit(0)
content = HOT.read_text(encoding="utf-8", errors="replace")

# Update timestamp line
# Replacements go through a function, so backslashes in a summary (a Windows path, a regex)
# are kept as text instead of being read as escapes by re.sub.
content = re.sub(r"# Updated: .*", lambda m: f"# Updated: {ts} (auto)", content, count=1)

# Replace the existing block (new marker first, then the older "---" ending), or insert it
if END in content:
    content = re.sub(r"\n## LAST SESSION \(auto-updated\).*?" + re.escape(END) + r"\n---\n\n",
                     lambda m: block, content, count=1, flags=re.DOTALL)
elif "## LAST SESSION (auto-updated)" in content:
    content = re.sub(r"\n## LAST SESSION \(auto-updated\).*?---\n\n", lambda m: block, content,
                     count=1, flags=re.DOTALL)
elif "\n## WHO" in content:
    content = content.replace("\n## WHO", block + "## WHO", 1)
else:
    content = content.rstrip("\n") + "\n" + block      # no WHO section: add it at the end

HOT.write_text(content, encoding="utf-8")
print(f"hot.md updated at {ts}")
