#!/usr/bin/env python3
"""ECX uninstaller. Removes these ECX integrations while leaving vault data in place:

  - the ECX hooks in ~/.claude/settings.json, ~/.codex/hooks.json and the vault's
    .claude/settings.json and .codex/hooks.json
  - the ECX status line and the vault env values ECX set
  - pieces older versions installed: the vault search MCP servers, the nightly jobs,
    retired hooks and the personal OS pack's skill links
  - qmd search (--with-search): the qmd MCP entries ECX added (the vault's .mcp.json and its
    block in ~/.codex/config.toml) and the ecx-vault collection. qmd itself stays installed.
  - the Antigravity, Cursor and OpenCode bridges (--with-agy / --with-cursor / --with-opencode)
  - settings files ECX created from nothing, once nothing else is left in them
  - the skill links that point into this repo (skills you added yourself stay)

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
    from . import ecx_legacy, ecx_mcp, ecx_qmd, install
else:
    import ecx_legacy
    import ecx_mcp
    import ecx_qmd
    import install

ECX = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.expanduser("~")
SKILL_DIRS = [os.path.join(HOME, ".claude", "skills"), os.path.join(HOME, ".agents", "skills")]
SCRIPT_DIRS = ("hooks", "scripts", "agent-sync", "memory", "phone-vault", "statusline")
ENV_KEYS = ("ECX_VAULT", "ECX_DATA", "AGENT_SYNC_USER")
DRY = False   # set by --dry-run: report every change, make none

if __package__:
    from . import ecx_bridges
else:
    import ecx_bridges


def say(sym, msg):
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
    """True for a hook command that runs one of ECX's scripts, wherever ECX was installed from."""
    return any(f"{m.group(1)}/{m.group(2)}" in SCRIPTS for m in SCRIPT_RX.finditer(command or ""))


def strip_hooks(cfg):
    """Remove ECX's hook entries; drop groups and events they leave empty. Returns how many went."""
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
            entries = g.get("hooks", []) if isinstance(g, dict) else []
            kept = [h for h in entries if not (isinstance(h, dict) and is_ecx_command(h.get("command")))]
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


def strip_other(cfg):
    """Remove the status line and env values ECX added. Returns a list of what went."""
    gone = []
    line = cfg.get("statusLine")
    if isinstance(line, dict) and "statusline/statusline.sh" in str(line.get("command", "")).replace("\\", "/"):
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
        elif value == [] and key not in cfg:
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
    if what:
        restore_empty(cfg, path)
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


def remove_search(vault):
    """Codex's qmd block (only the exact block install appended) and the ecx-vault collection,
    for a vault that had search on. qmd itself is never uninstalled."""
    tpath = os.path.join(HOME, ".codex", "config.toml")
    if os.path.isfile(tpath):
        with open(tpath, encoding="utf-8") as f:
            text = f.read()
        new = ecx_qmd.codex_remove(text)
        if new != text:
            created = os.path.exists(tpath + ".ecx-new")
            if DRY:
                say("~", f"would take the qmd search server out of {short(tpath)}")
            elif created and not new.strip():
                os.remove(tpath)
                os.remove(tpath + ".ecx-new")
                say("-", f"removed {short(tpath)} (ECX created it and nothing else is in it)")
            else:
                with open(tpath, "w", encoding="utf-8") as f:
                    f.write(new)
                say("~", f"took the qmd search server out of {short(tpath)}")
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vault", default=os.path.join(HOME, "vault"))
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

    # 1. Settings files: only ECX's own entries come out
    print("Settings")
    for path in (os.path.join(HOME, ".claude", "settings.json"), os.path.join(HOME, ".codex", "hooks.json"),
                 os.path.join(vault, ".claude", "settings.json"), os.path.join(vault, ".codex", "hooks.json")):
        clean_file(path)
    added_qmd = bool((ecx_qmd.vault_state(HOME, vault) or {}).get("mcp_json"))
    clean_file(os.path.join(vault, ".mcp.json"), lambda cfg: ecx_legacy.strip_search(cfg, HOME, vault)
               + (ecx_qmd.mcp_strip(cfg) if added_qmd else []))
    remove_search(vault)

    expected_mcp = ecx_mcp.registration(ECX, install.PY, vault)
    for path in ecx_mcp.client_paths(HOME):
        clean_file(path, lambda cfg: ecx_mcp.strip(cfg, expected_mcp))

    # 2. Antigravity, Cursor and OpenCode bridges
    clean_file(os.path.join(HOME, ".gemini", "config", "hooks.json"), strip_agy)
    clean_file(os.path.join(HOME, ".cursor", "hooks.json"), strip_cursor)
    for agent, path in ecx_bridges.paths(HOME).items():
        if not path.is_file() or path.is_symlink():
            continue
        spec = ecx_bridges.specs(ECX, install.PY, vault)[agent]
        if agent == "gemini":
            def strip_gemini(cfg):
                hooks = cfg.get("hooks")
                starts = hooks.get("SessionStart") if isinstance(hooks, dict) else None
                if not isinstance(starts, list) or spec not in starts:
                    return []
                starts.remove(spec)
                if not starts:
                    del hooks["SessionStart"]
                if not hooks:
                    del cfg["hooks"]
                return ["ECX Gemini context hook"]

            clean_file(str(path), strip_gemini)
        elif path.read_text(encoding="utf-8", errors="replace") == spec:
            if DRY:
                say("-", f"would remove {path}")
            else:
                path.unlink()
                say("-", f"removed {path}")

    plugin = os.path.join(HOME, ".config", "opencode", "plugin", "ecx.js")
    if os.path.isfile(plugin) and "ECX for OpenCode" in open(plugin, errors="replace").read():
        if DRY:
            say("-", f"would remove {short(plugin)}")
        else:
            os.remove(plugin)
            say("-", f"removed {short(plugin)}")

    # 3. Skill links that point into this repo
    print("Skills")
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

    if DRY:
        print("\nDry run finished. Nothing was changed. Re-run without --dry-run to apply.\n")
        return
    print("\nDone. Your own settings, files and skills were not touched. "
          "Your pre-ECX settings are still saved next to each file as *.ecx-bak.\n")


if __name__ == "__main__":
    main()
