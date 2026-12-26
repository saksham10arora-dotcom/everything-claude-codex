#!/usr/bin/env python3
"""Stop hook: desktop notification when a reply that took a while is done
(idea from affaan-m/ECC, rewritten small). Quick replies stay silent.
macOS uses osascript; Linux uses notify-send when it's installed; Windows
shows a toast through PowerShell (built in, nothing to install).
"""
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone

MIN_SECONDS = 45
TAIL = 2_000_000

# Windows toast. The text arrives in environment variables and is read here as
# data, never pasted into the script, so quotes, $ and backticks are harmless.
# This is Windows PowerShell 5.1 (powershell.exe), which ships with Windows 10
# and 11 and can load the Windows.UI.Notifications API.
WINDOWS_TOAST_PS = (
    "[Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null;"
    "$x = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02);"
    "$t = $x.GetElementsByTagName('text');"
    "$t.Item(0).AppendChild($x.CreateTextNode($env:ECX_TOAST_TITLE)) | Out-Null;"
    "$t.Item(1).AppendChild($x.CreateTextNode($env:ECX_TOAST_BODY)) | Out-Null;"
    "$n = [Windows.UI.Notifications.ToastNotification]::new($x);"
    "[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("
    "'{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\\WindowsPowerShell\\v1.0\\powershell.exe').Show($n)"
)


# Full path, so a powershell.exe in the current folder is never started instead
# (with a bare name, Windows looks in the current folder before System32).
POWERSHELL = os.environ.get("SystemRoot", r"C:\Windows") + r"\System32\WindowsPowerShell\v1.0\powershell.exe"


def parse_quiet_hours(value):
    """'23-7' -> (23, 7). Hours are 0-23; the window is start-inclusive, end-exclusive
    and may wrap past midnight. Unset or invalid values return None (never raise)."""
    m = re.fullmatch(r"\s*(\d{1,2})\s*-\s*(\d{1,2})\s*", value or "")
    if not m:
        return None
    start, end = int(m.group(1)), int(m.group(2))
    if start > 23 or end > 23:
        return None
    return start, end


def in_quiet_hours(value, now):
    window = parse_quiet_hours(value)
    if not window:
        return False
    start, end = window
    if start <= end:
        return start <= now.hour < end
    return now.hour >= start or now.hour < end  # wraps past midnight


def tail_entries(path):
    start = max(0, os.path.getsize(path) - TAIL)
    with open(path, "rb") as f:
        f.seek(start)
        lines = f.read().splitlines()
    if start:
        lines = lines[1:]                     # we landed mid-line: drop the partial one
    out = []
    for raw in lines:
        try:
            out.append(json.loads(raw))
        except Exception:
            pass
    return out


def text_of(content):
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(b.get("text", "") for b in content if isinstance(b, dict) and b.get("type") == "text")
    return ""


def main():
    hook = json.loads(sys.stdin.buffer.read().decode("utf-8", "replace"))   # UTF-8; Windows reads a pipe as cp1252
    entries = tail_entries(hook["transcript_path"])
    started, reply = None, ""
    for e in entries:
        if e.get("isSidechain") or e.get("isMeta"):
            continue
        content = (e.get("message") or {}).get("content")
        if e.get("type") == "user":
            text = text_of(content)
            has_image = isinstance(content, list) and any(
                isinstance(block, dict) and block.get("type") == "image"
                for block in content
            )
            if (
                not text.lstrip().startswith("[Request interrupted by user")
                and not text.lstrip().startswith("<")
                and (text or has_image)
            ):
                started, reply = e.get("timestamp"), ""
        elif e.get("type") == "assistant":
            reply = text_of(content) or reply
    if not started:
        return
    t0 = datetime.fromisoformat(started.replace("Z", "+00:00"))
    secs = (datetime.now(timezone.utc) - t0).total_seconds()
    if secs < MIN_SECONDS:
        return
    if in_quiet_hours(os.environ.get("ECX_QUIET_HOURS"), datetime.now()):
        return
    project = os.path.basename((hook.get("cwd") or "").rstrip("/")) or "Claude"
    body = " ".join(reply.split())[:140] or "Done"
    mins = f"{int(secs // 60)}m {int(secs % 60)}s" if secs >= 60 else f"{int(secs)}s"
    notify("Claude done · " + project, "took " + mins, body)


def notify(title, subtitle, body):
    if sys.platform == "darwin":
        def q(s):   # AppleScript strings take \" and \\ but not \uXXXX: a "·" escaped that way won't compile
            return json.dumps(s, ensure_ascii=False)
        script = f"display notification {q(body)} with title {q(title)} subtitle {q(subtitle)}"
        subprocess.run(["osascript", "-e", script], timeout=5, capture_output=True)
    elif sys.platform.startswith("linux") and shutil.which("notify-send"):
        subprocess.run(["notify-send", title, f"{subtitle}: {body}"], timeout=5, capture_output=True)
    elif sys.platform == "win32":
        # PowerShell takes a few hundred ms to start: launch it and don't wait.
        env = dict(os.environ, ECX_TOAST_TITLE=title, ECX_TOAST_BODY=f"{subtitle}: {body}")
        subprocess.Popen(
            [POWERSHELL, "-NoProfile", "-NonInteractive", "-WindowStyle", "Hidden",
             "-Command", WINDOWS_TOAST_PS],
            env=env,
            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )


if __name__ == "__main__":
    try:
        main()
    except Exception:
        pass
    sys.exit(0)
