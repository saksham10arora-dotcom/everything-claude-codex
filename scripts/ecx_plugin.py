"""The ECX plugin for Claude Code: its skills load as /ecx:<name>, so they never clash with Claude Code's own
/ship or /changelog. install.py registers it from this checkout (a local marketplace the plugin is read
from in place, so a git pull updates it); uninstall.py takes out only what install.py registered."""
import json
import os
import shutil
import subprocess

ECX = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = os.path.join(ECX, "plugin", "skills")
MARKET = "ecx"
PLUGIN = "ecx@ecx"
PLUGIN_ONLY = {"setup"}   # /ecx:setup installs ECX; it is never linked as a folder skill


def skills():
    """The skills install.py links for Codex and other agents (and for Claude when there is no plugin)."""
    return sorted(s for s in os.listdir(SKILLS)
                  if s not in PLUGIN_ONLY and os.path.isfile(os.path.join(SKILLS, s, "SKILL.md")))


def claude_bin():
    """The claude command. ECX_CLAUDE_BIN overrides it; set it empty to skip the plugin."""
    if "ECX_CLAUDE_BIN" in os.environ:
        return os.environ["ECX_CLAUDE_BIN"] or None
    return shutil.which("claude")


def _run(claude, *args):
    try:
        r = subprocess.run([claude, *args], capture_output=True, text=True, encoding="utf-8", errors="replace",
                           stdin=subprocess.DEVNULL, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 1, str(e)
    return r.returncode, (r.stdout if r.returncode == 0 else (r.stderr or r.stdout))


def _json(claude, *args):
    code, out = _run(claude, *args)
    if code:
        return None
    try:
        return json.loads(out)
    except ValueError:
        return None


def installed(claude):
    """{id: enabled} for installed plugins named ecx (from any marketplace), or None if claude can't say.
    Only ecx@ecx is the full plugin: ecx@claude-plugins-official (the directory listing) has just /ecx:setup."""
    plugins = _json(claude, "plugin", "list", "--json")
    if not isinstance(plugins, list):
        return None
    return {p["id"]: p.get("enabled", True) is not False for p in plugins
            if isinstance(p, dict) and str(p.get("id", "")).split("@")[0] == "ecx"}


def _ours(market):
    """A marketplace entry that points at this checkout."""
    norm = os.path.normcase(os.path.realpath(ECX))
    return any(isinstance(v, str) and os.path.normcase(os.path.realpath(v)) == norm
               for v in market.values() if isinstance(v, str) and os.path.isabs(v))


def _market(claude):
    """The marketplace named ecx, or None."""
    markets = _json(claude, "plugin", "marketplace", "list", "--json") or []
    return next((m for m in markets if isinstance(m, dict) and m.get("name") == MARKET), None)


def _gone(market):
    """A local marketplace whose folder no longer exists (ECX was moved or deleted)."""
    paths = [v for v in market.values() if isinstance(v, str) and os.path.isabs(v)]
    return market.get("source") == "directory" and bool(paths) and not any(os.path.exists(p) for p in paths)


def our_marketplace(claude):
    market = _market(claude)
    return bool(market) and _ours(market)


def register(dry, say):
    """Make Claude Code load ECX's skills from the plugin. True when it does (or would, in a dry run)."""
    claude = claude_bin()
    if not claude:
        say("!", "claude command not found: skills are linked into ~/.claude/skills instead (/boot, not /ecx:boot)")
        return False
    if dry:   # a dry run runs nothing: even `claude plugin list` writes Claude's config on first use
        say("+", "would register the ECX plugin with Claude Code, or keep the one you have "
                 "(skills as /ecx:boot, /ecx:ship, ...)")
        return True
    have = installed(claude)
    if have is None:
        say("!", "claude could not list its plugins: skills are linked into ~/.claude/skills instead")
        return False
    market = _market(claude)
    steps = []
    if market and not _ours(market):
        if _gone(market):    # ECX was moved: point the marketplace at this checkout
            steps.append(("plugin", "marketplace", "remove", MARKET))
            have.pop(PLUGIN, None)
            market = None
        elif not have.get(PLUGIN):   # someone else's "ecx" marketplace, without a working plugin from it
            say("!", "a different marketplace named ecx is already in Claude Code: skills are linked into "
                     "~/.claude/skills instead")
            return False
    if PLUGIN in have:
        if not have[PLUGIN]:
            say("!", "the ECX plugin is turned off in Claude Code: skills are linked into ~/.claude/skills "
                     "instead (turn it on with /plugin and re-run to use /ecx:boot)")
            return False
        say("=", "ECX plugin already installed: skills load as /ecx:boot, /ecx:ship, ...")
        return True
    if not market:
        steps.append(("plugin", "marketplace", "add", ECX))
    steps.append(("plugin", "install", PLUGIN, "--scope", "user"))
    for step in steps:
        code, out = _run(claude, *step)
        if code:
            last = (out.strip().splitlines() or ["no output"])[-1]
            say("!", f"claude {' '.join(step[:3])} failed ({last}): skills are linked into ~/.claude/skills instead")
            return False
    say("+", "ECX plugin registered with Claude Code: skills load as /ecx:boot, /ecx:ship, ...")
    return True


def unregister(dry, say):
    """Take out the plugin and marketplace register() added. An ECX plugin from elsewhere stays."""
    claude = claude_bin()
    if not claude:
        return
    if dry:
        say("-", f"would remove the {PLUGIN} plugin from Claude Code, if this install registered it")
        return
    if not our_marketplace(claude) or PLUGIN not in (installed(claude) or {}):
        return
    _run(claude, "plugin", "uninstall", PLUGIN, "--scope", "user")
    _run(claude, "plugin", "marketplace", "remove", MARKET)
    say("-", f"removed the {PLUGIN} plugin from Claude Code")


def enabled(home):
    """Whether Claude Code has the full ECX plugin on, read from its user settings (no command run)."""
    try:
        with open(os.path.join(home, ".claude", "settings.json"), encoding="utf-8") as f:
            on = json.load(f).get("enabledPlugins", {})
    except (OSError, ValueError, AttributeError):
        return False
    return isinstance(on, dict) and on.get(PLUGIN) is True
