#!/usr/bin/env python3
"""
PostCompact hook: reads compaction summary from stdin, updates hot.md automatically.
Fired by Claude Code after every /compact.
"""
import os
import json, shutil, sys, re
from datetime import datetime
from pathlib import Path

ECX_VAULT = os.path.expanduser(os.environ.get("ECX_VAULT", "~/vault"))   # your notes folder
ECX_DATA = os.path.expanduser(os.environ.get("ECX_DATA", "~/.ecx/index"))  # where indexes live

HOT = Path(ECX_VAULT) / ".remember" / "hot.md"
TMP = Path(ECX_VAULT) / ".remember" / "tmp" / "last-compaction.md"

# Claude Code sends UTF-8. Read bytes: Windows decodes a pipe as cp1252, and the cp1252 text then failed to
# write back for a summary with characters like "ō" or many emoji.
try:
    raw = sys.stdin.buffer.read().decode("utf-8", "replace").strip()
    d = json.loads(raw) if raw else {}
    summary = (d.get("compact_summary") or d.get("summary") or "").strip()   # Claude Code sends compact_summary
except Exception:
    summary = ""
if not summary or not Path(ECX_VAULT).is_dir():   # a renamed vault: don't start an empty one at the old path
    sys.exit(0)


def replace_file(path, text, errors="strict"):
    """Write a copy next to the file, then swap it in: a full disk or a crash half way leaves the old file whole."""
    path = Path(os.path.realpath(path))   # keep a linked file a link
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(tmp, "w", encoding="utf-8", errors=errors) as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        if path.exists():
            shutil.copymode(path, tmp)
        os.replace(tmp, path)
        return True
    except OSError as e:
        try:
            tmp.unlink()
        except OSError:
            pass
        print(f"{path.name} not updated: {e.strerror}")
        return False


ts = datetime.now().strftime("%Y-%m-%d %H:%M")

# Always save to last-compaction.md
replace_file(TMP, f"# Compaction {ts}\n\n{summary}\n")

# Truncate summary to keep hot.md lean
snippet = summary[:2500] + ("..." if len(summary) > 2500 else "")

# Build replacement block. It ends with an explicit marker, so a summary that has its own
# "---" line in it can't cut the block short and leave stray text behind.
END = "<!-- /last-session -->"
snippet = snippet.replace(END, "")   # a summary can quote hot.md, marker included
block = f"\n## LAST SESSION (auto-updated)\n_{ts}_\n\n{snippet}\n\n{END}\n---\n\n"

if not HOT.exists():
    sys.exit(0)
content = HOT.read_text(encoding="utf-8", errors="surrogateescape")   # keeps bytes that are not UTF-8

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

if replace_file(HOT, content, "surrogateescape"):
    print(f"hot.md updated at {ts}")
