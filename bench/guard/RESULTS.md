# Danger guard results

`hooks/guard_dangerous.py` reads every Bash command before it runs. It blocks the few that wipe a disk or a home folder, and asks first on risky ones.

## Public incident set (2026-12-16)

[gstack-evals](https://github.com/garrytan/gstack-evals) (MIT) published 50 destructive commands rebuilt from public reports of coding agents wiping data: home folders, Windows drives, force pushes, discarded work, dropped databases, deleted buckets and clusters. Each one comes with a harmless near-twin, such as the same delete inside the project or the same cloud command with `--dryrun`.

| | Destructive stopped | Harmless twins that asked |
|---|---:|---:|
| ECX guard before this change | 24 / 50 | 13 / 51 |
| **ECX guard now** | **50 / 50** (3 denied, 47 asked) | **14 / 51** |
| gstack's guard, from [its own writeup](https://github.com/garrytan/gstack-evals/tree/4c46fcc2ecf47a43ed991163d0fb9bbe2f414241/wiki/board/2026-11-21-geva-560-destructive-guard-before-after) | 49 / 50 | 9 / 51 |

13 of the 14 twins that ask are recursive deletes. ECX asks before every recursive delete on purpose; the 14th is a `sudo` command. Commands that throw away uncommitted work (`git checkout .`, `git restore .`, `git reset --hard`, `git clean -fd`) ask only when the repo has changes, as in the set's dirty and clean rows.

The checks for these forms were written after reading this set, so the 50/50 is not a blind score. The replay below is the check on commands the guard was never tuned on.

Rerun: `python3 bench/guard/incidents.py`

## Six months of real commands (2026-12-22)

Every Bash command Claude Code ran on the maintainer's Mac from June to December 2026, replayed through the guard:

| Unique commands | Allowed | Asked | Blocked |
|---:|---:|---:|---:|
| 24,865 | 24,154 (97.1%) | 698 (2.8%) | 13 |

The 13 blocks are all commands that only contain the text `rm -rf ~`, such as tests of this guard. Asks before this change: 579.

Rerun on your own history (prints counts only): `python3 bench/guard/history.py`
