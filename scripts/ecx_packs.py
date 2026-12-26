#!/usr/bin/env python3
"""Curated third-party skill packs, each pinned to one exact commit (the app's Optimize step).

ECX never runs anything from a pack. It fetches the pinned commit with git into ~/.ecx/packs/<id>,
checks that the checkout really is at that commit, and links the pack's skill folders (and for
wshobson its subagent files) into the agents' folders:

  claude  ~/.claude/skills
  agents  ~/.agents/skills (Codex and the other agents)
  both    both of the above
  subagents always go to ~/.claude/agents

A name that already exists and is not ECX's link into ~/.ecx/packs is left alone (your own skills,
ECX's core skills). When two packs ship the same name, the pack earlier in PACKS wins. What was
linked is recorded in ~/.ecx/packs.json, so removing a pack takes out only its own links and its
checkout.

Pins are bumped by pull request after the new commit has been reviewed.

Tests only: ECX_PACKS_BASE_URL points the fetch at a local file:// folder of bare repos instead of
https://github.com, and ECX_PACKS_PINS ("id=sha,id=sha") replaces pins with the fixtures' commits.
Both are ignored unless the base URL is a file:// URL, so a real install always uses the pins below.
"""
import fnmatch
import glob
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys

GITHUB = "https://github.com"

# List order is priority: when two packs ship a skill with the same name, the earlier one wins.
# default: "on", "codex" (on when Codex is set up; install always sets up Codex), or "off".
PACKS = [
    {"id": "superpowers", "name": "Superpowers", "repo": "obra/superpowers",
     "commit": "522986dabe61efd8bee711a6ffe30df679cf6195", "license": "MIT", "default": "on",
     "skills": ["skills/*"], "agents": [], "target": "both", "plugin": "superpowers",
     "adds": "brainstorming, plans, test-driven development, systematic debugging, code review loops"},
    {"id": "mattpocock", "name": "Matt Pocock's skills", "repo": "mattpocock/skills",
     "commit": "0cf239c83ccd814b53e8d526dd7bef0e9a49aca3", "license": "MIT", "default": "on",
     "skills": ["skills/engineering/*", "skills/misc/*", "skills/productivity/*"], "agents": [], "target": "both",
     # left out: what ECX, Superpowers or Claude Code already do, repeats, and course or repo setup tools
     "skip": ["handoff", "code-review", "diagnosing-bugs", "git-guardrails-claude-code", "grilling",
              "grill-with-docs", "implement-spec", "ask-matt", "setup-matt-pocock-skills", "migrate-to-shoehorn",
              "scaffold-exercises", "wait-what", "retro", "teach", "to-questionnaire", "wizard"],
     "adds": "engineering and productivity skills: specs, tickets, TDD, triage, architecture reviews"},
    {"id": "anthropic", "name": "Anthropic skills", "repo": "anthropics/skills",
     "commit": "c82f95bc9d46711013adb11f692bcd915f559ce0", "license": "per skill", "default": "on",
     "skills": ["skills/*"], "agents": [], "target": "both",
     # left out: art, Anthropic branding, Slack and company-comms skills
     "skip": ["academy-guide", "algorithmic-art", "brand-guidelines", "canvas-design", "discernment-nudge",
              "internal-comms", "slack-gif-creator", "theme-factory"],
     "adds": "documents (docx, pdf, pptx, xlsx), frontend design, MCP builder, skill creator"},
    {"id": "openai", "name": "OpenAI skills", "repo": "openai/skills",
     "commit": "49f948faa9258a0c61caceaf225e179651397431", "license": "per skill", "default": "codex",
     "skills": ["skills/.curated/*"], "agents": [], "target": "agents",
     # left out: one-platform stacks, most of the Figma and Notion sets, and repeats
     "skip": ["aspnet-core", "winui-app", "hatch-pet", "figma-code-connect-components",
              "figma-create-design-system-rules", "figma-create-new-file", "figma-generate-design",
              "figma-generate-library", "notion-meeting-intelligence", "notion-research-documentation",
              "render-deploy", "security-ownership-map", "speech", "migrate-to-codex", "yeet",
              "playwright-interactive", "screenshot"],
     "adds": "Codex's curated skills: deploys, Figma, Notion, Linear, Sentry, Playwright, GitHub CI fixes"},
    {"id": "wshobson", "name": "wshobson agents", "repo": "wshobson/agents",
     "commit": "ec7a90c03fcb6a453bf79e14de611b23d04c1c53", "license": "MIT", "default": "off",
     "skills": ["plugins/*/skills/*"], "agents": ["plugins/*/agents/*.md"], "target": "both",
     "adds": "a large library of language, cloud, data and ML skills plus Claude Code subagents"},
    {"id": "trailofbits", "name": "Trail of Bits skills", "repo": "trailofbits/skills",
     "commit": "c8b882174a4a67ef0ff56ea9eb1f02fd62e764e5", "license": "CC-BY-SA-4.0", "default": "off",
     "skills": ["plugins/*/skills/*"], "agents": [], "target": "both",
     "adds": "security review: static analysis, fuzzing, smart contract audits, variant analysis"},
]
BY_ID = {p["id"]: p for p in PACKS}
ORDER = {p["id"]: i for i, p in enumerate(PACKS)}
SHA = re.compile(r"^[0-9a-f]{40}$")


# Where things live

def packs_dir(home):
    return os.path.join(home, ".ecx", "packs")


def state_path(home):
    return os.path.join(home, ".ecx", "packs.json")


def skill_targets(home, pack):
    claude, agents = os.path.join(home, ".claude", "skills"), os.path.join(home, ".agents", "skills")
    return {"claude": [claude], "agents": [agents], "both": [claude, agents]}[pack["target"]]


def _claude_plugins(home):
    """Plugin names Claude Code has switched on in its user settings."""
    try:
        with open(os.path.join(home, ".claude", "settings.json"), encoding="utf-8") as f:
            on = json.load(f).get("enabledPlugins", {})
    except (OSError, ValueError, AttributeError):
        return set()
    return {key.split("@")[0] for key, value in on.items() if value is True} if isinstance(on, dict) else set()


def _codex_plugins(home):
    """Plugin names in Codex's config.toml that are not switched off."""
    try:
        with open(os.path.join(home, ".codex", "config.toml"), encoding="utf-8") as f:
            lines = f.read().splitlines()
    except (OSError, ValueError):
        return set()
    on, section = set(), None
    for line in lines:
        line = line.split("#", 1)[0].strip()
        if line.startswith("["):
            m = re.match(r'^\[plugins\."([^"@]+)(?:@[^"]*)?"\]$', line)
            section = m.group(1) if m else None
            if section:
                on.add(section)
        elif section and re.match(r"^enabled\s*=\s*false$", line):
            on.discard(section)
    return on


def plugin_covered(home, pack):
    """Skill folders this pack is left out of because that agent already has it as a plugin."""
    name = pack.get("plugin")
    if not name:
        return []
    claude, agents = os.path.join(home, ".claude", "skills"), os.path.join(home, ".agents", "skills")
    return ([claude] if name in _claude_plugins(home) else []) + ([agents] if name in _codex_plugins(home) else [])


def targets(home, pack):
    covered = plugin_covered(home, pack)
    return [t for t in skill_targets(home, pack) if t not in covered]


def agent_target(home):
    return os.path.join(home, ".claude", "agents")


def all_targets(home):
    return [os.path.join(home, ".claude", "skills"), os.path.join(home, ".agents", "skills"), agent_target(home)]


def short(path, home):
    return path.replace(home, "~", 1) if path.startswith(home) else path


# Which packs, from where, at which commit

def resolve(spec, codex=True):
    """Pack ids for a --with-packs / --packs value, in PACKS order. Raises ValueError on an unknown id."""
    spec = (spec or "").strip()
    if spec in ("", "none"):
        return []
    if spec == "default":
        return [p["id"] for p in PACKS if p["default"] == "on" or (p["default"] == "codex" and codex)]
    asked = [x.strip() for x in spec.split(",") if x.strip()]
    unknown = [x for x in asked if x not in BY_ID]
    if unknown:
        raise ValueError(f"Unknown skill pack: {', '.join(unknown)}. Packs: {', '.join(BY_ID)}")
    return [p["id"] for p in PACKS if p["id"] in asked]


def source():
    """(base URL, {id: commit}). Overrides apply only to a local file:// base (tests)."""
    base = os.environ.get("ECX_PACKS_BASE_URL", "").rstrip("/")
    pins = {p["id"]: p["commit"] for p in PACKS}
    if not base.startswith("file://"):
        return GITHUB, pins
    for item in os.environ.get("ECX_PACKS_PINS", "").split(","):
        pid, _, sha = item.partition("=")
        if pid.strip() in pins and sha.strip():
            pins[pid.strip()] = sha.strip()
    return base, pins


def head_of(checkout):
    """The commit a detached checkout is at, read from .git/HEAD without running git."""
    try:
        with open(os.path.join(checkout, ".git", "HEAD"), encoding="utf-8") as f:
            head = f.read().strip()
    except OSError:
        return None
    return head if SHA.match(head) else None


# State: what ECX linked

def load_state(home):
    try:
        with open(state_path(home), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def save_state(home, state):
    path = state_path(home)
    if not state:
        if os.path.exists(path):
            os.remove(path)
        return
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, sort_keys=True)
        f.write("\n")


# Links

def is_link(path):
    """A symlink, or a directory junction (what Windows gets when symlinks need admin rights)."""
    if os.path.islink(path):
        return True
    try:
        return os.lstat(path).st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT
    except (OSError, AttributeError):
        return False


def link_target(link):
    raw = os.readlink(link)
    if raw.startswith("\\\\?\\"):
        raw = raw[4:]
    return os.path.normcase(os.path.abspath(os.path.join(os.path.dirname(link), raw)))


def pack_of(link, home):
    """The pack id a link points into (~/.ecx/packs/<id>/...), or None for anything else."""
    if not is_link(link):
        return None
    try:
        target = link_target(link)
    except OSError:
        return None
    root = os.path.normcase(os.path.abspath(packs_dir(home))) + os.sep
    if not target.startswith(root):
        return None
    return target[len(root):].split(os.sep)[0] or None


def link_dir(src, dst):
    """A folder link: a symlink, or a directory junction on Windows when symlinks are not allowed."""
    try:
        os.symlink(src, dst, target_is_directory=True)
    except OSError as e:
        if os.name != "nt" or getattr(e, "winerror", None) != 1314:
            raise
        import _winapi
        _winapi.CreateJunction(src, dst)


def link_file(src, dst):
    """A file link. Returns the copy's sha256 when Windows refused the symlink and the file was copied."""
    try:
        os.symlink(src, dst)
        return None
    except OSError:
        if os.name != "nt":
            raise
    shutil.copyfile(src, dst)
    return file_hash(dst)


def file_hash(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def is_unchanged_copy(path, digest):
    return os.path.isfile(path) and not os.path.islink(path) and file_hash(path) == digest


def unlink(path):
    if os.name == "nt" and os.path.isdir(path):
        os.rmdir(path)   # directory symlinks and junctions on Windows go with rmdir
    else:
        os.unlink(path)


# What a checkout offers

def found_skills(pack, checkout):
    """(name, folder) for every skill folder the pack's globs match, first match of a name wins."""
    out, seen, dupes = [], set(), []
    for pattern in pack["skills"]:
        for folder in sorted(glob.glob(os.path.join(checkout, *pattern.split("/")))):
            if not os.path.isfile(os.path.join(folder, "SKILL.md")):
                continue
            name = os.path.basename(folder)
            if name in pack.get("skip", ()):
                continue
            if name in seen:
                dupes.append(name)
                continue
            seen.add(name)
            out.append((name, folder))
    return out, dupes


def found_agents(pack, checkout):
    """(file name, path) for every subagent file the pack's globs match, first match of a name wins."""
    out, seen, dupes = [], set(), []
    for pattern in pack["agents"]:
        for path in sorted(glob.glob(os.path.join(checkout, *pattern.split("/")))):
            if not os.path.isfile(path) or not fnmatch.fnmatch(os.path.basename(path), "*.md"):
                continue
            name = os.path.basename(path)
            if name in seen:
                dupes.append(name)
                continue
            seen.add(name)
            out.append((name, path))
    return out, dupes


# Fetch

APPLE_GIT_STUB = "/usr/bin/git"
GIT_MISSING = ("git is not installed. On a Mac, install Apple's command line developer tools "
               "(xcode-select --install) or git from Homebrew")


def find_git(env=None, platform=None, shim=APPLE_GIT_STUB, select_link="/var/db/xcode_select_link",
             default_dir="/Library/Developer/CommandLineTools"):
    """The git to run, or None. On macOS without the developer tools /usr/bin/git is only a stub that
    opens Apple's install dialog, so it counts as missing and is never run. The developer folder is
    read from disk the way `xcode-select -p` finds it: DEVELOPER_DIR, then xcode-select's choice."""
    env = os.environ if env is None else env
    found = shutil.which("git", path=env.get("PATH"))
    if (platform or sys.platform) != "darwin" or not found or os.path.realpath(found) != os.path.realpath(shim):
        return found
    folder = (env.get("DEVELOPER_DIR") or "").strip()
    if not folder:
        try:
            folder = os.readlink(select_link)
        except OSError:
            folder = default_dir
    if folder.endswith(".app"):
        folder = os.path.join(folder, "Contents", "Developer")
    return found if os.path.isfile(os.path.join(folder, "usr", "bin", "git")) else None


def git_run(git, *args, cwd=None):
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GIT_ADVICE": "0"}
    try:
        return subprocess.run([git, *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", env=env, timeout=900, stdin=subprocess.DEVNULL)
    except (OSError, subprocess.TimeoutExpired) as e:
        return subprocess.CompletedProcess([git, *args], 1, "", str(e))


def last_line(r):
    lines = (r.stderr or r.stdout or "").strip().splitlines()
    return (lines[-1] if lines else f"exit code {r.returncode}")[:200]


def fetch(pack, sha, url, home, say):
    """Make ~/.ecx/packs/<id> a checkout of exactly sha. Returns the checkout path, or None after saying why."""
    git = find_git()
    dest = os.path.join(packs_dir(home), pack["id"])
    pid = pack["id"]
    if not git:
        say("!", f"{pid}: {GIT_MISSING}, so the pack was skipped")
        return None
    if os.path.lexists(dest) and not os.path.isdir(os.path.join(dest, ".git")):
        say("!", f"{pid}: {short(dest, home)} exists and is not a git checkout, so the pack was skipped. "
                 "Move it aside and re-run.")
        return None
    if os.path.isdir(dest):
        if git_run(git, "-C", dest, "rev-parse", "HEAD").stdout.strip() == sha:
            say("=", f"{pid}: {short(dest, home)} is already at {sha[:7]}, reused")
            return dest
        git_run(git, "-C", dest, "remote", "set-url", "origin", url)
    else:
        os.makedirs(packs_dir(home), exist_ok=True)
        say("+", f"{pid}: fetching {pack['repo']} at {sha[:7]}")
        r = git_run(git, "clone", "-q", "--filter=blob:none", "--no-checkout", url, dest)
        if r.returncode != 0:
            shutil.rmtree(dest, ignore_errors=True)
            say("!", f"{pid}: could not fetch {url} ({last_line(r)}). The pack was skipped; re-run to try again.")
            return None
    for args in (("fetch", "-q", "--depth", "1", "origin", sha), ("checkout", "-q", "--detach", sha)):
        r = git_run(git, "-C", dest, *args)
        if r.returncode != 0:
            say("!", f"{pid}: git {args[0]} of {sha[:7]} failed ({last_line(r)}). The pack was skipped.")
            return None
    head = git_run(git, "-C", dest, "rev-parse", "HEAD").stdout.strip()
    if head != sha:
        say("!", f"{pid}: the checkout is at {head[:7] or 'no commit'}, not the pinned {sha[:7]}. "
                 "Nothing from it was linked.")
        return None
    say("+", f"{pid}: {short(dest, home)} checked out at {sha[:7]}")
    return dest


# Install

def plan_links(pack, checkout, home):
    """[(kind, name, src, dst)] for everything the pack would link from this checkout."""
    out = []
    skills, _ = found_skills(pack, checkout)
    for target in targets(home, pack):
        out += [("skill", name, src, os.path.join(target, name)) for name, src in skills]
    agents, _ = found_agents(pack, checkout)
    out += [("agent", name, src, os.path.join(agent_target(home), name)) for name, src in agents]
    return out


def preview(pack, checkout, home, state):
    """(new, linked, taken) skill-name counts for what link_pack would do now, without changing anything."""
    pid, old = pack["id"], state.get(pack["id"]) or {}
    rank = {}
    for kind, name, src, dst in plan_links(pack, checkout, home):
        if kind != "skill":
            continue
        owner = pack_of(dst, home) if os.path.lexists(dst) else pid
        if not os.path.lexists(dst):
            what = "new"
        elif owner is None:
            copy = (old.get("copies") or {}).get(dst)
            what = "linked" if copy and os.path.isfile(dst) and file_hash(dst) == copy else "taken"
        elif owner != pid and ORDER.get(owner, len(PACKS)) < ORDER[pid]:
            what = "taken"
        elif owner == pid and os.path.exists(dst) and link_target(dst) == os.path.normcase(os.path.abspath(src)):
            what = "linked"
        else:
            what = "new"
        order = ("taken", "linked", "new")
        rank[name] = max(rank.get(name, "taken"), what, key=order.index)
    return tuple(sum(v == k for v in rank.values()) for k in ("new", "linked", "taken"))


def _skills(n):
    return f"{n} skill{'s' if n != 1 else ''}"


def link_pack(pack, checkout, home, state, say):
    """Link the pack's skills and subagents, and take out what an earlier run linked and this one doesn't.
    Records them in state[id]. Returns (skills, agents, new, removed) counts."""
    pid = pack["id"]
    entry = {"repo": pack["repo"], "commit": head_of(checkout), "links": [], "copies": {}}
    old = state.get(pid) or {}
    _, dupes = found_skills(pack, checkout)
    _, adupes = found_agents(pack, checkout)
    for name in sorted(set(dupes)):
        say("i", f"{pid}: skill {name} appears twice in the pack; the first one is linked")
    for name in sorted(set(adupes)):
        say("i", f"{pid}: subagent {name} appears twice in the pack; the first one is linked")
    names, agents, skipped, fresh = set(), 0, [], set()
    for kind, name, src, dst in plan_links(pack, checkout, home):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if os.path.lexists(dst):
            owner = pack_of(dst, home)
            if owner is None:
                copy = (old.get("copies") or {}).get(dst)
                if copy and os.path.isfile(dst) and file_hash(dst) == copy:
                    if kind == "agent" and file_hash(src) == copy:
                        entry["copies"][dst] = copy      # our own Windows copy, still current
                        agents += 1
                        continue
                    os.remove(dst)        # our own Windows copy from an earlier run
                else:
                    skipped.append(f"{short(dst, home)} (already there and not a pack link, left as is)")
                    continue
            elif owner != pid and ORDER.get(owner, len(PACKS)) < ORDER[pid]:
                skipped.append(f"{short(dst, home)} (already linked from {owner})")
                continue
            elif owner == pid and os.path.exists(dst) and link_target(dst) == os.path.normcase(os.path.abspath(src)):
                entry["links"].append(dst)       # already linked by an earlier run
                if kind == "skill":
                    names.add(name)
                else:
                    agents += 1
                continue
            else:
                if owner != pid:          # a later pack had it: the earlier pack wins
                    other = state.get(owner) or {}
                    other["links"] = [p for p in other.get("links", []) if p != dst]
                    say("~", f"{short(dst, home)} now comes from {pid} (before {owner}, which is later in the list)")
                unlink(dst)
        if kind == "skill":
            link_dir(src, dst)
            entry["links"].append(dst)
            names.add(name)
            fresh.add(name)
        else:
            fresh.add(name)
            copied = link_file(src, dst)
            if copied:
                entry["copies"][dst] = copied
            else:
                entry["links"].append(dst)
            agents += 1
    for note in skipped:
        say("i", f"{pid}: skipped {note}")
    # links and Windows copies an earlier run made that this one doesn't; a copy you changed is yours
    gone = set()
    for path in old.get("links", []):
        if path not in entry["links"] and pack_of(path, home) == pid:
            unlink(path)
            gone.add(path)
    for path, digest in (old.get("copies") or {}).items():
        if path not in entry["copies"] and is_unchanged_copy(path, digest):
            os.remove(path)
            gone.add(path)
    if gone:
        old_names = sorted({os.path.basename(p)[:-3] if p.endswith(".md") else os.path.basename(p) for p in gone})
        say("-", f"{pid}: removed old links: {', '.join(old_names)}")
    state[pid] = entry
    return len(names), agents, len(fresh), len(gone)


def install(ids, home, dry, say):
    """Fetch and link each pack in ids. One pack failing never stops the others or the install."""
    if not ids:
        return
    base, pins = source()
    state = load_state(home)
    for pid in ids:
        pack = BY_ID[pid]
        sha, url = pins[pid], f"{base}/{pack['repo']}"
        where = ", ".join(short(t, home) for t in targets(home, pack))
        covered = plugin_covered(home, pack)
        if covered:
            agents_named = " and ".join(["Claude Code", "Codex"][i] for i, t in enumerate(
                [os.path.join(home, ".claude", "skills"), os.path.join(home, ".agents", "skills")]) if t in covered)
            has = "have" if " and " in agents_named else "has"
            if not targets(home, pack) and not pack["agents"]:
                say("i", f"{pid}: {agents_named} already {has} the {pack['plugin']} plugin, so ECX links nothing from it")
                if pid in state and not dry:
                    remove(pid, home, False, say)
                    state = load_state(home)
                continue
            say("i", f"{pid}: {agents_named} already {has} the {pack['plugin']} plugin, so "
                     f"{', '.join(short(t, home) for t in covered)} was left out")
        if dry:
            checkout = os.path.join(packs_dir(home), pid)
            if head_of(checkout) == sha:
                new, linked, taken = preview(pack, checkout, home, state)
                agents = sum(k == "agent" for k, *_ in plan_links(pack, checkout, home))
                say("=", f"{pid}: {short(checkout, home)} is already at {sha[:7]}")
                if not new:
                    say("=", f"{pid}: nothing new to link ({_skills(linked)} already linked)"
                             + (f"; {taken} skipped because the name is taken" if taken else ""))
                else:
                    say("+", f"{pid}: would link {new} new skill{'s' if new != 1 else ''} into {where}"
                             + (f"; {linked} already linked" if linked else "")
                             + (f"; {taken} skipped because a skill of yours or an earlier pack has the name"
                                if taken else "")
                             + (f"; subagents: {agents} into {short(agent_target(home), home)}" if agents else ""))
            else:
                say("+", f"{pid}: would fetch {url} at {sha[:7]} into {short(checkout, home)} (license: {pack['license']})")
                say("+", f"{pid}: would link its skill folders ({', '.join(pack['skills'])}) into {where}"
                         + (f" and its subagents ({', '.join(pack['agents'])}) into {short(agent_target(home), home)}"
                            if pack["agents"] else ""))
            continue
        checkout = fetch(pack, sha, url, home, say)
        if not checkout:
            continue
        try:
            skills, agents, fresh, gone = link_pack(pack, checkout, home, state, say)
        except OSError as e:
            say("!", f"{pid}: linking stopped ({e}). Re-run to finish.")
            continue
        finally:
            save_state(home, state)
        if not fresh:
            say("=", f"{pid}: {_skills(skills)} already linked" + ("" if gone else ", nothing changed"))
            continue
        say("+", f"{pid}: {_skills(skills)} linked into {where}"
                 + (f", {agents} subagents into {short(agent_target(home), home)}" if agents else ""))


# Status, remove

def counts(entry):
    links = entry.get("links", []) + list((entry.get("copies") or {}))
    skills = {os.path.basename(p) for p in links if not p.endswith(".md")}
    agents = [p for p in links if p.endswith(".md")]
    return len(skills), len(agents)


def status_parts(home):
    """One Setup page part per pack, in the shape ecx_setup.py status prints. Reads files only."""
    state = load_state(home)
    parts = []
    for p in PACKS:
        entry = state.get(p["id"])
        checkout = os.path.join(packs_dir(home), p["id"])
        installed = isinstance(entry, dict) and os.path.isdir(checkout)
        if installed:
            skills, agents = counts(entry)
            at = (entry.get("commit") or head_of(checkout) or "unknown")[:7]
            detail = f"{skills} skills" + (f" and {agents} subagents" if agents else "") + f" linked at {at}"
        else:
            detail = f"not installed ({p['repo']} at {p['commit'][:7]}, {p['license']})"
        removable = True
        covered = plugin_covered(home, p)
        if not installed and covered:
            names = {os.path.join(home, ".claude", "skills"): "Claude Code", os.path.join(home, ".agents", "skills"): "Codex"}
            has, rest = [names[t] for t in covered], [names[t] for t in skill_targets(home, p) if t not in covered]
            if rest:
                detail = f"{' and '.join(has)} already has it as a plugin; installing adds it to {' and '.join(rest)}"
            else:   # every agent has it already: nothing for ECX to add or take out
                installed, removable = True, False
                detail = f"already in {' and '.join(has)} as a plugin"
        parts.append({"id": f"pack:{p['id']}", "name": f"Skill pack: {p['name']}", "installed": installed,
                      "detail": detail, "removable": removable, "repo": p["repo"], "license": p["license"],
                      "default": p["default"]})
    return parts


def remove(pid, home, dry, say):
    """Take out one pack's links (only links into its own checkout, and unchanged Windows copies) and
    the checkout itself."""
    state = load_state(home)
    entry = state.get(pid) or {}
    links = set(entry.get("links", []))
    for target in all_targets(home):        # also any link of this pack the record missed
        if os.path.isdir(target):
            links.update(os.path.join(target, n) for n in os.listdir(target)
                         if pack_of(os.path.join(target, n), home) == pid)
    gone = 0
    for path in sorted(links):
        if pack_of(path, home) != pid:
            continue                           # replaced by something else since: not ours any more
        if not dry:
            unlink(path)
        gone += 1
    for path, digest in sorted((entry.get("copies") or {}).items()):
        if is_unchanged_copy(path, digest):
            if not dry:
                os.remove(path)
            gone += 1
    if gone:
        say("-", f"{'would remove' if dry else 'removed'} {gone} link{'s' if gone != 1 else ''} of the {pid} pack")
    checkout = os.path.join(packs_dir(home), pid)
    if os.path.isdir(checkout):
        if not dry:
            shutil.rmtree(checkout, onerror=_writable)
        say("-", f"{'would remove' if dry else 'removed'} the {pid} checkout {short(checkout, home)}")
    if dry:
        return
    state.pop(pid, None)
    save_state(home, state)
    d = packs_dir(home)
    if os.path.isdir(d) and not os.listdir(d):
        os.rmdir(d)


def remove_all(home, dry, say):
    """Every pack, then ~/.ecx/packs itself (the full uninstall)."""
    ids = set(load_state(home))
    d = packs_dir(home)
    if os.path.isdir(d):
        ids.update(os.listdir(d))
    for pid in sorted(ids, key=lambda i: ORDER.get(i, len(PACKS))):
        remove(pid, home, dry, say)
    if os.path.isdir(d):
        if not dry:
            shutil.rmtree(d, onerror=_writable)
        say("-", f"{'would remove' if dry else 'removed'} {short(d, home)}")
    if not dry and os.path.exists(state_path(home)):
        os.remove(state_path(home))


def _writable(func, path, _exc):
    """git marks pack files read-only on Windows: make them writable, then try again."""
    os.chmod(path, stat.S_IWRITE)
    func(path)


def doctor(home, check, warn):
    """For each installed pack: the checkout is at the pin, and no link of it is broken (warnings)."""
    state = load_state(home)
    _base, pins = source()
    for pid, entry in state.items():
        pack = BY_ID.get(pid)
        if not pack or not isinstance(entry, dict):
            continue
        head = head_of(os.path.join(packs_dir(home), pid))
        if head == pins[pid]:
            check(True, f"skill pack at its pinned commit ({pid} at {head[:7]})")
        else:
            warn(f"skill pack not at its pinned commit ({pid})",
                 f"it is at {(head or 'no checkout')[:11]}, the pin is {pins[pid][:7]}: "
                 f"re-run ./install.sh --with-packs {pid}")
        broken = [p for p in entry.get("links", []) if is_link(p) and not os.path.exists(p)]
        if broken:
            warn(f"broken skill pack links ({pid}: {len(broken)})", f"re-run ./install.sh --with-packs {pid}")
