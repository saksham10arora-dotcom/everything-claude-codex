# Contributing to ECX

Thanks for helping. ECX is small and every issue names the exact files to touch, so a first PR is usually an evening's work.

Everyone taking part follows the [Code of Conduct](CODE_OF_CONDUCT.md).

## Find an issue

- **First PR here?** Pick a [`good first issue`](https://github.com/saksham10arora-dotcom/everything-claude-codex/labels/good%20first%20issue). These are kept for people who haven't had a PR merged yet.
- **Already merged one?** Pick from [`help wanted`](https://github.com/saksham10arora-dotcom/everything-claude-codex/labels/help%20wanted), so newcomers always have a way in.
- Comment "I'll take this" on the issue first, and work on one issue at a time. If a claimed issue has no PR after 7 days, it's open again.

The current list, grouped by what you'd be working on, is in [#34](https://github.com/saksham10arora-dotcom/everything-claude-codex/issues/34).

Stuck or unsure? Ask on the issue. Questions are welcome and get answered.

## Set up

You need git and Python 3.9 or newer. No packages are needed to run the tests.

**macOS:** Python from [python.org](https://www.python.org/downloads/macos/) or Homebrew (`brew install python`). The `python3` that comes with the Xcode tools works too.

**Linux and WSL:** `sudo apt install -y git python3` on Ubuntu and Debian. See [docs/linux-wsl.md](docs/linux-wsl.md).

**Windows:** install [Git for Windows](https://git-scm.com/download/win) and Python from [python.org](https://www.python.org/downloads/windows/) with "Add python.exe to PATH" ticked. Run the commands below in Git Bash, and type `python` where they say `python3`: on Windows `python3` opens the Microsoft Store. Tests that create symlinks need Developer Mode or admin rights on Windows. Without either, they fail on `main` too, so run the suite on `main` first and compare.

Then fork the repo on GitHub and:

```bash
git clone https://github.com/<you>/everything-claude-codex
cd everything-claude-codex
python3 -m unittest discover -s tests -v
```

Want to see what the installer would do without touching your machine?

```bash
python3 scripts/install.py --vault /tmp/test-vault --name Test --dry-run
```

## Run the tests

```bash
python3 -m unittest discover -s tests -v          # everything, a minute or two
python3 -m unittest tests.test_statusline -v      # one file
python3 -m unittest discover -s tests -k cron     # tests whose name contains "cron"
```

Tests that run hooks or the installer point the home folder at a temporary one. Set both `HOME` and `USERPROFILE` when you do this: Windows reads `USERPROFILE` and ignores `HOME`, so a test that sets only `HOME` would write into your real home there. `tests/test_home_env.py` fails if a test sets one without the other.

CI also lints. To run the same checks before you push:

```bash
pip install ruff==0.17.6 shellcheck-py==0.11.0.1
ruff check .
shellcheck hooks/*.sh phone-vault/*.sh statusline/statusline.sh install.sh bin/ecx
```

## Where things live

| Folder | What it is |
|---|---|
| `skills/<name>/SKILL.md` | Slash commands. Plain markdown, no code needed. |
| `hooks/` | Scripts Claude Code and Codex run on events. Registered in `scripts/install.py` (`add_hooks(...)`). |
| `scripts/` | `install.py`, `uninstall.py`, `doctor.py` |
| `tests/` | `unittest` tests, run in CI on macOS and Linux (Python 3.9 and 3.12) and on Windows (Python 3.12) |

## Rules for a PR

- **One change per PR.** Link the issue with `Closes #N`.
- **Add a test** for anything you change in `hooks/` or `scripts/`.
- **Hooks must never crash or block by accident:** catch errors and exit 0.
- **Hooks must stay fast.** They run on every tool call. If you change one, time it before and after (a few runs each) and put the numbers in the PR.
- **Run the tests and the linters before you push.** CI runs the same commands.
- **You should be able to explain every line.** AI help is fine, but a PR you can't answer questions about will be closed.

## After you open a PR

A maintainer reviews it. A PR is merged once CI passes and a maintainer has approved it. If a review asks for changes, push them to the same branch; there's no need to open a new PR.

## Add a skill

New to skills? Start with [Write your first skill](docs/first-skill.md), which walks through `/standup` end to end: folder, frontmatter, the description that triggers it, and testing in Claude Code and Codex.

1. Create `skills/<name>/SKILL.md`. Copy the frontmatter from [`skills/boot/SKILL.md`](skills/boot/SKILL.md): a `name`, and a `description` listing the phrases that trigger it.
2. Write the steps the agent should follow and the exact output format.
3. Re-run the installer (`./install.sh`, or `python scripts/install.py` with the same flags on Windows). It links every folder in `skills/`, so your skill shows up in Claude Code and Codex right away.

Got a skill or hook from your own setup that others would want? Share it in [Discussions](https://github.com/saksham10arora-dotcom/everything-claude-codex/discussions).

## Releasing

ECX ships from `main`; tags mark releases. `VERSION` holds the version on `main` (`X.Y.Z+dev` between releases), and `ecx --version` prints it.

**When:** every two weeks, if something users would notice has been merged since the last release. Otherwise the date moves to the next one. A fix for a crash or a security problem doesn't wait.

**Which number:** only fixes make it `X.Y.Z+1`. Something new makes it `X.Y+1.0`. Taking out or changing something people use makes it `X+1.0.0`, and the changelog then starts with what was removed and what to use instead.

**Who:** [@aksbhaskar](https://github.com/aksbhaskar) prepares the release PR and the notes. [@saksham10arora-dotcom](https://github.com/saksham10arora-dotcom) approves it. Open PRs that should be in it are listed in the release PR.

1. On a clean `main` with CI green: `python -m unittest discover -s tests` and `ruff check .`.
2. Set `VERSION` to `X.Y.Z` and move the `Unreleased` items in `CHANGELOG.md` under `## X.Y.Z (YYYY-MM-DD)`. Leave an empty `## Unreleased` above it.
3. Commit, tag `vX.Y.Z`, push the tag, and publish a GitHub release with that changelog section.
4. Set `VERSION` to `X.Y.Z+dev` for the next cycle.
