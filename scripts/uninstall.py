#!/usr/bin/env python3
"""ECX uninstaller. Removes these ECX integrations while leaving vault data in place:

  - the ECX hooks in ~/.claude/settings.json, ~/.codex/hooks.json and the vault's
    .claude/settings.json and .codex/hooks.json
  - the ECX status line and the vault env values ECX set
  - pieces older versions installed: the vault search MCP servers, the nightly jobs,
    retired hooks and the personal OS pack's skill links
  - qmd search (--with-search): the qmd MCP entries ECX added (the vault's .mcp.json and its
    block in ~/.codex/config.toml) and the ecx-vault collection. qmd itself stays installed.
  - advanced search (--with-search advanced): the ecx-vault-search MCP entries ECX added, the
    re-index hook, this vault's index in ~/.ecx/indexes, and ~/.ecx/venv only if ECX created it
    and no other vault still uses it. Ollama and its models stay installed.
  - the Antigravity, Cursor and OpenCode bridges (--with-agy / --with-cursor / --with-opencode)
  - settings files ECX created from nothing, once nothing else is left in them
  - the skill links that point into this repo (skills you added yourself stay)
  - the curated skill packs (--with-packs): their links into ~/.ecx/packs, the checkouts there
    and ~/.ecx/packs.json

The *.ecx-bak copies install.py saved are left where they are, as a record of your
settings from before ECX.

    python3 scripts/uninstall.py --vault ~/vault
    python3 scripts/uninstall.py --vault ~/vault --dry-run  (print the plan, change nothing)
    ./install.sh --uninstall --vault ~/vault
"""
import argparse
import json
import os
import re
import shutil
import stat
import subprocess

if __package__:
    from . import ecx_advanced, ecx_inventory, ecx_legacy, ecx_mcp, ecx_packs, ecx_plugin, ecx_qmd, install
else:
    import ecx_advanced
    import ecx_inventory
    import ecx_legacy
    import ecx_mcp
    import ecx_packs
    import ecx_plugin
    import ecx_qmd
    import install

ECX = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.expanduser("~")
SKILL_DIRS = [os.path.join(HOME, ".claude", "skills"), os.path.join(HOME, ".agents", "skills")]
SCRIPT_DIRS = ("hooks", "scripts", "agent-sync", "memory", "phone-vault", "statusline")
ENV_KEYS = ("ECX_VAULT", "ECX_DATA", "AGENT_SYNC_USER")
DRY = False   # set by --dry-run: report every change, make none
OUT = None    # set by ecx_setup.py remove: a function (sym, msg) that gets each line instead of print

if __package__:
    from . import ecx_bridges
else:
    import ecx_bridges


def say(sym, msg):
    if OUT:
        OUT(sym, msg)
    else:
        print(f"  {sym} {msg}")


def short(path):
    return path.replace(HOME, "~")


def ecx_scripts():
    """dir/name of every script ECX can install as a hook, e.g. hooks/guard_dangerous.py,
    plus the retired ones older versions installed."""
    out = set(ecx_legacy.RETIRED_SCRIPTS)
    for d in SCRIPT_DIRS:
        folder = os.path.join(ECX, d)
        if os.path.isdir(folder):
            out.update(f"{d}/{n}" for n in os.listdir(folder))
    return out


SCRIPTS = ecx_scripts()
SCRIPT_RX = re.compile(r"[\\/](" + "|".join(SCRIPT_DIRS) + r")[\\/]([^\\/\"' ]+)")


def is_ecx_command(command):
    """True for a hook command that runs one of ECX's scripts, wherever ECX was installed from. Your own
    script with the same name in another folder is not one."""
    return isinstance(command, str) and any(f"{m.group(1)}/{m.group(2)}" in SCRIPTS and ecx_legacy.in_ecx(command, m.start())
               for m in SCRIPT_RX.finditer(command))


def is_phone_sync(command):
    """The phone sync hook (phone-vault/sync.sh) install adds with --with-phone."""
    return is_ecx_command(command) and re.search(r"[\\/]phone-vault[\\/]sync\.sh", command) is not None


def strip_hooks(cfg, match=None):
    """Remove ECX's hook entries (or only those match() picks); drop groups and events they leave
    empty. Returns how many went."""
    match = match or is_ecx_command
    removed = 0
    hooks = cfg.get("hooks")
    if not isinstance(hooks, dict):
        return 0
    emptied = False
    for event in list(hooks):
        if not isinstance(hooks[event], list):
            continue                               # not a list we understand: leave it
        kept_groups = []
        before = removed
        for g in hooks[event]:
            entries = g.get("hooks") if isinstance(g, dict) else None
            entries = entries if isinstance(entries, list) else []
            kept = [h for h in entries if not (isinstance(h, dict) and match(h.get("command")))]
            removed += len(entries) - len(kept)
            if kept:
                kept_groups.append({**g, "hooks": kept})
            elif not entries:
                kept_groups.append(g)              # not a hook group we understand: leave it
        if kept_groups or removed == before:       # an event the user left empty stays as it was
            hooks[event] = kept_groups if removed > before else hooks[event]
        else:
            del hooks[event]
            emptied = True
    if not hooks and emptied:                      # a "hooks": {} the user already had stays
        del cfg["hooks"]
    return removed


def hook_commands(path):
    """Every hook command in a settings file. Nothing when it can't be read."""
    try:
        with open(path, encoding="utf-8") as f:
            hooks = json.load(f)["hooks"]
        return [h.get("command") for groups in hooks.values() for g in groups for h in g["hooks"]]
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        return []


def strip_other(cfg):
    """Remove the status line and env values ECX added. Returns a list of what went."""
    gone = []
    line = cfg.get("statusLine")
    if isinstance(line, dict) and is_ecx_command(str(line.get("command") or "")):
        del cfg["statusLine"]
        gone.append("status line")
    env = cfg.get("env")
    if isinstance(env, dict):
        keys = [k for k in ENV_KEYS if k in env]
        for k in keys:
            del env[k]
        if keys:
            gone.append("env " + ", ".join(keys))
        if not env:
            del cfg["env"]
    return gone


def drop_ecx(entries):
    """Remove ECX commands from a flat list of {"command": ...} hook entries. Returns how many went."""
    kept = [e for e in entries if not (isinstance(e, dict) and is_ecx_command(e.get("command")))]
    gone = len(entries) - len(kept)
    entries[:] = kept
    return gone


def strip_agy(cfg):
    """~/.gemini/config/hooks.json: {name: {Event: [entries]}}."""
    n = 0
    for name in list(cfg):
        block = cfg[name]
        if not isinstance(block, dict):
            continue
        for event in list(block):
            if isinstance(block[event], list):
                n += drop_ecx(block[event])
                if not block[event]:
                    del block[event]
        if not block:
            del cfg[name]
    return [f"{n} hook{'s' if n != 1 else ''}"] if n else []


def strip_cursor(cfg):
    """~/.cursor/hooks.json: {"version": 1, "hooks": {event: [entries]}}."""
    n = 0
    hooks = cfg.get("hooks")
    if isinstance(hooks, dict):
        emptied = False
        for event in list(hooks):
            if isinstance(hooks[event], list):
                dropped = drop_ecx(hooks[event])
                n += dropped
                if dropped and not hooks[event]:
                    del hooks[event]
                    emptied = True
        if not hooks and emptied:
            del cfg["hooks"]
            if cfg == {"version": 1}:
                cfg.clear()
    return [f"{n} hook{'s' if n != 1 else ''}"] if n else []


def strip_claude(cfg):
    n = strip_hooks(cfg)
    return ([f"{n} hook{'s' if n != 1 else ''}"] if n else []) + strip_other(cfg)


def restore_empty(cfg, path):
    """Put back empty keys the user had before install (from the .ecx-bak copy) that stripping dropped."""
    try:
        with open(path + ".ecx-bak", encoding="utf-8") as f:   # a copy of the settings file, so UTF-8 too
            before = json.load(f)
    except (OSError, ValueError):
        return
    if not isinstance(before, dict):
        return
    for key, value in before.items():
        if isinstance(value, dict) and key not in cfg and all(v in ({}, []) for v in value.values()):
            cfg[key] = value                       # also {} itself, or {"Stop": []}
        elif (value == [] or key == "version") and key not in cfg:   # version: strip_cursor drops Cursor's with the rest
            cfg[key] = value
        elif isinstance(value, dict) and isinstance(cfg.get(key), dict):
            for sub, inner in value.items():
                if inner in ({}, []) and sub not in cfg[key]:
                    cfg[key][sub] = inner


def clean_file(path, strip=strip_claude):
    """Take ECX's entries out of one settings file, keeping everything else in it."""
    if not os.path.exists(path):
        return
    created = os.path.exists(path + ".ecx-new")
    try:
        with open(path, encoding="utf-8") as f:   # settings files are UTF-8, whatever the system's default is
            cfg = json.load(f)
    except ValueError:
        say("x", f"{short(path)} isn't valid JSON, left as is. Remove the ECX entries by hand.")
        return
    if not isinstance(cfg, dict):
        return
    what = ", ".join(strip(cfg))
    if what or created:   # claude leaves these behind, emptied, after the ECX plugin is removed
        for key in ("enabledPlugins", "extraKnownMarketplaces"):
            if cfg.get(key) == {}:
                del cfg[key]
    if what:
        restore_empty(cfg, path)   # also puts those two back if you had them, empty, before
    if created and not cfg:
        if DRY:
            say("-", f"would remove {short(path)} (ECX created it and nothing else is in it)")
            return
        os.remove(path)
        os.remove(path + ".ecx-new")
        say("-", f"removed {short(path)} (ECX created it and nothing else is in it)")
        return
    if not what:
        return
    if DRY:
        say("~", f"would take out of {short(path)}: {what}")
        return
    if not os.access(path, os.W_OK):
        say("x", f"can't write to {short(path)}, left as is. Remove the ECX entries by hand: {what}")
        return
    with open(path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)
        f.write("\n")
    if created:
        os.remove(path + ".ecx-new")          # it holds your own settings now: it stays
    say("~", f"took out of {short(path)}: {what}")


def is_link(path):
    """A symlink, or a directory junction (what install.py makes on Windows when symlinks aren't allowed)."""
    if os.path.islink(path):
        return True
    try:
        return os.lstat(path).st_reparse_tag == stat.IO_REPARSE_TAG_MOUNT_POINT
    except (OSError, AttributeError):   # missing, or not Windows
        return False


def points_into_ecx(link):
    if not is_link(link):
        return False
    raw = os.readlink(link)
    if raw.startswith("\\\\?\\"):   # Windows reports links with a \\?\\ prefix
        raw = raw[4:]
    target = os.path.normcase(os.path.abspath(raw))
    homes = {os.path.normcase(os.path.abspath(os.path.join(ECX, *parts)))
             for parts in ecx_legacy.SKILL_HOMES}
    return os.path.dirname(target) in homes


def remove_link(link):
    if os.name == "nt" and os.path.isdir(link):
        os.rmdir(link)   # directory symlinks and junctions on Windows are removed with rmdir
    else:
        os.unlink(link)


def remove_cron(vault):
    """The nightly search and staleness jobs older versions added for this vault."""
    if not shutil.which("crontab"):
        return
    cur = install.read_crontab()
    if not cur:
        return
    kept = []
    for raw in cur.splitlines(keepends=True):
        line = raw.rstrip("\r\n")
        if ecx_legacy.is_retired_cron(line, ECX, vault):
            say("-", f"{'would remove' if DRY else 'removing'} crontab line: {line}")
            continue
        kept.append(raw)
    updated = "".join(kept)
    if not DRY and updated != cur:
        install.write_crontab(cur, updated)


def remove_tree(path, what):
    if not os.path.isdir(path):
        return
    if DRY:
        say("-", f"would remove {what} {short(path)}")
        return
    shutil.rmtree(path, ignore_errors=True)
    say("-", f"removed {what} {short(path)}")


def remove_advanced(vault):
    """This vault's advanced search index, and the venv and logs when ECX made the venv and no
    other vault still uses advanced search. Notes in the vault are never touched."""
    state = ecx_qmd.vault_state(HOME, vault) or {}
    remove_tree(ecx_advanced.index_dir(HOME, vault), "the advanced search index")
    if "advanced" not in state:
        return
    others = [v for v, e in ecx_qmd.load_state(HOME).items() if v != vault and isinstance(e, dict) and "advanced" in e]
    if others:
        say("i", f"{short(ecx_advanced.venv_dir(HOME))} stays: another vault still uses advanced search")
        return
    if state["advanced"].get("venv_created"):
        remove_tree(ecx_advanced.venv_dir(HOME), "the advanced search environment")
    else:
        say("i", f"{short(ecx_advanced.venv_dir(HOME))} stays: it was there before ECX")
    for log in (ecx_advanced.index_log(HOME), ecx_advanced.install_log(HOME)):
        if os.path.isfile(log):
            if not DRY:
                os.remove(log)
            say("-", f"{'would remove' if DRY else 'removed'} {short(log)}")


def remove_search(vault):
    """Codex's qmd and advanced search blocks (only the blocks install appended), the advanced
    search data and the ecx-vault collection, for a vault that had search on. qmd and Ollama
    themselves are never uninstalled."""
    tpath = os.path.join(HOME, ".codex", "config.toml")
    if os.path.isfile(tpath):
        with open(tpath, encoding="utf-8") as f:
            text = f.read()
        new = ecx_advanced.codex_remove(ecx_qmd.codex_remove(text))
        if new != text:
            created = os.path.exists(tpath + ".ecx-new")
            if DRY:
                say("~", f"would take the ECX search servers out of {short(tpath)}")
            elif created and not new.strip():
                os.remove(tpath)
                os.remove(tpath + ".ecx-new")
                say("-", f"removed {short(tpath)} (ECX created it and nothing else is in it)")
            else:
                with open(tpath, "w", encoding="utf-8") as f:
                    f.write(new)
                say("~", f"took the ECX search servers out of {short(tpath)}")
    remove_advanced(vault)
    if ecx_qmd.vault_state(HOME, vault) is None:
        return
    qmd = shutil.which("qmd")
    if qmd:
        if DRY:
            say("-", f"would remove the qmd collection {ecx_qmd.COLLECTION} (qmd itself stays installed)")
        elif ecx_qmd.has_collection(qmd):
            r = subprocess.run([qmd, "collection", "remove", ecx_qmd.COLLECTION], capture_output=True, text=True)
            if r.returncode == 0:
                say("-", f"removed the qmd collection {ecx_qmd.COLLECTION} (qmd itself stays installed)")
            else:
                say("x", f"qmd could not remove the collection {ecx_qmd.COLLECTION}: run qmd collection remove {ecx_qmd.COLLECTION}")
    if not DRY:
        ecx_qmd.save_state(HOME, vault, None)


def settings_paths(vault):
    return [os.path.join(HOME, ".claude", "settings.json"), os.path.join(HOME, ".codex", "hooks.json"),
            os.path.join(vault, ".claude", "settings.json"), os.path.join(vault, ".codex", "hooks.json")]


def clean_settings(vault):
    """Every ECX hook, the status line and the env values, from the four settings files."""
    for path in settings_paths(vault):
        clean_file(path)


def strip_phone(cfg):
    n = strip_hooks(cfg, is_phone_sync)
    return [f"{n} phone sync hook{'s' if n != 1 else ''}"] if n else []


def remove_phone(vault):
    """Only the phone sync hooks. The vault's git repo, its GitHub remote and the inbox
    auto-merge workflow are the user's and stay."""
    for path in (os.path.join(vault, ".claude", "settings.json"), os.path.join(vault, ".codex", "hooks.json")):
        clean_file(path, strip_phone)
    say("i", "kept the vault's git repo, its GitHub repo and .github/workflows/inbox-automerge.yml")


def remove_vault_mcp(vault, legacy=True):
    """The qmd and advanced search entries ECX added to the vault's .mcp.json (and with legacy,
    the retired search servers)."""
    search = ecx_qmd.vault_state(HOME, vault) or {}
    added_qmd = bool(search.get("mcp_json"))
    added_adv = bool((search.get("advanced") or {}).get("mcp_json"))
    adv_reg = ecx_advanced.registration(HOME, vault, ECX)
    clean_file(os.path.join(vault, ".mcp.json"),
               lambda cfg: (ecx_legacy.strip_search(cfg, HOME, vault) if legacy else [])
               + (ecx_qmd.mcp_strip(cfg) if added_qmd else [])
               + (ecx_advanced.mcp_strip(cfg, adv_reg) if added_adv else []))


def is_reindex(command):
    return "scripts/ecx_advanced.py" in str(command or "").replace("\\", "/")


def strip_reindex(cfg):
    n = strip_hooks(cfg, is_reindex)
    return ["advanced search re-index hook"] if n else []


def remove_mcp(vault):
    """ecx-memory, from every client it is registered in for this vault."""
    for path in ecx_mcp.client_paths(HOME):
        clean_file(path, lambda cfg: ecx_mcp.strip(cfg, ECX, vault))


def remove_agy():
    clean_file(os.path.join(HOME, ".gemini", "config", "hooks.json"), strip_agy)


def remove_cursor():
    clean_file(os.path.join(HOME, ".cursor", "hooks.json"), strip_cursor)


def remove_bridge(agent, vault):
    """The Copilot CLI, Cline or Amp bridge, or the retired Gemini CLI hook, only when install wrote it."""
    path = ecx_bridges.paths(HOME)[agent]
    spec = ecx_bridges.specs(ECX, install.PY, vault)[agent]
    if agent == "cline":
        ecx_bridges.remove_old_cline(HOME, spec, DRY, say)
    if not path.is_file() or path.is_symlink():
        return
    if agent == "gemini":
        clean_file(str(path), lambda cfg: ["ECX Gemini context hook"] if ecx_bridges.strip_gemini(cfg, ECX, vault) else [])
    elif ecx_bridges.is_ours(agent, path.read_text(encoding="utf-8", errors="replace"), ECX, vault):
        if DRY:
            say("-", f"would remove {path}")
        else:
            path.unlink()
            say("-", f"removed {path}")


def opencode_plugin():
    return os.path.join(HOME, ".config", "opencode", "plugin", "ecx.js")


def is_ecx_opencode(path):
    if not os.path.isfile(path):
        return False
    with open(path, errors="replace") as f:
        return "ECX for OpenCode" in f.read()


def remove_opencode():
    plugin = opencode_plugin()
    if is_ecx_opencode(plugin):
        if DRY:
            say("-", f"would remove {short(plugin)}")
        else:
            os.remove(plugin)
            say("-", f"removed {short(plugin)}")


def remove_skill_links():
    """Skill links that point into this repo."""
    for target in SKILL_DIRS:
        if not os.path.isdir(target):
            continue
        ecx_links = [os.path.join(target, name) for name in sorted(os.listdir(target))
                     if points_into_ecx(os.path.join(target, name))]
        if DRY:
            for link in ecx_links:
                say("-", f"would remove link {short(link)}")
        else:
            for link in ecx_links:
                remove_link(link)
        say("-", f"{len(ecx_links)} skill links {'would be ' if DRY else ''}removed from {short(target)}")


PERSONAL_OS = "ecx-personal-os"


def link_target(link):
    raw = os.readlink(link)
    if raw.startswith("\\\\?\\"):   # Windows reports links with a \\?\ prefix
        raw = raw[4:]
    return os.path.abspath(os.path.join(os.path.dirname(link), raw))


def personal_os_links():
    """Skill links that point into an ecx-personal-os checkout. Folders and other links are never listed."""
    out = []
    for d in SKILL_DIRS:
        if not os.path.isdir(d):
            continue
        for name in sorted(os.listdir(d)):
            path = os.path.join(d, name)
            try:
                if is_link(path) and {PERSONAL_OS, PERSONAL_OS + "-main"} & set(link_target(path).split(os.sep)):   # -main: GitHub's ZIP
                    out.append(path)
            except OSError:
                continue
    return out


def remove_personal_os():
    for link in personal_os_links():
        if DRY:
            say("-", f"would remove link {short(link)}")
        else:
            remove_link(link)
            say("-", f"removed link {short(link)}")


def remove_search_part(vault):
    remove_vault_mcp(vault, legacy=False)
    clean_file(os.path.join(vault, ".claude", "settings.json"), strip_reindex)
    remove_search(vault)


def wake_module():
    import importlib.util
    spec = importlib.util.spec_from_file_location("ecx_wake", os.path.join(ECX, "agent-sync", "wake.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def remove_wake(vault=None):
    """The background service that wakes Claude or Codex when agent mail needs a reply."""
    wake = wake_module()
    if not wake.installed() and not wake.old_alarm_installed():
        return
    if DRY:
        say("-", "would stop the wake service and remove its launchd/systemd file")
        return
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()):
        wake.service_off()
    say("-", "stopped the wake service and removed its launchd/systemd file")


# What ecx_setup.py remove --part can take out on its own. claude, codex and the core go only
# with the full uninstall, because everything else is built on them.
OPTIONAL_AGENTS = ("agy", "opencode", "cursor", "copilot", "cline", "amp")
PARTS = {
    "agy": lambda vault: remove_agy(),
    "cursor": lambda vault: remove_cursor(),
    "opencode": lambda vault: remove_opencode(),
    "copilot": lambda vault: remove_bridge("copilot", vault),
    "cline": lambda vault: remove_bridge("cline", vault),
    "amp": lambda vault: remove_bridge("amp", vault),
    "search": remove_search_part,
    "phone": remove_phone,
    "mcp": remove_mcp,
    "wake": remove_wake,
    "personal_os": lambda vault: remove_personal_os(),
    # one part per curated skill pack: its links and its checkout in ~/.ecx/packs
    **{f"pack:{p['id']}": (lambda vault, pid=p["id"]: ecx_packs.remove(pid, HOME, DRY, say)) for p in ecx_packs.PACKS},
}


def remove_part(part, vault):
    PARTS[part](vault)


def main():
    ap = argparse.ArgumentParser()
    last = ecx_inventory.last_install(HOME)[0]
    ap.add_argument("--vault", default=last or os.path.join(HOME, "vault"), help="default: the vault you installed ECX for")
    ap.add_argument("--dry-run", action="store_true",
                    help="print every change it would make, and change nothing")
    a = ap.parse_args()
    global DRY
    DRY = a.dry_run
    vault = os.path.realpath(os.path.expanduser(a.vault))

    print(f"\nECX: uninstalling\n  vault: {vault}\n")
    if DRY:
        print("  DRY RUN: nothing below is changed on disk.\n")

    remove_cron(vault)
    remove_wake(vault)

    # 1. Settings files: only ECX's own entries come out. The plugin goes first: claude edits
    #    ~/.claude/settings.json to remove it, and the cleanup below then sees the result.
    print("Settings")
    ecx_plugin.unregister(DRY, say)
    clean_settings(vault)
    remove_vault_mcp(vault)
    remove_search(vault)
    remove_mcp(vault)

    # 2. Antigravity, Cursor and OpenCode bridges
    remove_agy()
    remove_cursor()
    for agent in ecx_bridges.paths(HOME):
        remove_bridge(agent, vault)
    remove_opencode()

    # 3. Skill links that point into this repo
    print("Skills")
    remove_skill_links()
    ecx_packs.remove_all(HOME, DRY, say)
    if last and os.path.realpath(last) != vault and any(
            is_ecx_command(c) for p in settings_paths(last)[2:] for c in hook_commands(p)):
        say("!", f"ECX is still set up in {short(last)}: run "
                 + ecx_inventory.pasteable(os.path.join(ECX, "install.sh"), "--uninstall", "--vault", last))

    if DRY:
        print("\nDry run finished. Nothing was changed. Re-run without --dry-run to apply.\n")
        return
    print("\nDone. Your own settings, files and skills were not touched. "
          "Your pre-ECX settings are still saved next to each file as *.ecx-bak.\n")


if __name__ == "__main__":
    main()
