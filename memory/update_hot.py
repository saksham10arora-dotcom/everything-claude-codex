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

# A key pasted in the chat can be repeated in the summary, and phone sync pushes these notes. The guard's list is for
# commands and too eager for text ("token usage" would lose a word), so this one asks for the shape of a real key.
VALUE = r"(?!\$|<|\?|\*\*\*|process\.|os\.|env\.|getenv)"   # a variable or a placeholder is not the key itself
MIXED = r"(?=[^\s'\"`]*\d)(?=[^\s'\"`]*[A-Za-z])[^\s'\"`,;]{8,}"   # letters and digits, at least 8
KEYS = [(re.compile(p), r) for p, r in (
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(?:-----END [A-Z ]*-----|\Z)", "***"),
    (r"\b(?:gh[opusr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|glpat-[\w-]{16,}|(?:AKIA|ASIA)[A-Z0-9]{16}"
     r"|AIza[\w-]{30,}|ya29\.[\w-]{20,}|GOCSPX-[\w-]{20,}|xox[abeprs]-[\w-]{10,}|hf_[A-Za-z0-9]{20,}"
     r"|npm_[A-Za-z0-9]{30,}|gsk_[A-Za-z0-9]{20,}|[sr]k_(?:live|test)_\w{10,}|whsec_\w{16,}"
     r"|sk-(?=[\w-]{0,200}\d)[\w-]{16,}|SG\.[\w-]{16,}\.[\w-]{16,}|\d{8,10}:[\w-]{35}"
     r"|eyJ[\w-]{8,}\.[\w-]{8,}\.[\w-]*)", "***"),
    (r"(hooks\.slack\.com/services/|discord(?:app)?\.com/api/webhooks/)[\w/-]+", r"\1***"),
    (r"(://[^/\s:@'\"`]*:)[^/\s@'\"`]+@", r"\1***@"),                      # a password in an address
    (r"(://)[^/\s:@'\"`]{16,}@", r"\1***@"),                                # a token in an address
    (r"(?i)\b(bearer\s+)" + MIXED, r"\1***"),
    (r"(?i)\b(authorization['\"]?\s*:\s*['\"]?(?:basic|token)\s+)[^\s'\"`]+", r"\1***"),
    (r"(\bcurl\b[^\n]{0,300}?\s(?:-u|--user)[ =]?['\"]?[^\s:'\"]+:)[^\s'\"`]+", r"\1***"),
    (r"(\b(?:mysql|mysqldump|mysqladmin|mariadb)\b[^|;&\n]{0,300}?\s-p)[^\s'\"`]+", r"\1***"),
    # DB_PASSWORD=x, password: x
    (r"(?i)((?:password|passwd|passphrase)[*_`'\"]*\s*[=:][*\s]*)(?:\"[^\"\n]+\"|'[^'\n]+'|`[^`\s]+`|"
     + VALUE + r"[^\s'\"`,;]+)", r"\1***"),
    (r"(?i)(\bpassword\s+(?:is|was|to)\s+[`'\"]?)" + MIXED.replace("8,", "4,"), r"\1***"),
    # API_KEY=x, "secret": "x", token: x
    (r"(?i)((?:token|secret|(?:api|access|private|secret|auth)[ _-]?key)[*_`'\"]*\s*(?:=>?|:|\bis\b)[*\s]*[`'\"]?)"
     + VALUE + MIXED, r"\1***"),
)]
for pattern, replacement in KEYS:   # before anything is cut to size, so no half key is left
    summary = pattern.sub(replacement, summary)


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
