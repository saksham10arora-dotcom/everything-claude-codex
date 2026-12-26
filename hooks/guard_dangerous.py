#!/usr/bin/env python3
"""PreToolUse (Bash): block catastrophic shell commands, ask before risky ones.

Reads the command from stdin JSON (tool_input.command). Many guards online read
an environment variable that Claude Code never sets, so they silently allow
everything; this one is tested against the real hook payload.
"""
import json
import os
import posixpath
import re
import subprocess
import sys
import time

# Matches the short (-rf) and long (--recursive, --force) spellings of rm's options.
RM_OPTS = r"\brm\s+(-\S+\s+)*(-[a-zA-Z]*[rRf][a-zA-Z]*|--recursive|--force)\s+(-\S+\s+)*"
BLOCK = [
    (RM_OPTS + r"['\"]?(/|~/?|\$\{?HOME\}?/?|/\*|~/\*|\$\{?HOME\}?/\*)['\"]?(\s|$)",
     "deletes your whole disk or home folder"),
    (r"\bfind\s+(-\S+\s+)*(/|~|~/|\$HOME|\$HOME/|/\*|~/\*)(?![^\n;&|]*\s-i?(name|path|regex)\b)(\s+.*)?\s+['\"]?-delete\b",
     "deletes your whole disk or home folder"),
    (r"(?<![\w./-])mkfs(\.\w+)?\b(?![*-])", "formats a disk"),
    (r"\bdd\b.*\bof=/dev/(r?disk|sd|nvme)", "overwrites a raw disk"),
    (r"\bdiskutil\s+(quiet\s+)?(eraseDisk|eraseVolume|partitionDisk|zeroDisk|secureErase|reformat|randomDisk"
     r"|apfs\s+(deleteContainer|deleteVolumeGroup|deleteVolume|eraseVolume))\b",
     "erases a disk"),
    (r":\(\)\s*\{\s*:\s*\|\s*:\s*&\s*\}\s*;\s*:", "is a fork bomb"),
    (r"\bchmod\s+(-R\s+)?777\s+(/|~|\$HOME)(\s|$)", "opens your whole system to everyone"),
]
ASK = [
    (r"\brm\s+-[a-zA-Z]*[rR][a-zA-Z]*f|\brm\s+-[a-zA-Z]*f[a-zA-Z]*[rR]"
     r"|\brm\s+(\S+\s+)*--recursive\b(\s+\S+)*\s+(-[a-zA-Z]*f|--force)\b"
     r"|\brm\s+(\S+\s+)*(-[a-zA-Z]*f|--force)\b(\s+\S+)*\s+(--recursive|-[a-zA-Z]*[rR])\b", "deletes files recursively"),
    (r"\b(curl|wget)\b[^|;&\n]*\|\s*(sudo\s+(-\S+\s+)*)?(\S*/)?(sh|bash|zsh)\b",
     "pipes a download straight into a shell"),
    (r"(?<![\w./-])sudo(?![\w./-])", "runs as root"),
    (r"\bDROP\s+(TABLE|DATABASE|SCHEMA)\b|\bdropDatabase\(|\bTRUNCATE\s+TABLE\b", "deletes database data"),
    (r"\bchmod\s+(-R\s+)?777\b", "makes files writable by everyone"),
    (r"\brm[ \t]+(-[^\s;&|]+[ \t]+)*-[a-zA-Z]*f[a-zA-Z]*[ \t]+([^\s;&|]+[ \t]+)*['\"]?(~|\$\{?HOME\}?)/",
     "deletes files in your home folder"),
    (r"\b(rmdir|rd)\s+/s\b|\bRemove-Item\b[^;\n]*-Recurse\b", "deletes a folder and everything in it"),
    (r"\brsync\b(?![^;&|\n'\"]*\s(--dry-run|-[a-zA-Z]*n[a-zA-Z]*)\b)[^;&|\n]*\s--del(ete)?", "deletes files at the destination that are not in the source"),
    (r"\bgit\s+stash\s+(drop|clear)\b", "deletes stashed work"),
    (r"\brmtree\(\s*(os\.path\.expanduser\(\s*)?['\"](/|~/?)['\"]|\brmtree\(\s*(pathlib\.)?Path\.home\(\)\s*\)",
     "deletes your whole disk or home folder"),
    (r"\bgit\s+worktree\s+remove\b[^;&|\n]*\s(-f|--force)\b", "removes a worktree even with unsaved changes"),
]

# Commands that wipe data outside the repo: cloud resources, databases, volumes.
# Checked one statement at a time, so a dry run of one does not hide another.
# OPTS: options can come before the verb, as in "kubectl -n prod delete" or "terraform -chdir=infra destroy".
OPTS = r"(\s+-\S+(\s+[^-\s]\S*)?)*\s+"
INFRA = [
    (rf"\bterraform{OPTS}(destroy\b|apply\b.*\s-destroy\b)|\bpulumi{OPTS}destroy\b", "destroys cloud infrastructure"),
    (rf"\bkubectl{OPTS}delete\b|\bhelm{OPTS}(uninstall|delete)\b", "deletes Kubernetes resources"),
    (r"\baws\b.*\bs3\s+rm\b.*--recursive|\baws\b.*\bs3\s+rb\b|\baws\b.*\bs3\s+sync\b.*\s--delete\b"
     r"|\baws\b.*\b(terminate-instances|delete-[a-z-]+)\b|\b(gcloud|az)\b.*\bdelete\b"
     r"|\bgsutil\b.*\s(rm|rb)\b|\bgcloud\s+storage\s+rm\b|\bheroku\s+\S*:destroy\b|\b(fly|flyctl)\b.*\sdestroy\b",
     "deletes cloud resources"),
    (r"\bgh\s+repo\s+delete\b", "deletes a GitHub repository"),
    (rf"\bprisma\s+migrate\s+reset\b|--force-reset\b|\balembic{OPTS}downgrade\s+base\b|\bsupabase\s+db\s+reset\b"
     r"|\b(rails|rake)\s+db:(drop|reset)\b|\bdropdb\b|\bredis-cli\b.*\bflush(all|db)\b", "wipes a database"),
    (r"(?-i:\bTRUNCATE)\s+[\w.\"`]+\s*(;|'|\"|$|CASCADE\b)", "deletes every row of a table"),
    (r"\bDELETE\s+FROM\s+[\w.\"`]+\s*(;|'|\"|$)", "deletes every row of a table"),
    (rf"\bdocker{OPTS}(volume\s+(rm|prune)|system\s+prune)\b"
     r"|\bdocker(\s+|-)compose\b.*\sdown\b.*\s(-v|--volumes)\b", "deletes Docker volumes and their data"),
]
DRY_RUN = r"\s--dry-?run\b"
# -n is a dry run for git push only. For kubectl and helm it is the namespace, for az a name, for redis-cli a database.
PUSH_DRY_RUN = r"\s(--dry-run|-n)\b"

# Commands that throw away uncommitted work. They only lose something when the
# tree has changes, so these ask only then (or when the tree can't be checked).
DISCARD = [
    r"\bgit\s+reset\b.*\s--hard\b",
    r"\bgit\s+checkout\s+(-f\b|--force\b|(\S+\s+)?--\s|(\S+\s+)?\.(\s|$)|(?!-)\S*\.[A-Za-z]{1,5}(\s|$))",
    r"\bgit\s+switch\b.*\s(-f|--force|--discard-changes)\b",
]


# Reading the command the way a shell does, just enough to tell what runs from what is only text: a commit message
# that says "sudo", a grep for it or a note about it is not a sudo command, while "rm" -rf, r\m -rf and
# bash -c 'rm -rf x' all are rm. Anything this can't read (a quote left open) is checked as one plain text.
class _Stmt:
    """One simple command: its words without quotes, where it stands in the text, and the scripts inside it."""

    def __init__(self, start):
        self.start = self.end = start
        self.words, self.sep = [], ""
        self.nested = []   # (start, end, statements) for each $(...), `...` and <(...)
        self.here = []     # (start, end, body, nested) for each here document


class _Reader:
    SPECIAL = re.compile(r"[\s;&|()<>'\"`$\\#]")
    HEREDOC = re.compile(r"<<(-?)[ \t]*(?:'([^'\n]+)'|\"([^\"\n]+)\"|\\?([\w.-]+))")

    def __init__(self, text):
        self.text, self.pos, self.comments = text, 0, []

    def _nested(self, opening, closer, into):
        """The script after `opening` (such as "$(") up to its closer. Returns what stands for it in the word."""
        start = self.pos + len(opening)
        self.pos = start
        into.append((start, None, None))
        slot = len(into) - 1
        stmts = self.statements(closer)
        into[slot] = (start, self.pos - 1, stmts)
        return opening.rstrip("(`") + "()"

    def _quoted(self, end, into):
        """Text in double quotes (end is None) or a here document up to `end`: only $(...) and `...` run in it."""
        out, text = [], self.text
        stops = re.compile(r'[\\"$`]' if end is None else r"[\\$`]")
        while True:
            m = stops.search(text, self.pos, len(text) if end is None else end)
            if not m:
                if end is None:
                    raise ValueError("quote left open")
                out.append(text[self.pos:end])
                self.pos = end
                return "".join(out)
            out.append(text[self.pos:m.start()])
            self.pos = m.start()
            c = m.group()
            if c == '"':
                self.pos += 1
                return "".join(out)
            if c == "\\":
                out.append("" if text[self.pos + 1:self.pos + 2] == "\n" else text[self.pos + 1:self.pos + 2])
                self.pos += 2
            elif c == "`":
                out.append(self._nested("`", "`", into))
            elif text.startswith("$(", self.pos):
                out.append(self._nested("$(", ")", into))
            else:
                out.append(c)
                self.pos += 1

    def statements(self, closer=None):
        text, done, depth, waiting = self.text, [], 0, []
        st, word = _Stmt(self.pos), None

        def end_word():
            nonlocal word
            if word is not None:
                st.words.append(word)
                word = None

        def end_stmt(sep, end):
            nonlocal st
            end_word()
            st.end, st.sep = end, sep
            if closer == ")" and st.words[:1] == ["case"]:
                raise ValueError("the ) of a case pattern looks like the end of $(...)")
            if st.words or st.nested:
                done.append(st)
            st = _Stmt(self.pos)

        while True:
            m = self.SPECIAL.search(text, self.pos)
            at = m.start() if m else len(text)
            if at > self.pos:
                word = (word or "") + text[self.pos:at]
                self.pos = at
            if not m:
                if closer:
                    raise ValueError("no closing " + closer)
                end_stmt("", at)
                return done
            c, two = m.group(), text[at:at + 2]
            if c == closer and not (c == ")" and depth):
                self.pos += 1
                end_stmt("", at)
                return done
            if c == "\\":
                if re.match(r"\\\r?\n", text[at:at + 3]):   # the command goes on on the next line
                    self.pos = text.index("\n", at) + 1
                else:
                    word = (word or "") + text[at + 1:at + 2]
                    self.pos += 2
            elif c == "'":
                end = text.find("'", at + 1)
                if end < 0:
                    raise ValueError("quote left open")
                word, self.pos = (word or "") + text[at + 1:end], end + 1
            elif c == '"':
                self.pos += 1
                word = (word or "") + self._quoted(None, st.nested)
            elif two == "$'":
                raw = re.compile(r"\$'((?:\\.|[^'\\])*)'", re.S).match(text, at)
                if not raw:
                    raise ValueError("quote left open")
                word = (word or "") + raw.group(1).encode("ascii", "backslashreplace").decode("unicode_escape", "replace")
                self.pos = raw.end()
            elif two in ("$(", "<(", ">("):
                word = (word or "") + self._nested(two, ")", st.nested)
            elif c == "$":
                ifs = re.compile(r"\$(IFS\b|\{IFS[^}]*\})").match(text, at)
                if ifs:
                    end_word()
                    self.pos = ifs.end()
                else:
                    brace = re.compile(r"\$(\{[^{}\s'\"]*\})?").match(text, at)
                    word, self.pos = (word or "") + brace.group(), brace.end()
            elif c == "`":
                word = (word or "") + self._nested("`", "`", st.nested)
            elif c == "#" and word is None:
                end = text.find("\n", at)
                self.pos = len(text) if end < 0 else end
                self.comments.append((at, self.pos))
            elif c == "#":
                word, self.pos = word + c, at + 1
            elif c == "\n":
                self.pos += 1
                end_stmt("\n", at)
                for owner, dash, quoted, delim in waiting:
                    body = self.pos
                    close = re.compile((r"^\t*" if dash else "^") + re.escape(delim) + r"[ \t\r]*$", re.M).search(text, body)
                    if not close and closer:
                        raise ValueError("here document left open")
                    end, inner = close.start() if close else len(text), []
                    if not quoted:
                        self._quoted(end, inner)
                    owner.here.append((body, end, text[body:end], inner))
                    self.pos = min(close.end() + 1 if close else end, len(text))
                st.start, waiting = self.pos, []
            elif c.isspace():
                end_word()
                self.pos += 1
            elif c == "(" or c == ")":
                depth = max(0, depth + (1 if c == "(" else -1))
                self.pos += 1
                end_stmt(c, at)
            elif c == ";" or c == "|" or (c == "&" and two not in ("&>",)):
                sep = two if two in ("&&", "||", "|&", ";;") else c
                self.pos += len(sep)
                end_stmt("|" if sep == "|&" else sep, at)
            else:   # a redirect, or a here document
                here = self.HEREDOC.match(text, at) if not text.startswith("<<<", at) else None
                end_word()
                if here:
                    dash, one, dbl, bare = here.groups()
                    quoted = one or dbl or "\\" in here.group()
                    waiting.append((st, dash, bool(quoted), one or dbl or bare))
                    self.pos = here.end()
                else:
                    op = re.compile(r"&?[<>]+[&|]?").match(text, at).group()
                    st.words.append(">" if ">" in op else "<")
                    self.pos += len(op)


SHELLS = {"sh", "bash", "zsh", "dash", "ksh", "fish", "csh", "tcsh", "ash", "pwsh"}
WORDS_BEFORE = {"if", "then", "else", "elif", "do", "while", "until", "!", "{", "time", "coproc"}
# Commands that start another one, and their options that take a value.
STARTERS = {"sudo": "-u -g -h -p -C -r -t -U -D", "doas": "-u -C", "env": "-u -C -S", "command": "", "builtin": "", "exec": "-a",
            "nohup": "", "nice": "-n", "xargs": "-I -n -P -L -s -E -d -a -J -R", "timeout": "-s -k", "gtimeout": "-s -k",
            "caffeinate": "-t -w", "stdbuf": "-i -o -e", "busybox": "", "setsid": "", "ionice": "-c -n"}
# Their words are only text or file names to read, whatever they say.
TEXT_ONLY = {"grep", "egrep", "fgrep", "zgrep", "rg", "ag", "ack", "man", "which", "whereis", "type", "whatis", "apropos",
             "ls", "cat", "head", "tail", "less", "more", "wc", "stat", "file", "diff", "jq"}
GIT_TEXT = {"commit", "tag", "log", "grep", "show", "notes", "blame", "diff", "status", "add", "shortlog"}
GIT_VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace", "--exec-path"}
# With one of these around, text that echo or a here document writes may be run, so it is checked as commands.
RUNS_TEXT = SHELLS | {"eval", "source", ".", "ssh", "su", "at", "crontab", "psql", "mysql", "mariadb", "sqlite3", "redis-cli",
                      "mongosh", "mongo", "perl", "ruby", "node", "deno", "bun", "osascript", "php", "parallel", "xargs",
                      "awk", "gawk"}
MAY_RUN_FILES = {"chmod", "make", "just", "npm", "npx", "pnpm", "yarn", "docker", "docker-compose", "kubectl", "expect", "launchctl"}
# Text written to one of these stays text. Anything else (a script, ~/.zshrc, a Makefile) may be run later.
NOTES = re.compile(r"(.*\.(md|mdx|txt|rst|adoc|org|tex|html?|csv|log|ya?ml)|/dev/(null|stdout|stderr|tty)|\d|-)", re.I | re.S)
# Options that name a program to start, which would make "only text" wrong.
STARTS_A_PROGRAM = re.compile(r"--(pre|pager|open-files-in-pager|hostname-bin|browser|ext-diff)\b|-O|\+")
RAW_DISK = re.compile(r"/dev/(r?disk\d|[shv]d[a-z]|xvd[a-z]|nvme\d|mmcblk\d|mapper/)")
FIND_FILTERS = re.compile(r"-(i?name|i?path|i?wholename|i?regex|newer\w*|size|empty|user|group|perm|[amc](time|min))$")
WORLD_WRITABLE = re.compile(r"0?777|(a|ugo)?[+=]rwx")
ASSIGNMENT = re.compile(r"([A-Za-z_]\w*)=(.*)", re.S)


def _base(word):
    return word.rsplit("/", 1)[-1].lower()


def _command(words):
    """(commands that only start another one, the words of the command they start)."""
    i, before = 0, []
    while i < len(words):
        w = _base(words[i])
        if w in WORDS_BEFORE or ASSIGNMENT.match(words[i]):
            i += 1
        elif w in STARTERS and not (w == "command" and words[i + 1:i + 2] in (["-v"], ["-V"])):
            before.append(w)
            i += 1
            while i < len(words) and (words[i].startswith("-") or (w == "env" and ASSIGNMENT.match(words[i]))):
                i += 2 if words[i] in STARTERS[w].split() else 1
            if w.endswith("timeout"):
                i += 1
        else:
            break
    words = words[i:]
    if words and _base(words[0]) == "git":   # git -C dir -c a=b push  ->  git push
        i = 1
        while i < len(words) and words[i].startswith("-"):
            i += 2 if words[i] in GIT_VALUE_OPTIONS else 1
        words = ["git"] + words[i:]
    return before, words


def _writes(words):
    """The files this command writes its output to."""
    out = [words[i + 1] for i, w in enumerate(words[:-1]) if w == ">"]
    return out + [w for w in words[1:] if not w.startswith("-") and w != ">"] if words and _base(words[0]) == "tee" else out


def _runs_text(words, files):
    """Could this command run text that another one wrote? files: that text goes into a file or a pipe."""
    if not words:
        return False
    name = _base(words[0])
    if name.startswith("python"):
        return "-m" not in words[1:2]
    if name in RUNS_TEXT or words[0].startswith("$"):
        return True
    return files and (not all(NOTES.fullmatch(t) for t in _writes(words)) or name in MAY_RUN_FILES or words[0].startswith(("./", "../")) or name.endswith(".sh"))


def _all(stmts):
    for st in stmts:
        yield st
        for _, _, inner in st.nested:
            yield from _all(inner)
        for _, _, _, nested in st.here:
            for _, _, inner in nested:
                yield from _all(inner)


def _expand(words, env):
    out = []
    for w in words:
        new = re.sub(r"\$(?:\{(\w+)\}|(\w+))", lambda m: env.get(m.group(1) or m.group(2), m.group()), w) if "$" in w else w
        out += new.split() if new != w and w.startswith("$") else [new]
    braces = re.fullmatch(r"\{([^{}]*,[^{}]*)\}", out[0]) if out else None
    return braces.group(1).split(",") + out[1:] if braces else out


def _read(cmd, depth=0):
    """(the text that may run, its statements as (before, words, statement, the ones it is piped from, only text?))."""
    reader = _Reader(cmd)
    top = reader.statements()
    every = list(_all(top))
    cut = list(reader.comments)
    env, found, extra, runs, scopes = {}, [], [], {}, []

    def drop(start, end, nested):
        for a, b, _ in nested:
            cut.append((start, a))
            start = b
        cut.append((start, end))

    def walk(stmts, scope):
        piped = []
        for st in stmts:
            words = _expand(st.words, env)
            for w in words:
                m = ASSIGNMENT.match(w)
                if not m:
                    if w == "export":
                        continue
                    break
                if m.group(1) not in ("HOME", "PATH"):
                    env[m.group(1)] = m.group(2)
            plain = bool(words) and not ASSIGNMENT.match(words[0]) and words[1:2] != ["-c"]   # no PAGER=..., no git -c
            before, words = _command(words)
            name = _base(words[0]) if words else ""
            files = ">" in words or st.sep == "|"
            if id(scope) not in runs:
                others = [_command(o.words)[1] for o in scope]
                runs[id(scope)] = [any(_runs_text(o, to_file) for o in others) for to_file in (False, True)]
            run = runs[id(scope)][files]
            text_only = name in TEXT_ONLY or (name == "git" and words[1:2] and words[1] in GIT_TEXT) \
                or (name == "gh" and words[1:2] and words[1] in ("pr", "issue", "release")) \
                or (name == "sed" and not any(re.search(r"/\w*e\w*(;|$)|(^|[\d;{}$/])\s*e(\s|$)", w, re.M) for w in words[1:])) \
                or (name == "command" and words[1:2] in (["-v"], ["-V"]))
            text_only = text_only and plain and not any(STARTS_A_PROGRAM.match(w) for w in words[1:]) \
                and not (name == "man" and any(re.match("-[PH]", w) for w in words))
            prints = name in ("echo", "printf")
            only_text = text_only or (prints and not run)
            found.append((before, words, st, list(piped), only_text))
            piped = piped + [words] if st.sep == "|" else []
            if only_text:
                drop(st.start, st.end, st.nested)
            for a, b, body, nested in st.here:
                if name in ("git", "gh") or (name in ("cat", "tee") and not run):
                    drop(a, b, nested)
                elif name in SHELLS or name in ("cat", "tee", "ssh"):
                    extra.append(body)
            # Text that this command runs as a script of its own.
            if name in SHELLS:
                c = next((i for i, w in enumerate(words) if re.match(r"-\w*c$", w)), None)
                extra.extend(words[c + 1:c + 2] if c else [])
            elif name == "eval" or (prints and not only_text):
                extra.append(" ".join(words[1:]))
            elif name == "ssh":
                extra.append(" ".join(words[2:]))
            elif name == "alias":
                extra.extend(w.split("=", 1)[1] for w in words[1:] if "=" in w)
            for _, _, inner in st.nested:
                if only_text:
                    scopes.append(list(_all(inner)))   # kept, so its id() stays its own
                walk(inner, scopes[-1] if only_text else scope)
            for _, _, _, nested in st.here:
                for _, _, inner in nested:
                    walk(inner, scope)

    walk(top, every)
    live, at = [], 0
    for a, b in sorted(cut):
        if a > at:
            live.append(cmd[at:a])
        at = max(at, b)
    live.append(cmd[at:])
    text = [" ".join(live)]
    for script in extra if depth < 5 else []:
        try:
            more, stmts = _read(script, depth + 1)
            text.append(more)
            found += stmts
        except (ValueError, IndexError):
            pass   # not a script after all; its text is checked as it stands
    return "\n".join(text), found


def _whole(target):
    """Is this path the disk, or a home folder?"""
    t = re.sub(r"\$\{HOME[^}]*\}|\$HOME\b", "~", target)
    t = posixpath.normpath(re.sub(r"(/\*)+/?$", "/", t)) if t else t
    return t in ("/", "//", "~", os.path.expanduser("~")) or bool(re.fullmatch(r"/(Users|home)(/[^/]+)?|/root|~[\w.-]+", t))


def _downloads(words):
    return bool(words) and _base(words[0]) in ("curl", "wget")


def _decodes(words):
    name = _base(words[0]) if words else ""
    return name in ("base64", "gbase64", "openssl") and any(w in ("-d", "-D", "--decode", "-di") for w in words) \
        or name == "xxd" and any(re.match(r"-\w*r", w) for w in words) or name == "rev"


def _check(before, words, st, piped):
    """(decision, why) for one statement, or None."""
    for i, w in enumerate(words[:-1]):
        if w == ">" and RAW_DISK.match(words[i + 1]):
            return "deny", "overwrites a raw disk"
    root = ("ask", "runs as root") if "sudo" in before or "doas" in before else None
    if not words:
        return root
    name, args = _base(words[0]), words[1:]
    options = [a for a in args if a.startswith("-") and a != "-"]
    targets = [a for a in args if not a.startswith("-")]
    if name.startswith("mkfs") or name.startswith("newfs"):
        return "deny", "formats a disk"
    if name == "tee" and any(RAW_DISK.match(t) for t in targets) or name == "dd" and any(
            a.startswith("of=") and RAW_DISK.match(a[3:]) for a in args):
        return "deny", "overwrites a raw disk"
    if name == "rm":
        end = args.index("--") if "--" in args else len(args)
        if any(o == "--recursive" or (not o.startswith("--") and "r" in o.lower()) for o in args[:end] if o.startswith("-")):
            if any(_whole(t) for t in targets):
                return "deny", "deletes your whole disk or home folder"
            return "ask", "deletes files recursively"
    if name == "find":
        while args and re.fullmatch(r"-[HLPEXdsx]+", args[0]):
            args = args[1:]
        paths = args[:next((i for i, a in enumerate(args) if a[:1] in ("-", "(", "!")), len(args))]
        whole, limited = any(_whole(p) for p in paths), any(FIND_FILTERS.match(a) for a in args)
        if "-delete" in args and whole and not limited:
            return "deny", "deletes your whole disk or home folder"
        if ("-delete" in args and (whole or not limited)) or (whole and re.search(r"-(exec|ok)(dir)? (\S*/)?rm\b", " ".join(args))):
            return "ask", "deletes every file it finds"
    if name in ("chmod", "chown", "chgrp"):
        opens = name == "chmod" and any(WORLD_WRITABLE.fullmatch(t) for t in targets)
        if opens and any(_whole(t) for t in targets[1:]):
            return "deny", "opens your whole system to everyone"
        if "/" in targets and any(o == "--recursive" or "R" in o for o in options):
            return "deny", "changes who can use every file on your system"
        if opens:
            return "ask", "makes files writable by everyone"
    if name == "crontab" and "-r" in options:
        return "ask", "deletes all your scheduled jobs"
    if name == "kill" and len(args) > 1 and args[-1] == "-1":
        return "ask", "stops every program you have running"
    if name == "shred":
        return "ask", "destroys files so they can't be recovered"
    bare = not targets or "-s" in options
    if (name in SHELLS and bare) or (re.match(r"python|node$|perl$|ruby$", name) and not [a for a in args if a != "-"]):
        if any(_downloads(p) for p in piped):
            return "ask", "pipes a download straight into a shell"
        if any(_decodes(p) for p in piped):
            return "ask", "runs a hidden command from encoded text"
    if name in SHELLS or name in ("eval", "source", "."):
        # bash -c "$(curl ...)", eval "$(... | base64 -d)", bash <(curl ...): the whole script comes from there
        if any(a.strip() in ("$()", "<()", "()") for a in args):
            inside = [_command(s.words)[1] for _, _, inner in st.nested for s in _all(inner)]
            if any(_downloads(w) for w in inside):
                return "ask", "runs a download straight in a shell"
            if any(_decodes(w) for w in inside):
                return "ask", "runs a hidden command from encoded text"
    return root


def _statements(cmd):
    return [s for s in re.split(r"\r?\n|&&|\|\||[;|&]", cmd) if s.strip()]


def _force_push(stmt):
    if not re.search(r"\bgit\b.*\bpush\b", stmt) or re.search(PUSH_DRY_RUN + r"|\bgit\b.*\bstash\s+push\b", stmt):
        return False
    return bool(re.search(r"\s(--force\b|--force-with-lease\b|--mirror\b|-[a-zA-Z]*f\b|\+\S)", stmt.split("push", 1)[1]))


def _discards(stmt):
    if any(re.search(rx, stmt) for rx in DISCARD):
        return True
    m = re.search(r"\bgit\s+restore\b(.*)", stmt)
    return bool(m) and ("--staged" not in m.group(1) or re.search(r"--worktree\b|\s-W\b", m.group(1)) is not None)


def git_program():
    """Where to start git from. Windows looks for a bare "git" in the current folder before PATH, and that is the project."""
    if os.name != "nt":
        return "git"
    for folder in os.environ.get("PATH", "").split(os.pathsep):
        path = os.path.join(folder.strip('"'), "git.exe")
        if os.path.isabs(path) and os.path.isfile(path):
            return path
    raise FileNotFoundError("git.exe is not on your PATH")


def _tree_dirty(cmd, cwd):
    # Unknown means dirty: no folder, a cd or -C that moves elsewhere, or git failing.
    if not cwd or re.search(r"\bcd\b|\bgit\s+-C\b|\bpushd\b", cmd):
        return True
    try:
        # Bytes, not text: a changed file's name may not fit the system's code page, and the output would be lost.
        r = subprocess.run([git_program(), "--no-optional-locks", "-C", cwd, "status", "--porcelain"],
                           capture_output=True, timeout=3)
    except Exception:
        return True
    return r.returncode != 0 or bool(r.stdout.strip())


def _asks_for_git_clean(cmd):
    # Evaluate each shell command independently so a dry-run flag cannot mask
    # a destructive git clean in a later command.
    for command in re.split(r"\r?\n|[;&|]+", cmd):
        match = re.search(r"\bgit\s+clean\b(?P<args>.*)", command, re.I)
        if not match:
            continue

        # Parse only options before --; anything after it is a pathspec.
        tokens = re.findall(r"""(?:'[^']*'|"[^"]*"|\S+)""", match.group("args"))
        options = []
        for token in tokens:
            if token == "--":
                break
            options.append(token)

        # -e/--exclude consumes a pattern, which may itself start with a dash.
        # A pattern containing "n" must not turn a destructive clean into a dry run.
        short_flags = ""
        long_flags = []
        skip_pattern = False
        for token in options:
            if skip_pattern:
                skip_pattern = False
                continue
            if token == "--exclude":
                skip_pattern = True
                continue
            if token.startswith("--exclude="):
                continue
            if token.startswith("--"):
                long_flags.append(token)
            elif token.startswith("-"):
                flags, sep, pattern = token[1:].partition("e")
                short_flags += flags
                if sep and not pattern:
                    skip_pattern = True
        if "n" in short_flags or "--dry-run" in long_flags:
            continue

        has_force = "f" in short_flags or "--force" in long_flags
        has_directories = "d" in short_flags
        if has_force and has_directories:
            return True
    return False


def decide(cmd, cwd=None, dirty=None):
    """dirty: optional callable returning whether the work tree has changes (for tests and replays)."""
    whole = cmd
    try:
        cmd, found = _read(cmd)
        checks = [_check(*f[:4]) for f in found]
        cmd = "\n".join([cmd] + [" ".join(words) for _, words, _, _, only_text in found if not only_text])
    except Exception:   # a quote left open, nested too deep or a bug above: check it as plain text
        checks = []
    denied = [why for rx, why in BLOCK if re.search(rx, cmd, re.I)] + [c[1] for c in checks if c and c[0] == "deny"]
    if denied:
        return "deny", f"Blocked: this command {denied[0]}. Ask the user to run it themselves if they really mean it."
    stmts = _statements(cmd)
    is_dirty = dirty or (lambda: _tree_dirty(whole, cwd))
    if _asks_for_git_clean(cmd):
        # -x/-X also deletes ignored files (.env, local config), which git status never shows.
        if re.search(r"\bgit\s+clean\b.*\s-[a-zA-Z]*[xX]", cmd) or is_dirty():
            return "ask", "This command removes untracked files and directories."
    for rx, why in ASK:
        if re.search(rx, cmd, re.I):
            return "ask", f"This command {why}."
    for c in checks:
        if c:
            return "ask", f"This command {c[1]}."
    if any(_force_push(s) for s in stmts):
        return "ask", "This command force-pushes and can overwrite history."
    for s in stmts:
        if re.search(DRY_RUN, s):
            continue
        for rx, why in INFRA:
            if re.search(rx, s, re.I):
                return "ask", f"This command {why}."
    if any(_discards(s) for s in stmts) and is_dirty():
        return "ask", "This command throws away uncommitted work."
    return None, None


# What the log never keeps, in this order: a login in a URL, GitHub, OpenAI, AWS, Slack and similar
# keys, a private key, "Bearer x",
# curl's -u name:password, mysql's -ppassword, and the value after a name such as DB_PASSWORD.
SECRETS = [(re.compile(p), r) for p, r in (
    (r"(://)[^/\s'\"@]+@", r"\1***@"),
    (r"\b(?:gh[opusr]_|github_pat_|glpat-|sk-|[sr]k_live_|hf_|npm_|xox[abprs]-|AKIA|AIza)[\w-]{8,}", "***"),
    (r"-----BEGIN [A-Z ]*PRIVATE KEY-----[\s\S]*?(-----END [A-Z ]*-----|$)", "***"),
    (r"(?i)\b(bearer|basic|authorization['\"]?\s*:\s*token)\s+[^\s'\"]+", r"\1 ***"),
    (r"(\s(?:-u|--user)[ =]?['\"]?[^\s:'\"]+):[^\s'\"]+", r"\1:***"),
    (r"(\b(?:mysql|mysqldump|mysqladmin|mariadb)\b[^|;&]*?\s-p)[^\s'\"]+", r"\1***"),
    (r"(?i)\b(\w*(?:token|secret|password|passwd|api[_-]?key|auth)\w*)(['\"]?\s*[=:]\s*|\s+)"
     r"(?:\"[^\"]*\"|'[^']*'|['\"]?[^\s'\"]+)", r"\1\2***"),
)]
LOG_MAX = 1_000_000


def log(decision, reason, cmd, cwd):
    """Append one JSON line per block or ask, for `ecx` and the app's Guard card. Secrets are masked."""
    path = os.environ.get("ECX_GUARD_LOG") or os.path.join(os.path.expanduser("~"), ".ecx", "guard.jsonl")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if os.path.exists(path) and os.path.getsize(path) > LOG_MAX:
        os.replace(path, path + ".1")
    masked = cmd
    for pattern, replacement in SECRETS:
        masked = pattern.sub(replacement, masked)
    entry = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "decision": decision, "reason": reason,
             "command": masked[:300], "cwd": cwd or ""}
    # Readable by you only: other accounts on this computer have no business in your commands.
    with open(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_APPEND, 0o600), "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")


def installed_guard_on():
    """install.py put this guard in ~/.claude/settings.json, so the plugin's copy would only check twice."""
    try:
        with open(os.path.join(os.path.expanduser("~"), ".claude", "settings.json"), encoding="utf-8") as f:
            entries = json.load(f).get("hooks", {}).get("PreToolUse", [])
        return any("guard_dangerous.py" in str(h.get("command", ""))
                   for e in entries for h in e.get("hooks", []))
    except (OSError, ValueError, AttributeError, TypeError):
        return False


def main():
    if "--plugin" in sys.argv[1:] and installed_guard_on():
        return
    # Claude Code sends UTF-8. The system's code page can garble it: on Japanese and Chinese Windows a letter's
    # last byte can swallow the "|" or quote after it, and the guard then misses the command.
    hook = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))
    if hook.get("tool_name") != "Bash":
        return
    cmd = (hook.get("tool_input") or {}).get("command", "")
    decision, reason = decide(cmd, hook.get("cwd"))
    if decision:
        try:
            log(decision, reason, cmd, hook.get("cwd"))
        except OSError:
            pass
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": reason}}))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)

