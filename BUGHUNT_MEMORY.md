# Bug hunt: memory, agent-sync, hooks, guard, phone sync, status line

Branch `fix/launch-memory-guard-bughunt`, 25 to 26 Dec 2026. Nothing is pushed.

Full suite at `4d5d5fc`: 590 tests run, 0 failed, 20 skipped (Python 3.13). `ruff check .` passes. The new test files for memory, agent-sync, guard and status line also passed on Python 3.9.6 while they were being written. `shellcheck` is not installed here, so the shell scripts were not linted.

Run against the old code, 36 of the 57 tests in the six test files fail, covering every row below except 2, which only shows once bug 1 is fixed (seen failing at that point), and the parts the table marks as not reproduced or not tested.

## Fixed, worst first

| # | What the user saw | How to reproduce on main | Fix | Commit | Test |
|---|---|---|---|---|---|
| 1 | **The summary from `/compact` was never saved to `hot.md`.** Claude Code sends it as `compact_summary` ([docs](https://code.claude.com/docs/en/hooks)); the hook read `summary`, and the old tests sent `summary` too | Pipe the documented PostCompact JSON into `memory/update_hot.py`: `hot.md` does not change | Read `compact_summary`, keep `summary` as a fallback | d849888 | `test_update_hot_safety`: reads_the_field_claude_code_sends |
| 2 | **A full disk or a crash during `/compact` could empty `hot.md`.** Hidden by bug 1 until now | Make the write fail after the file is opened: the file is left empty | Write a copy, then swap it in. Links and file mode are kept | d849888 | a_full_disk_never_empties_hot_md, a_linked_hot_md_stays_a_link |
| 3 | **Files you had staged went out with phone sync**, a `.env` included | `git add -f .env`, change a note, run `sync.sh`: the remote has `.env` | The commit names the note paths, so other staged files stay staged | 36d121e | `test_phone_sync_safety`: files_you_staged_yourself |
| 4 | **Mail was marked read without being seen.** Claude Code shows only a 2,000 character preview of hook output over 10,000 characters | Send 12 messages of 2,500 characters, then one prompt: 31,193 characters at once, all marked read | Show what fits (under 10,000), leave the rest unread for the next turn | ba5c4f8 | `test_agent_sync_no_loss`: a_pile_of_mail |
| 5 | **Mail sent after a crash was lost.** It was glued to the half-written line, and reported as sent | Cut the last line of `mail.jsonl`, send again | Start a new line when the file ends in the middle of one | ba5c4f8 | mail_after_a_crash |
| 6 | **Dangerous commands got past the guard** in many spellings: quotes, backslashes, variables, line breaks, options after the path, encoded text, `git -C` | Old guard on the first 332 cases of the new table: 149 wrong, false alarms (bug 7) included | The guard reads a command the way a shell splits it | 5947b77 | `test_guard_cases` |
| 7 | **The guard stopped harmless commands**: a commit message, `grep`, `echo`, comment or note that only mentions `sudo` or a wipe. It blocked this work twice while the tests were being written | `git commit -m "Remove sudo"` asks | Text that nothing runs is left out. If a shell, script or unknown file may run it, it is still checked | 5947b77 | everyday_commands_run, multi_line_commands |
| 8 | **Half of the other agent's message could vanish** from shared context | Append half a transcript line, run the hook, append the rest: the turn is never shown | The saved position stops at the last whole line. Late lines and a clock set back are handled too | ba5c4f8 | a_line_still_being_written, a_line_finished_after_another_chat, a_clock_set_back |
| 9 | **Offline looked like a conflict**: a "Vault sync hit a conflict" notification after every reply | Point `origin` at an address that does not answer | Fetch first. If that fails, write one log line and try again next time | 36d121e | offline_is_not_reported_as_a_conflict |
| 10 | **A renamed vault made agents send mail twice.** The mail was saved, but the command crashed on the missing chat file | Set `chat_md` to a missing folder, send: exit 1 | The message counts as sent, with a note about the chat file | ba5c4f8 | mail_is_reported_sent |
| 11 | **One damaged line stopped all agent mail** (time without a zone, a body that is not text, half an emoji) | Add such a row to `mail.jsonl` | Skip rows of the wrong type; print half characters as `?` | ba5c4f8 | a_damaged_line, half_an_emoji |
| 12 | **New mail stayed hidden after `mail.jsonl` was cleared**, until ids passed the old read marker | Read 3 messages, delete the file, send one with `--no-reply` | New ids start after the read marker | ba5c4f8 | mail_sent_after_the_mailbox_was_cleared |
| 13 | **Mail over 4,000 characters was cut without a word** | Send 8,000 characters | It says how much is missing and where the whole message is | ba5c4f8 | long_mail_says_where_the_rest_is |
| 14 | **Every call to a server named `obsidian` or `screenpipe` was refused** when the port on the maintainer's setup was closed | Call an `obsidian` MCP tool with nothing on port 22360 | Look for the app only in the 10 minutes after a failed call | f0c186b | `test_hooks_odd_input`: a_server_that_only_shares_a_name |
| 15 | **Claude's memory never reached the phone without `rsync`** (Git Bash on Windows) | Make `rsync` fail | A plain copy when `rsync` fails | 36d121e | memory_reaches_the_phone_without_rsync |
| 16 | **Tests before done missed edits to new files with non-English names** | Edit an untracked `नया कोड.py`: same fingerprint | Ask git for raw names (`-z`) | f0c186b | an_edit_to_a_new_file_with_a_hindi_name |
| 17 | `/compact`: bytes that are not UTF-8 were replaced in `hot.md`, a summary quoting the marker left text behind, a moved vault was created again, odd input crashed the hook | See the tests | Same commit as 1 | d849888 | the other tests in `test_update_hot_safety` |
| 18 | Phone sync stashed and restored uncommitted work on every run, which unstaged files | Stage a change to a tracked file, run `sync.sh` | Rebase only when the phone sent something new | 36d121e | files_you_staged_yourself |
| 19 | Two chats marking mail read at once could move the marker back; both also used one temp file. The temp file clash was seen in the code, not reproduced | See the test | Lock the marker, one temp file per process | ba5c4f8 | the_read_marker_never_moves_back |
| 20 | `--to Codex` was sent and never delivered | Send to `Codex` | Agent names work in any case | ba5c4f8 | agent_names_work_in_any_case |
| 21 | The status line started Python three times: 118 ms, now 49 ms (median of 15). It said "from Codex" for everyone's mail and read only the first line of its input | Time it; send mail from Cursor | One Python start, the real sender, any JSON layout | 4c60db1 | `test_statusline` |
| 22 | A big old chat that was opened again was read from the start inside the hook | See the test | Read at most the last 3 MB | ba5c4f8 | a_big_old_chat |
| 23 | The guard's log could keep GitLab, Stripe, Hugging Face, npm and Google keys, `Authorization: token x` and private keys. Other accounts could read the file (mode not covered by a test) | See the test | Masked; new logs are readable by you only | 5947b77 | the_log_hides_more_kinds_of_keys |
| 24 | A typo in `AGENT_SYNC_SEND_LIMIT`, `ECX_TEST_MAX_TRIES` or `ECX_TEST_TIMEOUT` crashed the hook; a session id with `../` in it wrote outside the usage folder | See the tests | Use the default; use only the last part of the id | f0c186b | a_wrong_number_in_a_setting, a_session_id_never_leads_out |

## The guard rewrite

- It is large: `guard_dangerous.py` went from 251 to about 700 lines. Please review it before merging.
- `hooks/`, `guard/hooks/` and `plugin/hooks/` hold the same file, byte for byte. `tests/test_plugin.py` compares both copies with `hooks/`. The copy in `plugin/` was updated for that reason only.
- **Cases:** the table now has 406 and all pass. The public incident set gives 50 of 50 destructive commands stopped and 14 of 51 harmless twins asked, the same as before.
- **Not weaker than before:** on 101 more commands compared with the old guard, one was judged less strictly, and there the wipe is only text inside quotes that `echo` prints. The comparison did not cover `rsync --delete` with `ssh -n`, which the rewrite had stopped asking about. That was found later and fixed in `4d5d5fc`.
- **Speed:** the whole hook takes 44 ms for a normal command (45 ms before, median of 15). The check itself takes under 1 ms, and 14 to 86 ms on commands of 9,000 to 130,000 characters (8 to 33 ms before).
- **Errors:** an error in the new reader falls back to the old plain text checks. If those fail too, the hook exits 0 and prints nothing, so the command runs. Both are tested (`4d5d5fc`). 30,000 randomly damaged commands raised no error.

### What it still cannot catch

It reads one command as text. It cannot know what is inside a script file, what another program will do, or what an earlier command wrote. It is a safety net against accidents, not a barrier against someone trying to get past it. Exact examples are kept out of this file because the repo is public; they are in `BUGHUNT_MEMORY_PRIVATE.md`, which is not committed.

## Found, not fixed

1. **Now that `/compact` summaries are saved, phone sync sends them to the private GitHub repo with `hot.md`.** A key pasted in a chat could end up in a summary. Nothing masks notes today. Decide this before launch.
2. The guard still asks before deleting a build folder such as `node_modules`. The docs and tests say this is on purpose. It now also asks on `rm -r` without `-f`, and on writing a script that contains such a command.
3. The guard checks only Claude Code's `Bash` tool, not a PowerShell tool (from reading the code).
4. If the phone and the laptop both change the same file that is not a note, git can leave the laptop's edit in `git stash` with only a log line (from reading, not reproduced).
5. A vault path with non-English letters may give the wrong name for Claude's memory folder when the system language is not set (from reading, not reproduced).
6. The status line counts damaged mail rows as unread until newer mail is read.
7. The bridge for Cursor and other agents still shows all unread mail at once. Their limits are unknown.
8. `usage.jsonl` gets one row per reply and is never trimmed.

## Tested and fine

- 20 real processes sending 24,000 character Hindi messages at once: 20 ids, 20 whole messages, none mixed. 20 hooks of one chat at once: no failures.
- Phone sync does not push when the repo is public, internal or unknown.
- 14 hook commands with 12 odd inputs each (empty, broken JSON, wrong types, deep nesting): exit 0, nothing on stderr. Without git: five hooks tried, all exit 0. Normal run times were 28 to 76 ms, except tests before done, which measured 351 ms once and about 80 ms in a later run.
- With 3,000 chats and 5,000 messages the sync hook takes 130 to 165 ms, about the same as before (123 to 144 ms).

## Not done

- Windows and Linux were not run. A real full disk was not used, only a failing write.
- `wake.py` was read, not attacked. `ecx_memory.py` was only read, and `memory/advanced/` was not looked at.
- `CHANGELOG.md` and the README's guard numbers (2.8% asked, 97.1% allowed) are not updated. Measure those again with `python3 bench/guard/history.py`; it reads your own chats, so it was left to you.
