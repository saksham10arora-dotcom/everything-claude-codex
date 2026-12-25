# Bug hunt: install, update, doctor, uninstall

Branch `fix/launch-install-bughunt`, 25 and 26 December 2026. Ranked by how much a new user would be hurt.

Full suite on the final code: 566 tests, 0 failures, 20 skipped (Python 3.13, macOS). Before the changes: 543 tests, 0 failures, 20 skipped. The four new test files also pass on Python 3.9.6 (23 tests). `ruff check .` is clean. shellcheck is not installed on this Mac, so the `install.sh` changes are not linted. Nothing was run on Windows or Linux.

## Fixed

### 1. Critical: install and uninstall removed the user's own hooks and status line
- **Reproduce:** have your own `~/.claude/hooks/notify_done.py`, `guard_dangerous.py`, `tests_before_done.py` or `~/.claude/statusline/statusline.sh` in `~/.claude/settings.json`. Install replaced your quoted hook command with ECX's, and deleted hooks named like retired ECX ones (`auto_allow_reads.py`, `ai_tell_guard.sh`). Uninstall then deleted the rest and your status line.
- **Cause:** ECX's hooks were recognised by folder and file name only.
- **Fix:** the script must be inside an ECX checkout, or in a folder that no longer exists (ECX was moved or deleted).
- **Commit:** ead3772. **Test:** `tests/test_own_hooks_kept.py`

### 2. High: doctor raised false alarms on healthy installs
- **Reproduce:** `./install.sh --core` with Claude Code installed, then `ecx doctor`: 5 failures, repeated at every session start. The same with `--no-claude` or `--no-codex` when the vault already had its own `.claude/settings.json` or `.codex/hooks.json` (up to 10 failures).
- **Fix:** install records what it left out in `~/.agent-sync/config.json`, and doctor reads it.
- **Commit:** 6a094d9. **Test:** `tests/test_doctor_truth.py` (`test_no_false_alarm_for_any_size_of_install`)

### 3. High: `ecx doctor` from the README checked the wrong folder
- **Reproduce:** follow the README, answer the first question with anything but `~/vault`, run `~/ecx/bin/ecx doctor`: 6 failures. The printed fix, run as is, set up a second vault in `~/vault`.
- **Fix:** doctor, uninstall and a re-run default to the vault of the last install.
- **Commit:** b6d568e. **Test:** `tests/test_remembered_install.py` (`test_doctor_checks_the_vault_you_installed`)

### 4. High: uninstall without `--vault` left the vault's hooks running and said "Done"
- **Reproduce:** install into `~/notes`, run `./install.sh --uninstall`. The hooks in `~/notes/.claude` and `~/notes/.codex` stayed.
- **Fix:** same default as above. With a mistyped `--vault`, uninstall now names the vault that still has ECX and prints the command for it.
- **Commit:** b6d568e. **Test:** `test_uninstall_cleans_the_vault_you_installed`, `test_uninstall_of_another_folder_says_where_ecx_still_is`

### 5. High: doctor said hooks were fine when they could not run
- **Reproduce:** move or delete the ECX folder or one hook script, remove the Python that Codex's hooks use, or set `disableAllHooks`. Doctor showed a tick for each. With `"hooks": null` or `[]` in a settings file it crashed, and the session-start check crashed silently.
- **Fix:** doctor checks that the script and Python exist, reports `disableAllHooks`, and reads odd files without crashing.
- **Commit:** 6a094d9. **Test:** `tests/test_doctor_truth.py`

### 6. High: install crashed halfway on settings it could not merge into
- **Reproduce:** put `"hooks": null`, `[]` or `"env": null` in a settings file, make `~/.claude/settings.json` read only, or have a comment in `~/.cursor/hooks.json` with `--with-cursor`. Python traceback, with some files already written. Uninstall crashed on some of these too.
- **Fix:** every file is checked before the first change, and the message names the file and the reason. Uninstall skips what it can't edit and finishes the rest.
- **Commit:** 4e3b7a4. **Test:** `tests/test_odd_settings_files.py`

### 7. Medium: a folder dragged into the terminal made a wrong vault
- **Reproduce:** drag a folder with a space, or an iCloud folder, onto the vault question. The backslashes became part of the folder name. With quotes, or with a plain `notes`, the vault was created inside the ECX git checkout.
- **Fix:** `install.sh` cleans the answer. A plain name means a folder in your home, and `--vault notes` is relative to where you are.
- **Commit:** b6d568e. **Test:** `test_a_folder_dragged_into_the_terminal`, `test_a_relative_vault_is_never_put_inside_ecx`

### 8. Medium: a renamed vault warned at every session, for good
- **Reproduce:** install, rename the vault folder, install for the new name. A second doctor hook kept checking the old folder ("6 things to fix") in Claude Code and Codex, and the agent mail log stayed set to the old folder.
- **Fix:** the hook and the log path follow the vault.
- **Commit:** b6d568e. **Test:** `test_a_moved_vault_is_followed`

### 9. Medium: a re-run changed the user's name
- **Reproduce:** install as Ada, then run `./install.sh --vault <same> --with-cursor`. The name became the login name. Pressing Enter at the questions gave "me" and `~/vault`.
- **Fix:** the last name and vault are the defaults.
- **Commit:** b6d568e. **Test:** `test_a_rerun_keeps_your_vault_and_name`, `test_enter_on_a_rerun_keeps_your_vault_and_name`

### 10. Low: printed commands could not be pasted
- **Reproduce:** install into a folder with a space. The "Check everything any time" command was not quoted, and doctor's fix was only `run scripts/install.py`.
- **Fix:** both are full, quoted commands.
- **Commits:** b6d568e, 6a094d9. **Test:** `test_the_printed_doctor_command_can_be_pasted`, `test_a_hook_whose_script_is_gone_fails`

### 11. Low: uninstall dropped `"version": 1` from the user's own `~/.cursor/hooks.json`
- **Commit:** 4e3b7a4. **Test:** `test_cursor_keeps_its_version`

## Found, not fixed

Seen in a run:
- **Medium:** doctor does not notice when these go missing: the Cursor and Antigravity hooks, the qmd entry in `.mcp.json`, the phone sync script, the wake service file, the status line script, Codex's skill links, `AGENTS.md`, the session summary hook, Codex's own doctor hook. The README says doctor checks "every part".
- **Medium:** uninstalling one vault removes the global hooks (the danger guard included) that a second vault still uses.
- **Low:** installing from a new ECX folder while the old one still exists leaves the status line and skill links on the old folder. They break when the old folder is deleted. Uninstall from the new folder leaves those skill links.
- **Low:** settings are rewritten with two-space indents, and Hindi or other non-English text becomes `\u` codes. The content is the same, the bytes are not.
- **Low:** an empty (0 byte) settings file is refused instead of being treated as empty.
- **Low:** uninstall leaves `~/.agent-sync/config.json` and its `.ecx-new` marker.

From reading the code, not reproduced:
- Settings are written in place, so a full disk or a kill at that moment could cut a file short.
- `.ecx-bak` is made once. Install, uninstall, edit, install again: the backup is still the first one.
- `CLAUDE_CONFIG_DIR` and `CODEX_HOME` are ignored.

Limits of the fixes:
- A hook of yours with an ECX script's name, in a folder that is missing at that moment (an unplugged drive), still counts as ECX's.
- A `--core` install made before this branch keeps its false alarms until install is run once more.

## Tested and fine
- Your own hooks before, between and after ECX's, in the same group and event, and added after install: identical after uninstall.
- Upgrades from v1.0.0, v1.1.0 and v2.0.0, in the same folder and into a new one: no duplicate hooks, retired hooks removed, your cron line, hooks and `.mcp.json` kept, a second run adds nothing, and the user's settings are the same after uninstall.
- Not JSON (comments, trailing comma, empty, BOM): refused with nothing changed.
- 15 flag sets, with and without a (fake) `claude` command and with and without existing vault settings: installed and uninstalled without a crash. That includes `--core`, `--no-claude`, `--no-codex`, each `--with-*` group alone, and nearly all together.
- `--dry-run` with every bridge, search, phone and wake: no ECX file written.

## Not reached
- Killing an install partway through, and rolling back to an older version.
- A full install into a vault or home with quotes or Hindi in its name (only the question in `install.sh` was tested with those), symlinked settings files, no git, and `HOME` with a trailing slash.
- `--with-packs`, the real `claude plugin` commands, and the desktop app's own Remove button (it shares `uninstall.py`).
- `CHANGELOG.md` has no entries for these fixes yet.

## Safety
Every install, uninstall and doctor run used a throwaway home. One early run of the first new test file used the normal `PATH`, so it read the real crontab with `crontab -l`; it wrote nothing. After that, a fake `crontab` and `launchctl` came first. The checksums of the real `~/.claude/settings.json` and `~/.codex/hooks.json` match before and after.
