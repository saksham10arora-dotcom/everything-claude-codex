#!/usr/bin/env python3
"""
catchup.py: find this vault's other Claude Code sessions (terminal and desktop app alike).

It is a finder. /ecx:catchup uses the session ids it lists with Claude Code's own
`claude --resume <id>` (continue there) or `claude -p --resume <id> --fork-session`
(ask that session what happened). Printing a transcript is the fallback when that
can't run: text messages only, since the file format is internal to Claude Code.

Usage:
  python3 catchup.py [--session ID] list       # recent sessions with their ids
  python3 catchup.py [--session ID]            # text of the most recent OTHER session
  python3 catchup.py [--session ID] 3          # text of the last 3 other sessions
  python3 catchup.py [--session ID] all        # every past session (heavy)
  python3 catchup.py [--session ID] <keyword>  # sessions mentioning <keyword>

--session is this chat's id (or CLAUDE_CODE_SESSION_ID); it is left out. Without it
the most recently written file is assumed to be this chat.
"""
import sys, os, re, json, glob, time



def project_glob(vault, home):
    """Claude Code keeps each folder's chats in ~/.claude/projects/<path, every other character a dash>.
    Names over 200 characters are cut there and get a hash suffix, so match on the first 200. The *
    also matches folders opened inside the vault (e.g. vault/site)."""
    name = re.sub(r"[^A-Za-z0-9]", "-", os.path.realpath(vault))
    return os.path.join(home, ".claude", "projects", name[:200] + "*")


PROJECT_GLOB = project_glob(os.path.expanduser(os.environ.get("ECX_VAULT", "~/vault")), os.path.expanduser("~"))


def all_transcripts():
    files = []
    for d in glob.glob(PROJECT_GLOB):
        files.extend(glob.glob(os.path.join(d, "*.jsonl")))
    files.sort(key=lambda f: os.path.getmtime(f), reverse=True)
    return files


def clean(t):
    t = t.strip()
    if not t:
        return None
    low = t.lower()
    if t.startswith("<") and ("system-reminder" in low or "command-" in low or "local-command" in low):
        return None
    if "Base directory for this skill" in t:
        return "[ran a /skill]"
    if "Caveat: The messages below" in t:
        return None
    return t


def messages(path):
    """Yield (who, text) for every real human/assistant message in a transcript."""
    try:
        with open(path, encoding="utf-8", errors="replace") as f:   # one odd byte must not stop /catchup
            lines = f.read().splitlines()
    except OSError:
        return
    for line in lines:
        try:
            o = json.loads(line)
        except json.JSONDecodeError:
            continue
        typ = o.get("type")
        if typ not in ("user", "assistant"):
            continue
        c = o.get("message", {}).get("content")
        txt = None
        if isinstance(c, str):
            txt = clean(c)
        elif isinstance(c, list):
            parts = [x.get("text", "") for x in c if isinstance(x, dict) and x.get("type") == "text"]
            txt = clean("\n".join(parts)) if parts else None
        if txt:
            yield ("YOU" if typ == "user" else "OTHER-CLAUDE", txt)


def first_user_line(path):
    for who, txt in messages(path):
        if who == "YOU":
            return txt.replace("\n", " ")[:90]
    return "(no text)"


def stamp(path):
    return time.strftime("%b %d %H:%M", time.localtime(os.path.getmtime(path)))


def session_id(path):
    return os.path.splitext(os.path.basename(path))[0]


def print_list(files):
    print(f"Found {len(files)} past session(s) in this vault:\n")
    for i, f in enumerate(files, 1):
        n = sum(1 for _ in messages(f))
        print(f"  {i:>2}. {stamp(f)}  {session_id(f)}  ({n:>3} msgs)  {first_user_line(f)}")
    print("\nContinue one: `claude --resume <id>`. Ask one what happened without taking it over: "
          "`claude -p --resume <id> --fork-session \"summarize what we did\"`.")


def dump(files):
    print("(Text messages only: tool calls and their results are left out.)")
    for f in files:
        print(f"\n{'='*70}\nSESSION  {stamp(f)} :  {os.path.basename(f)}\n{'='*70}")
        for who, txt in messages(f):
            print(f"\n--- {who} ---\n{txt}")


def main():
    # Transcripts are UTF-8 and full of "→" and emoji. Windows defaults pipes to cp1252, which can't print them.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):  # None under pythonw
            stream.reconfigure(encoding="utf-8")
    argv = sys.argv[1:]
    me = os.environ.get("CLAUDE_CODE_SESSION_ID", "")
    if "--session" in argv:
        i = argv.index("--session")
        me = argv[i + 1] if i + 1 < len(argv) else ""
        del argv[i:i + 2]
    me = "" if me.startswith("${") else me   # a skill variable that was not filled in
    arg = argv[0].strip().lower() if argv else "latest"
    files = all_transcripts()
    if me:
        others = [f for f in files if session_id(f) != me]
    else:
        # Without an id, guess: the chat that ran this wrote last. Wrong when another window wrote since.
        others = files[1:]

    if not others:
        print("No other sessions found yet for this vault.")
        return

    if arg == "list":
        print_list(others)
    elif arg == "all":
        dump(others)
    elif arg.isdigit():
        dump(others[: int(arg)])
    elif arg in ("latest", ""):
        dump(others[:1])
    else:  # keyword search
        hits = []
        for f in others:
            with open(f, encoding="utf-8", errors="ignore") as fh:
                if arg in fh.read().lower():
                    hits.append(f)
        if not hits:
            print(f"No past session mentions '{arg}'.")
            return
        print(f"{len(hits)} session(s) mention '{arg}':")
        dump(hits)


if __name__ == "__main__":
    main()
