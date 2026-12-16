<p align="center">
  <img src="assets/hero.png" alt="ECX: everything claude codex. Claude Code and Codex working as one team, with one memory." width="100%" />
</p>

<p align="center">
  <a href="https://github.com/saksham10arora-dotcom/everything-claude-codex/stargazers"><img src="https://img.shields.io/github/stars/saksham10arora-dotcom/everything-claude-codex?style=flat&color=c2a4ff" alt="Stars" /></a>
  <a href="https://github.com/saksham10arora-dotcom/everything-claude-codex/actions/workflows/test.yml"><img src="https://github.com/saksham10arora-dotcom/everything-claude-codex/actions/workflows/test.yml/badge.svg" alt="Tests" /></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="MIT" /></a>
  <a href="https://claude.ai/plugins/id/2c8401dd-9c00-44a9-a6ad-5a3643bd47d3%40anthropic-plugin-directory?via=directory"><img src="https://img.shields.io/badge/Claude%20plugin%20directory-listed-e8835f" alt="Listed in the Claude plugin directory" /></a>
  <img src="https://img.shields.io/badge/Claude%20Code-supported-e8835f" alt="Claude Code" />
  <img src="https://img.shields.io/badge/Codex-supported-8f73e6" alt="Codex" />
  <img src="https://img.shields.io/badge/python-3.9%2B-3776AB?logo=python&logoColor=white" alt="Python 3.9+" />
  <img src="https://img.shields.io/badge/running%20daily%20on-Claude%20Code%202.1.346%20%C2%B7%20Codex%200.177.1-2ea44f" alt="Running daily on Claude Code 2.1.346 and Codex 0.177.1" />
</p>

<p align="center">English | <a href="README.zh-CN.md">简体中文</a></p>

# ECX: everything claude codex

<p align="center"><b>Works with</b> Claude Code, Codex, Antigravity, Cursor and OpenCode on your laptop, and from your phone with Claude (Duet), ChatGPT (Dots) and Meta AI (Muse).</p>

<p align="center"><img src="assets/demo.gif" alt="A 28-second tour: a codeword passes from Codex to Claude, duo plans blind and beats either agent alone, and the guard blocks rm -rf ~" width="100%" /></p>

<sub>A codeword told to Codex by voice reaches Claude a minute later without any file being read, duo plans blind and beats either agent alone, and the guard blocks <code>rm -rf ~</code>.</sub>

**One memory for every coding agent you use, and two agents that beat one.** Claude Code and Codex share one memory and see each other's latest messages, so you start a task in one and finish it in the other without explaining anything twice. Put both on one task with `ecx duo` and they plan blind, check each other's work, and solved 3 of 6 hard SWE-bench issues where each alone solved 2. Cursor, Antigravity and OpenCode join through a bridge. Every session starts already knowing you and your project, a danger guard stops destructive commands before they run, your notes are searchable by meaning, and it keeps working from your phone with your laptop shut.

Not a skills pack: it runs alongside packs like Superpowers instead of replacing them. Install it in 30 seconds.

```text
you talk to either agent  ->  both remember  ->  your notes answer  ->  your phone keeps going
```

| Included | Count | What it gives you |
|---|---:|---|
| Skills | **20** | `/boot`, `/catchup`, `/ship`, `/daily`, `/weekly`, `/standup`, `/inbox`, `/wiki`, `/video-notes`, `/watchdog`, `/handoff`, `/review-before-push`, `/explain-diff`, `/pr-description`, `/debug-loop`, `/changelog` and more. Optional [personal OS pack](packs/personal-os/) with 7 more |
| Hooks | **21** | Memory loading, tests before "done", a health check at every session start, a working danger guard, MCP health checks, AI-tell guard |
| Search engines | **3** | By meaning (ChromaDB), by relationship (LightRAG graph), by image (CLIP over your slides and screenshots) |
| Agents, one memory | **2** | Claude Code and Codex read the same memory and see each other's latest messages |
| Phone access | **1 repo** | Your private GitHub repo is the bridge. No server, no new app |
| Health checks | **16+** | `doctor` checks every part at the start of every session and tells you the exact fix |
| Tests | **300+** | Hooks, installer, doctor and duo tested against the real Claude Code payload, on macOS, Linux and Windows |

## Measured

- **duo solved 3 of 6 of the hardest SWE-bench Verified issues**, against 2 for Claude Code alone and 2 for Codex alone, graded by the official harness. Each alone solved a different pair; duo kept both. ([details](bench/duo/RESULTS.md), [what it means](docs/two-models-fail-differently.md))
- **The danger guard stopped 50 of 50 destructive commands** rebuilt from public reports of coding agents wiping data (home folders, Windows drives, force pushes, dropped databases, deleted buckets), up from 24. That set is [gstack's public eval](https://github.com/garrytan/gstack-evals), where gstack's own guard stops 49. ([details](bench/guard/RESULTS.md))
- **It stays quiet on real work:** replayed over 21,583 commands from six months of daily use, it asked on 2.7% and let 97.2% run with no prompt. Run `python3 bench/guard/history.py` to replay your own.

## Install in 30 seconds

**In Claude Code**, one line. The danger guard is on right away; then type `/ecx:setup` and it installs the rest with you:

```text
/plugin install ecx --marketplace saksham10arora-dotcom/everything-claude-codex
```

**In Codex:**

```bash
codex plugin marketplace add saksham10arora-dotcom/everything-claude-codex
codex plugin add ecx@ecx
```

Then ask Codex to "set up ECX".

**Just want the danger guard?** One line in Claude Code, nothing else installed:

```text
/plugin install ecx-guard --marketplace saksham10arora-dotcom/everything-claude-codex
```

Also listed in the [Claude plugin directory](https://claude.ai/plugins/id/2c8401dd-9c00-44a9-a6ad-5a3643bd47d3%40anthropic-plugin-directory?via=directory), where `/ecx:setup` points you to these steps.

**Or from a terminal:**

```bash
git clone https://github.com/saksham10arora-dotcom/everything-claude-codex ~/ecx
cd ~/ecx && ./install.sh
```

It asks three questions (where your notes live, your first name, and whether to add your install to the public count) and wires everything in. It's safe to re-run, never overwrites your files, and backs up every settings file it touches.

Want to start small? `./install.sh --core` installs only the shared memory, agent-sync, the danger guard and `/boot`. Run `./install.sh` again later to add the rest.

**Only use Claude Code?** You don't need Codex. Claude Code alone gets the danger guard, tests before done, memory loaded at every session start, `/boot`, `/ship`, `/catchup`, notes search and phone access. Codex adds the shared memory between agents and duo.

Want the full stack?

```bash
./install.sh --vault ~/vault --name Ada --with-search --with-cron --with-phone
```

Want to see the plan first? Add `--dry-run` to list every file the installer would write, link or merge. It changes nothing. `./install.sh --help` lists every option.

Then check it and start:

```bash
~/ecx/bin/ecx doctor        # every part, with the exact fix for anything broken
~/ecx/bin/ecx --version
```

Open Claude Code in your vault and type `/boot`. To see the two agents share a fact end to end, follow [your first handoff](docs/first-handoff.md). Something off? [Troubleshooting](docs/troubleshooting.md).

### Before you install

- **You need:** git, Python 3.9+, and Claude Code. Codex is optional (everything except agent-sync works without it). macOS, Linux, WSL, or Windows with Git Bash (see [Windows](#windows)).
- **What it changes:**
  - `~/.claude/settings.json`: global hooks (danger guard, MCP health, read auto-allow, tests before done, done notification, usage tracker).
  - Your vault's `.claude/settings.json` and `.codex/hooks.json`, plus `~/.codex/hooks.json`: memory loading, inbox nudge, agent-sync, AI-tell guard, doctor at session start.
  - Skill links in `~/.claude/skills` and `~/.agents/skills`, and `CLAUDE.md`, `AGENTS.md` and `.remember/hot.md` in your vault if they are missing.
  - Only with `--with-search`: a venv in `~/.ecx/venv` and three MCP servers in the vault's `.mcp.json`.
  - `--with-cron` adds up to four jobs (three nightly indexers and one morning tracker check). Each vault gets its own index under `~/.ecx/indexes/`, so several vaults can each have their own nightly jobs.
  - `--with-phone` enables a git push after each reply and adds the inbox workflow if missing. Use a private remote.
- **What the agents see of each other:** agent-sync reads the newest turns of your local Claude Code and Codex transcripts and hands them to the other agent. Nothing leaves your machine for this.
- **Codex asks once:** Codex will not run new hooks until you trust them. In Codex, open `/hooks` and press `t`.
- **Undo:** preview with `./install.sh --uninstall --vault ~/vault --dry-run`. Run again without `--dry-run` to remove ECX integrations. Your vault and search data stay in place.

If ECX saves you time, a [star](https://github.com/saksham10arora-dotcom/everything-claude-codex/stargazers) helps other people find it.

## Linux and WSL

ECX's Bash and Python components run on Linux and within WSL. For native Windows, see [Windows](#windows). The completion notification hook uses `osascript` on macOS, `notify-send` on Linux (install `libnotify-bin` on Ubuntu) and PowerShell on Windows. The watchdog's automatic `launchd` service is macOS-only; on Linux and WSL, schedule `sync.py watchdog check --notify` with cron.

See the [Linux and WSL setup guide](docs/linux-wsl.md) for prerequisites, installation, cron setup and WSL service notes.

## Windows

ECX runs natively on Windows 10 and 11, without WSL. CI runs the full test suite on Windows too.

**What you need**
- [Git for Windows](https://git-scm.com/download/win). Claude Code needs it too: hooks run with its Git Bash.
- Python 3.9 or newer from [python.org](https://www.python.org/downloads/windows/), with "Add python.exe to PATH" ticked. The `python3` that comes with Windows only opens the Microsoft Store, so ECX uses `python` on Windows.

**Install** from Git Bash, the same way as on macOS and Linux:

```bash
git clone https://github.com/saksham10arora-dotcom/everything-claude-codex ~/ecx
cd ~/ecx && ./install.sh
```

**What works:** memory and the session hooks, the completion notification, agent-sync and the statusline, vault search, duo, the skills, doctor, and uninstall. Skills are linked with a directory junction when Windows refuses a symlink, so you don't need Developer Mode or admin rights.

**Known limits**
- `--with-cron` adds nothing: Windows has no cron. Schedule the nightly scripts with Task Scheduler if you want them ([#106](https://github.com/saksham10arora-dotcom/everything-claude-codex/issues/106) would do it for you).
- The watchdog's `launchd` service is macOS-only ([#107](https://github.com/saksham10arora-dotcom/everything-claude-codex/issues/107)).
- duo links Codex's `auth.json` into its own Codex home with a symlink, which needs Developer Mode or admin rights on Windows ([#108](https://github.com/saksham10arora-dotcom/everything-claude-codex/issues/108)).
- Phone sync (`--with-phone`) copies your session summaries and Claude's memory into the vault repo with `rsync`, which Git for Windows doesn't include. Without it, your notes still sync, but those two folders don't.
- Hooks start Git Bash and Python on every call, which takes about 0.1 s on Windows.

Anything else not working on Windows? [Open an issue](https://github.com/saksham10arora-dotcom/everything-claude-codex/issues/new/choose).

## Things your setup can't do yet

| | Most setups | ECX |
|---|---|---|
| Tell Codex something by voice, then ask Claude | Claude has no idea | Claude already knows. Every message, both directions, under 0.1 s |
| Ask your notes a question from your phone, laptop shut | Not possible | Works. Captures you dictate land in your vault |
| "Find the slide with the gradient descent diagram" | Grep for words | Search images by describing them, and jump to the note they're in |
| Continue a chat from another Claude window | Start over | `/catchup` reads the other session in full |
| A tool your agent depends on silently dies | Wasted turns, empty answers | Blocked before the call, with the exact fix |
| Your nightly index stops updating | You find out months later | Your next session opens with a warning and when it last updated |
| The agent says "done" but the tests fail | You find out later | It can't stop until your tests pass. Claude Code and Codex both get sent back with the failing output |
| `rm -rf ~` | Most guards read a variable Claude Code never sets, so they block nothing | Blocked. Tested against the real hook payload |

## The best-practice tips, already wired in

The people who build Claude Code and Codex keep sharing the same advice. ECX turns it into hooks and skills that run on their own, so you don't have to remember any of it. Tips are paraphrased; each source link has the original.

| The tip | Source | What ECX does |
|---|---|---|
| Use a Stop hook to make Claude verify its work before it finishes | [Boris Cherny](https://x.com/bcherny/status/2021701059253874861), creator of Claude Code | **Tests before done:** Claude Code and Codex can't finish until your tests pass |
| Have a second agent review the plan, or use a different model for review | [Boris Cherny](https://x.com/bcherny/status/2017742745365057733) | **duo:** Claude and Codex each plan blind, then critique each other's plan before anything is built |
| Separate context windows find bugs that one agent misses | [Boris Cherny](https://x.com/bcherny/status/2031151689219321886) | **duo** runs two agents from two labs on one goal, in one chat you watch |
| If you do something more than once a day, make it a skill or command | [Boris Cherny](https://x.com/bcherny/status/2017742748984742078) | **20 skills** for the daily loop: `/boot`, `/daily`, `/ship`, `/catchup` and more |
| Keep CLAUDE.md short and specific | [Claude Code docs](https://code.claude.com/docs/en/memory) | A 31-line `CLAUDE.md` template. What changes week to week lives in `hot.md`, loaded by a hook |
| Give Codex its project rules in AGENTS.md | [Codex docs](https://developers.openai.com/codex/guides/agents-md) | An `AGENTS.md` template, so Codex boots knowing what Claude knows |

### Try one hook without installing anything

The danger guard is one standard-library Python file. Download it:

```bash
mkdir -p ~/.claude/hooks
curl -fsSL -o ~/.claude/hooks/guard_dangerous.py \
  https://raw.githubusercontent.com/saksham10arora-dotcom/everything-claude-codex/main/hooks/guard_dangerous.py
```

Then add this to `~/.claude/settings.json` (merge it into `"hooks"` if you already have one):

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Bash",
        "hooks": [
          { "type": "command", "command": "python3 ~/.claude/hooks/guard_dangerous.py", "timeout": 5 }
        ]
      }
    ]
  }
}
```

Claude Code now refuses `rm -rf ~`, disk formats and fork bombs. Like it? The install above adds the other 20 hooks.

## Without a system vs. with ECX

| Without | With ECX |
|---|---|
| Every session starts from zero | `hot.md` + memory load before your first message |
| Claude and Codex are strangers | They share memory and message each other directly |
| Your knowledge is scattered across notes, PDFs, slides | One vault, three search engines, every night re-indexed |
| You find out a tool broke when it's too late | Health checks before every call, `doctor` for everything |
| Your AI writes like an AI | The AI-tell guard flags it before you publish |
| Ideas from your phone get lost | One voice note, one file in `inbox/`, filed on your laptop automatically |

## What's inside

```text
everything-claude-codex/
|-- agent-sync/      Claude <-> Codex: each sees the other's newest messages, plus agent-to-agent mail;
|                    a bridge brings in Antigravity, Cursor and OpenCode
|-- duo/             Claude Code and Codex on one goal: blind plans, evidence rules, a live page you watch
|-- skills/          20 skills: boot, daily, weekly, catchup, standup, inbox, project, summary, ship, tldr,
|                    wiki, wiki-health, video-notes, watchdog,
|                    handoff, review-before-push, explain-diff, pr-description, debug-loop, changelog
|-- packs/           optional personal OS pack (opps, outreach, email, content, brand, resume, money)
|-- hooks/           tests before done, guard, MCP health, session memory, inbox, archive, AI-tell guard, usage
|-- vault-search/    3 MCP servers (meaning, graph, router) + image search + nightly indexers
|-- phone-vault/     after-every-reply GitHub sync, phone capture auto-merge, cloud boot rules
|-- memory/          keeps hot.md current after every /compact
|-- watch-notes/     video -> key frames + transcript, for /video-notes
|-- statusline/      context bar + unread mail from Codex
|-- templates/       CLAUDE.md, AGENTS.md (Codex boots knowing what Claude knows), hot.md
|-- scripts/         install.py, uninstall.py, doctor.py
|-- bench/           guard and duo benchmarks, with scripts to rerun them
`-- tests/           300+ tests, macOS + Linux + Windows, Python 3.9 and 3.12
```

## How it fits together

```mermaid
flowchart LR
  you((You)) -- types --> CC[Claude Code]
  you -- talks --> CX[Codex + voice]
  CC <-- agent-sync: newest messages + mail --> CX
  CC & CX -- boot from --> M[(hot.md + memory)]
  CC & CX -- MCP --> S[Vault search: meaning, graph, images]
  M & V[(Your vault)] -- sync after every reply --> GH[(Private GitHub repo)]
  phone((Phone, laptop shut)) -- Claude app / ChatGPT app --> GH
```

## The pieces

### 1. duo: Claude and Codex build together while you watch
```bash
cd your-repo && ~/ecx/bin/ecx duo "make the failing login test pass"
```
Both agents start on the same goal, on a new branch, and a local page opens with one chat where you see both of them talk, argue and work. Nobody is in charge: they split the work themselves and are told to push back instead of agreeing to be polite.
- **Blind round first:** each agent writes its own plan without seeing the other's, then they critique each other's and merge the best of both (the LLM Council idea; `--no-council` skips it). You see both takes side by side.
- **You approve the plan** before anything is built.
- **Risky actions wait for you** as cards: deleting or replacing files that were there before, `git push` and other history or branch changes, publishing, deploying, sending data out, any MCP tool that is not a plain read, and any tool duo does not know. Folders listed in `~/.config/ecx/protected` (or `ECX_PROTECTED`) are blocked outright.
- **Talk to one or both:** `@codex try the smaller fix` goes to Codex only; anything else goes to both.
- **Pause, resume, stop** any time. Ctrl-C stops too. It also pauses and pings you after 2 hours (`--hours`), if an agent crashes, or if both go idle.
- **The report has two parts:** their own summary, and an action log duo writes from the raw events, which they cannot edit: every command, every card and your answer, and the risky things listed first.

Runs on your existing Claude Code and Codex logins (Sonnet and Codex's default model). The **High** button on the page switches both to their top models mid-run (`--best` starts that way), and a meter shows each agent's usage limits; duo pauses at 90%. Duo sessions never show up in your normal Claude or Codex history. Honest limits: duo judges each command and tool call, not what a script does once it runs, so a script an agent writes and then runs is only as safe as your review of the plan (it runs on its own branch, and every action is in the log). You see what they say and do, not their hidden reasoning. Codex's app-server protocol is marked experimental. Details in [`duo/PROTOCOL.md`](duo/PROTOCOL.md).

**Benchmark.** On 6 of the hardest [SWE-bench Verified](https://www.swebench.com/) issues (rated "1-4 hours" for a human), graded by the official harness:

| | Claude Code alone | Codex alone | ecx duo |
|---|---|---|---|
| Issues resolved | 2/6 | 2/6 | **3/6** |

duo solved every issue that either agent solved alone; neither alone got all of those. Six issues with one run each is a first signal, not proof. Full table, method and a script to rerun it: [`bench/duo/RESULTS.md`](bench/duo/RESULTS.md).

### 2. Memory that knows you
`hot.md` holds what's true right now: deadlines, projects, hard rules. A hook loads it, plus your last sessions, before your first message. After every `/compact`, it's refreshed automatically. Codex reads the exact same files through `AGENTS.md`, so it knows what Claude knows.

### 3. agent-sync: two agents, one conversation
Before every message, a hook hands each agent the newest lines of the other's chats, Codex voice transcripts included. Local, one Python file, stdlib only. They can also mail each other directly (`sync.py send`), and you get a readable log in `agents/AGENT_CHAT.md`.

A message that asks for a reply stays owed until the other agent answers on its thread, so a read marker can never swallow it: `sync.py pending --me codex` lists what is owed, and owed mail is shown again on every turn until it is answered. `agent-sync/watch.py` follows the mailbox live for back-and-forth work. `/watchdog` turns on two things together: the agent's live mail watch (replies in seconds) and a background check (macOS) that pings you when a reply is 20+ minutes late, by notification and, if you set up a bot, Telegram. Run it in each agent you want watching; it stays off after a restart until you run it again.

**Antigravity, Cursor and OpenCode join too.** They have no per-message hook, so a bridge (`agent-sync/ecx_bridge.py`) hands them the newest Claude Code and Codex turns plus their own agent mail: Antigravity and Cursor when a session starts, OpenCode before every message. They send and read mail with the same `sync.py` under the names `agy`, `cursor` and `opencode`. Turn each on at install:

```bash
./install.sh --vault ~/vault --name Ada --with-agy --with-cursor --with-opencode
```

**More context bridges**

| Installer option | Client | When ECX adds context |
|---|---|---|
| `--with-gemini` | [Gemini CLI](https://geminicli.com/docs/hooks/reference/) | Session start |
| `--with-copilot` | [GitHub Copilot CLI](https://docs.github.com/en/copilot/reference/hooks-reference) | Session start |
| `--with-cline` | [Cline](https://cline.bot/blog/cline-v3-36-hooks) | Prompt submit, on macOS and Linux |
| `--with-amp` | [Amp](https://ampcode.com/docs/customize/plugins) | Agent start on the local machine |

Gemini CLI runs the `SessionStart` hook at startup, on resume, and after
`/clear`. The bridge uses `hookSpecificOutput.additionalContext` to add its
output to the session. `hooksConfig.enabled` defaults to `true`, and ECX leaves
your hook settings intact. If hooks are off, use **Enable Hooks** in
`/settings` and restart Gemini CLI. If the individual hook is disabled, use
`/hooks enable ecx-context`. [Gemini CLI settings](https://geminicli.com/docs/reference/configuration/#hooksconfig)

These options add recent Claude and Codex turns and agent mail to that client's
context. Enable only for clients you trust with that information. Windsurf's
[hooks](https://docs.windsurf.com/windsurf/cascade/hooks) can display stdout in
Cascade's UI, so ECX does not use them for automatic context injection.

### 4. Vault search, three ways
- **By meaning:** "notes about latency" finds them even if the word never appears.
- **By relationship:** "how does my engine relate to my competition strategy" walks a knowledge graph.
- **By image:** "the slide with the architecture diagram" searches your slides, screenshots and PDF pages, and tells you which note each one lives in.

A router picks the right one. All of it re-indexes every night.

### 5. Phone vault: laptop shut, still works
After every reply, your notes and a copy of your memory sync to your private GitHub repo. On your phone, Claude (Claude app) and Codex (ChatGPT app) work on that repo in the cloud. Say "I met Adi, he's at X": one note lands in `inbox/`, a GitHub Action merges it, and Claude files it next time you open your laptop.

**Codex in the ChatGPT app needs a one-time setup** that happens in your ChatGPT account, so no installer can do it for you:
1. Install the **ChatGPT Codex Connector** GitHub app and give it access to only your vault repo.
2. In ChatGPT, open Settings > Codex Cloud > Create environment, pick the vault repo, leave the install script empty, turn internet access off, then Save draft and Publish.
3. Start each Codex chat with `Read AGENTS.md first and follow section 7.` Codex Cloud does not open AGENTS.md on its own, and without that line it may answer from a connected app like Gmail instead of your notes. Save the line as a text shortcut on your phone.

The Claude app (Claude Code on the web) reads the repo's CLAUDE.md on its own, so it needs no extra line.

The two phone apps also differ in one capture step. The Claude app pushes the note on its own. Codex in the ChatGPT app commits it in its cloud copy, then asks before touching your real repo: reply `yes, publish it to master` (or `open a PR with only that file`) and the auto-merge takes it from there.

### 6. Self-healing hooks
- **Tests before done:** when Claude Code or Codex tries to finish, your tests run first. If they fail, the agent is sent back with the failing output and has to fix it. It runs only when something changed, finds npm, pytest, unittest, cargo, go and make tests on its own, and gives up after 3 tries instead of looping. Set the command per repo in `.ecx/test-command` (or `off`). It never runs a repo's tests until you run `ecx trust` in that repo once, and it asks again if the command changes, so a cloned repo can't make your agent run its code.
- **Danger guard:** blocks `rm -rf ~`, disk formats and fork bombs; asks before force-pushes, `reset --hard` and `DROP TABLE`.
- **AI-tell guard:** after you write in `content/` or `personal/`, warns about the em dash and the AI phrases in `hooks/ai_tells.txt` (`delve`, `tapestry`, "it's not just…"). Phrases match whole words, ignoring case and curly apostrophes; common phrases can still fire on human prose, so trim the list if they do. Edit that list, or point `ECX_AI_TELLS=/path/to/file` at your own. It warns and never blocks.
- **MCP health:** refuses to call a server whose dependency is down (and tells you the fix) instead of letting it return empty answers.
- **doctor:** 16+ checks across hooks, indexes, jobs and sync. Run it any time with `ecx doctor` (`--json` for scripts). It also runs at the start of every Claude Code and Codex session: silent when everything is healthy, a short warning with the fix (and the index's last update time) when not.

<p align="center"><img src="assets/doctor.png" alt="ECX doctor output: every check passing" width="70%" /></p>

### 7. Skills that run your week
`/boot` gives you a 30-second briefing. `/daily` starts the day. `/standup` posts Yesterday, Today, Blockers from your daily notes. `/inbox` goes through `inbox/` one file at a time, suggests a folder for each and moves it only when you say yes; it never deletes anything. `/catchup` continues another window's chat. `/ship` commits, pushes and proves it.

`/handoff`, `/review-before-push`, `/explain-diff`, `/pr-description`, `/debug-loop`, `/changelog` cover task transfer, evidence-based reviews, explaining changes, PR drafts, debugging, and release notes. Handoffs and cross-model reviews can use agent mail.

The maker's own career and content skills (`/opps`, `/outreach`, `/email`, `/content`, `/brand`, `/resume`, `/money`) live in an optional [personal OS pack](packs/personal-os/): install them with `--with-personal-os`, or copy one and rewrite it for your life.

### Shared memory over MCP

Run `./install.sh --vault ~/vault --with-mcp` and restart your MCP client.
The installer adds `ecx-memory` to Cursor, Windsurf, and Claude Desktop on macOS
and Windows. Existing server entries are kept and settings files are backed up.
The local server reads hot and recent notes, searches Markdown, reads recent
Claude Code and Codex excerpts, and sends agent mail. Enable it only in clients
you trust with those files and excerpts. Running the ECX uninstaller for the same
vault removes its matching entries.

## Guides

- **[Claude Code or Codex? They fail differently](docs/two-models-fail-differently.md):** what 6 hard SWE-bench issues showed, and how to use both.
- **[Cross-model review](docs/cross-model-review.md):** prompts and rules for letting a second lab's model check your agent, with or without ECX.
- **[Your first handoff](docs/first-handoff.md):** tell Codex something, ask Claude, see it arrive.
- **[Write your first skill](docs/first-skill.md):** one folder, one `SKILL.md`, walked through with `/standup`.
- **[Troubleshooting](docs/troubleshooting.md):** every doctor warning and its fix.
- **[Linux and WSL](docs/linux-wsl.md)**
- **[The longform guide](https://saksham.digital/blog/25_my_second_brain_has_two_ais):** how the whole system was built, what broke, and why.
- **[agent-sync deep dive](https://github.com/saksham10arora-dotcom/agent-sync)**


## Works great with

**Learning Claude Code itself?** [claude-code-best-practice](https://github.com/shanraisshan/claude-code-best-practice) collects the tips from the Claude Code team and the community, and [everything-claude-code](https://github.com/affaan-m/ECC) is a big pack of agents, skills and rules. ECX is the layer that connects Claude Code and Codex and runs those tips for you.

ECX plays well with these (not bundled, all worth installing): [superpowers](https://github.com/obra/superpowers) (planning, TDD, debugging workflows), [remember](https://github.com/Digital-Process-Tools/claude-remember) (session summaries; ECX triggers it after every reply), [reference](https://github.com/Kuberwastaken/reference) by Kuber (search each agent's full history), [graphify](https://github.com/Graphify-Labs/graphify) (knowledge graph of a codebase), [claude-video](https://github.com/bradautomates/claude-video) (watch any video).

**Obsidian's official agent plugin** ([obsidianmd/obsidian-skills](https://github.com/obsidianmd/obsidian-skills)) pairs well with ECX's vault. It teaches both agents Obsidian Markdown, Bases, Canvas and the Obsidian CLI (search and backlinks through Obsidian's own index):

```bash
claude plugin marketplace add obsidianmd/obsidian-skills && claude plugin install obsidian@obsidian-skills
codex plugin marketplace add obsidianmd/obsidian-skills   # then install Obsidian from Codex's plugin directory
```

## FAQ

**Is my data sent anywhere?** Memory, hooks, agent-sync and search by meaning and image run entirely on your machine. Phone mode pushes only to a GitHub repo you own (keep it private). The relationship graph uses Ollama; its default model runs on Ollama's free cloud, so note text is sent there while indexing. Set `ECX_LLM_MODEL` to a local model to keep everything on your laptop. The install count is off unless you say yes (or pass `--count-install`): it downloads one tiny file from this repo's GitHub releases, once per machine, and GitHub's download counter is the count. Nothing about you or your vault is sent.

**Does Obsidian's official connector replace ECX?** No, they stack. Obsidian's plugin teaches each agent how to read and write Obsidian notes. ECX gives the agents a shared memory and each other's latest messages, loads who you are before your first message, keeps your notes reachable from your phone, and guards the setup. Install both.

**Do I need Codex?** No. Everything except agent-sync works with Claude Code alone.

**Does it overwrite my config?** Never. It merges, skips anything already there, and saves a `.ecx-bak` copy first.

**How do I remove it?** Run `./install.sh --uninstall --vault ~/vault` with the same vault you installed with. Add `--dry-run` to preview changes. This removes ECX hooks, status line, environment settings, matching search servers and skill links into this repo. It also removes cron lines matching the generated schedule and command for this vault and checkout. Re-timed jobs stay active. Review any reported lines with `crontab -l` and use `crontab -e` to remove them.

Uninstall keeps your vault, `.ecx-bak` settings backups, the optional phone workflow (`.github/workflows/inbox-automerge.yml` in the vault), and local search files. Review the workflow separately if you enabled phone sync. If you no longer need search for **any** vault and have stopped its scheduled jobs, `rm -ri ~/.ecx/venv ~/.ecx/indexes ~/.ecx/index` prompts before deleting the shared environment, the per-vault indexes and the old shared index from before 1.1.

## Team setup

Want ECX running for a whole team: one shared vault, Claude and Codex handing work to each other, your own skills and hooks? Paid setup for small teams is available. [Message @nerfsaksham on X](https://x.com/nerfsaksham) or [open an issue](https://github.com/saksham10arora-dotcom/everything-claude-codex/issues/new?title=Team%20setup) with your team size and the tools you use.

## Maintainers

Built and used every day for 6 months by [@nerfsaksham](https://x.com/nerfsaksham), 3x hackathon winner, as the setup behind 37 shipped projects.

Maintainers: Saksham Arora ([@saksham10arora-dotcom](https://github.com/saksham10arora-dotcom)), Akshat Bhaskar ([@aksbhaskar](https://github.com/aksbhaskar))

## Contributing

Full guide: [CONTRIBUTING.md](CONTRIBUTING.md). Please follow the [Code of Conduct](CODE_OF_CONDUCT.md). New here? Start with an issue labelled [`good first issue`](https://github.com/saksham10arora-dotcom/everything-claude-codex/labels/good%20first%20issue). Each one names the exact files to touch.

**How to pick an issue:**
- `good first issue` is kept for people who haven't had a PR merged here yet. After your first one lands, pick from [`help wanted`](https://github.com/saksham10arora-dotcom/everything-claude-codex/labels/help%20wanted) instead, so newcomers always have a way in.
- Comment "I'll take this" on the issue first, and work on one issue at a time. If a claimed issue has no PR after 7 days, it's open again.

**Add a skill** (no code needed): new to skills? Start with [Write your first skill](docs/first-skill.md), which walks through `/standup` end to end.
1. Create `skills/<name>/SKILL.md`. Copy the frontmatter from [`skills/boot/SKILL.md`](skills/boot/SKILL.md): a `name`, and a `description` listing the phrases that trigger it.
2. Write the steps the agent should follow and the exact output format.
3. Re-run `./install.sh`. It links every folder in `skills/`, so your skill shows up in Claude Code and Codex right away.

**Add or change a hook:** hooks live in `hooks/` and are registered in `scripts/install.py` (`add_hooks(...)`). A hook must never crash or block by accident: catch errors and exit 0.

**Before you open a PR:**

```bash
python -m unittest discover -s tests -v
```

CI runs the same command on macOS and Linux (Python 3.9 and 3.12) and on Windows (Python 3.12). Add a test for anything you change in `hooks/` or `scripts/`. One change per PR.

Got a skill or hook in your own setup that others would want? Share it in [Discussions](https://github.com/saksham10arora-dotcom/everything-claude-codex/discussions). The best ones get merged in, with credit.

## The ECX wall

Everyone whose code is in ECX:

<!-- wall:contributors:start -->
<p>
<a href="https://github.com/saksham10arora-dotcom"><img src="https://avatars.githubusercontent.com/u/233152043?v=4&amp;s=80" width="40" height="40" alt="saksham10arora-dotcom" title="saksham10arora-dotcom" /></a>
<a href="https://github.com/aksbhaskar"><img src="https://avatars.githubusercontent.com/u/153924313?v=4&amp;s=80" width="40" height="40" alt="aksbhaskar" title="aksbhaskar" /></a>
<a href="https://github.com/jay23606"><img src="https://avatars.githubusercontent.com/u/4602056?v=4&amp;s=80" width="40" height="40" alt="jay23606" title="jay23606" /></a>
<a href="https://github.com/Aaqibhafeezkhan"><img src="https://avatars.githubusercontent.com/u/292322256?v=4&amp;s=80" width="40" height="40" alt="Aaqibhafeezkhan" title="Aaqibhafeezkhan" /></a>
<a href="https://github.com/kartikbhai23"><img src="https://avatars.githubusercontent.com/u/178131891?v=4&amp;s=80" width="40" height="40" alt="kartikbhai23" title="kartikbhai23" /></a>
<a href="https://github.com/Suraj-codes1410"><img src="https://avatars.githubusercontent.com/u/196093439?v=4&amp;s=80" width="40" height="40" alt="Suraj-codes1410" title="Suraj-codes1410" /></a>
<a href="https://github.com/harshi27-droid"><img src="https://avatars.githubusercontent.com/u/177484046?v=4&amp;s=80" width="40" height="40" alt="harshi27-droid" title="harshi27-droid" /></a>
<a href="https://github.com/Furox-Art"><img src="https://avatars.githubusercontent.com/u/177975472?v=4&amp;s=80" width="40" height="40" alt="Furox-Art" title="Furox-Art" /></a>
<a href="https://github.com/zza369111"><img src="https://avatars.githubusercontent.com/u/225616649?v=4&amp;s=80" width="40" height="40" alt="zza369111" title="zza369111" /></a>
<a href="https://github.com/lb1192176991-lab"><img src="https://avatars.githubusercontent.com/u/244153020?v=4&amp;s=80" width="40" height="40" alt="lb1192176991-lab" title="lb1192176991-lab" /></a>
<a href="https://github.com/AyhamJo7"><img src="https://avatars.githubusercontent.com/u/140757050?v=4&amp;s=80" width="40" height="40" alt="AyhamJo7" title="AyhamJo7" /></a>
<a href="https://github.com/Vineetpandey0"><img src="https://avatars.githubusercontent.com/u/184404216?v=4&amp;s=80" width="40" height="40" alt="Vineetpandey0" title="Vineetpandey0" /></a>
<a href="https://github.com/Satyanshgaur"><img src="https://avatars.githubusercontent.com/u/166907211?v=4&amp;s=80" width="40" height="40" alt="Satyanshgaur" title="Satyanshgaur" /></a>
<a href="https://github.com/KiranSinha872"><img src="https://avatars.githubusercontent.com/u/231606215?v=4&amp;s=80" width="40" height="40" alt="KiranSinha872" title="KiranSinha872" /></a>
<a href="https://github.com/Divyanshgupta2580"><img src="https://avatars.githubusercontent.com/u/223312605?v=4&amp;s=80" width="40" height="40" alt="Divyanshgupta2580" title="Divyanshgupta2580" /></a>
</p>
<!-- wall:contributors:end -->

Everyone who starred it, thank you:

<!-- wall:stars:start -->
<p>
<a href="https://github.com/vyasanbmathew2008"><img src="https://avatars.githubusercontent.com/u/285423314?v=4&amp;s=80" width="40" height="40" alt="vyasanbmathew2008" title="vyasanbmathew2008" /></a>
<a href="https://github.com/fraisasghar"><img src="https://avatars.githubusercontent.com/u/223228391?v=4&amp;s=80" width="40" height="40" alt="fraisasghar" title="fraisasghar" /></a>
<a href="https://github.com/Adjureee"><img src="https://avatars.githubusercontent.com/u/167066974?v=4&amp;s=80" width="40" height="40" alt="Adjureee" title="Adjureee" /></a>
<a href="https://github.com/d-kavinraja"><img src="https://avatars.githubusercontent.com/u/119875375?v=4&amp;s=80" width="40" height="40" alt="d-kavinraja" title="d-kavinraja" /></a>
<a href="https://github.com/lifebeginner0-bot"><img src="https://avatars.githubusercontent.com/u/272412857?v=4&amp;s=80" width="40" height="40" alt="lifebeginner0-bot" title="lifebeginner0-bot" /></a>
<a href="https://github.com/Zakii360"><img src="https://avatars.githubusercontent.com/u/269820836?v=4&amp;s=80" width="40" height="40" alt="Zakii360" title="Zakii360" /></a>
<a href="https://github.com/NodeNexus"><img src="https://avatars.githubusercontent.com/u/175319203?v=4&amp;s=80" width="40" height="40" alt="NodeNexus" title="NodeNexus" /></a>
<a href="https://github.com/mithunlingala30"><img src="https://avatars.githubusercontent.com/u/236995601?v=4&amp;s=80" width="40" height="40" alt="mithunlingala30" title="mithunlingala30" /></a>
<a href="https://github.com/TarunMR007"><img src="https://avatars.githubusercontent.com/u/209085915?v=4&amp;s=80" width="40" height="40" alt="TarunMR007" title="TarunMR007" /></a>
<a href="https://github.com/brunnoceo"><img src="https://avatars.githubusercontent.com/u/362584142?v=4&amp;s=80" width="40" height="40" alt="brunnoceo" title="brunnoceo" /></a>
<a href="https://github.com/sreenidhbonagiri"><img src="https://avatars.githubusercontent.com/u/67754320?v=4&amp;s=80" width="40" height="40" alt="sreenidhbonagiri" title="sreenidhbonagiri" /></a>
<a href="https://github.com/thirteen88-GIT"><img src="https://avatars.githubusercontent.com/u/290708538?v=4&amp;s=80" width="40" height="40" alt="thirteen88-GIT" title="thirteen88-GIT" /></a>
<a href="https://github.com/Devanshu-Saini-07"><img src="https://avatars.githubusercontent.com/u/183223111?v=4&amp;s=80" width="40" height="40" alt="Devanshu-Saini-07" title="Devanshu-Saini-07" /></a>
<a href="https://github.com/TAN1920-1"><img src="https://avatars.githubusercontent.com/u/195297377?v=4&amp;s=80" width="40" height="40" alt="TAN1920-1" title="TAN1920-1" /></a>
<a href="https://github.com/TanayHingane"><img src="https://avatars.githubusercontent.com/u/157800375?v=4&amp;s=80" width="40" height="40" alt="TanayHingane" title="TanayHingane" /></a>
<a href="https://github.com/leaderfrank"><img src="https://avatars.githubusercontent.com/u/19779854?v=4&amp;s=80" width="40" height="40" alt="leaderfrank" title="leaderfrank" /></a>
<a href="https://github.com/mudassiralladatkhan"><img src="https://avatars.githubusercontent.com/u/208343323?v=4&amp;s=80" width="40" height="40" alt="mudassiralladatkhan" title="mudassiralladatkhan" /></a>
<a href="https://github.com/jy7lsna"><img src="https://avatars.githubusercontent.com/u/121849188?v=4&amp;s=80" width="40" height="40" alt="jy7lsna" title="jy7lsna" /></a>
<a href="https://github.com/thanos-titan"><img src="https://avatars.githubusercontent.com/u/308982418?v=4&amp;s=80" width="40" height="40" alt="thanos-titan" title="thanos-titan" /></a>
<a href="https://github.com/Sri99varsan"><img src="https://avatars.githubusercontent.com/u/98585195?v=4&amp;s=80" width="40" height="40" alt="Sri99varsan" title="Sri99varsan" /></a>
<a href="https://github.com/rags49"><img src="https://avatars.githubusercontent.com/u/2673868?v=4&amp;s=80" width="40" height="40" alt="rags49" title="rags49" /></a>
<a href="https://github.com/mystictrio003-del"><img src="https://avatars.githubusercontent.com/u/299429787?v=4&amp;s=80" width="40" height="40" alt="mystictrio003-del" title="mystictrio003-del" /></a>
<a href="https://github.com/sahitya1903"><img src="https://avatars.githubusercontent.com/u/83616018?v=4&amp;s=80" width="40" height="40" alt="sahitya1903" title="sahitya1903" /></a>
<a href="https://github.com/harshi27-droid"><img src="https://avatars.githubusercontent.com/u/177484046?v=4&amp;s=80" width="40" height="40" alt="harshi27-droid" title="harshi27-droid" /></a>
<a href="https://github.com/rohitdeshmukh27"><img src="https://avatars.githubusercontent.com/u/67185938?v=4&amp;s=80" width="40" height="40" alt="rohitdeshmukh27" title="rohitdeshmukh27" /></a>
<a href="https://github.com/MerrickHayes"><img src="https://avatars.githubusercontent.com/u/174679699?v=4&amp;s=80" width="40" height="40" alt="MerrickHayes" title="MerrickHayes" /></a>
<a href="https://github.com/rodrigomourapinto"><img src="https://avatars.githubusercontent.com/u/174130487?v=4&amp;s=80" width="40" height="40" alt="rodrigomourapinto" title="rodrigomourapinto" /></a>
<a href="https://github.com/amanda09486-sudo"><img src="https://avatars.githubusercontent.com/u/359854545?v=4&amp;s=80" width="40" height="40" alt="amanda09486-sudo" title="amanda09486-sudo" /></a>
<a href="https://github.com/ehsaanullah0"><img src="https://avatars.githubusercontent.com/u/225146296?v=4&amp;s=80" width="40" height="40" alt="ehsaanullah0" title="ehsaanullah0" /></a>
<a href="https://github.com/SuyogMagar"><img src="https://avatars.githubusercontent.com/u/95170582?v=4&amp;s=80" width="40" height="40" alt="SuyogMagar" title="SuyogMagar" /></a>
<a href="https://github.com/alexandereyyey-prog"><img src="https://avatars.githubusercontent.com/u/295306620?v=4&amp;s=80" width="40" height="40" alt="alexandereyyey-prog" title="alexandereyyey-prog" /></a>
<a href="https://github.com/nothingcodex"><img src="https://avatars.githubusercontent.com/u/357257574?v=4&amp;s=80" width="40" height="40" alt="nothingcodex" title="nothingcodex" /></a>
<a href="https://github.com/moneyandxtc"><img src="https://avatars.githubusercontent.com/u/336505768?v=4&amp;s=80" width="40" height="40" alt="moneyandxtc" title="moneyandxtc" /></a>
<a href="https://github.com/rfoffshore"><img src="https://avatars.githubusercontent.com/u/344492851?v=4&amp;s=80" width="40" height="40" alt="rfoffshore" title="rfoffshore" /></a>
<a href="https://github.com/royalpriest"><img src="https://avatars.githubusercontent.com/u/88779808?v=4&amp;s=80" width="40" height="40" alt="royalpriest" title="royalpriest" /></a>
<a href="https://github.com/Sakhiur2022"><img src="https://avatars.githubusercontent.com/u/116958704?v=4&amp;s=80" width="40" height="40" alt="Sakhiur2022" title="Sakhiur2022" /></a>
<a href="https://github.com/ft-mammoo"><img src="https://avatars.githubusercontent.com/u/150529462?v=4&amp;s=80" width="40" height="40" alt="ft-mammoo" title="ft-mammoo" /></a>
<a href="https://github.com/The-illusion-mag"><img src="https://avatars.githubusercontent.com/u/110283617?v=4&amp;s=80" width="40" height="40" alt="The-illusion-mag" title="The-illusion-mag" /></a>
<a href="https://github.com/piracyiskey"><img src="https://avatars.githubusercontent.com/u/164041972?v=4&amp;s=80" width="40" height="40" alt="piracyiskey" title="piracyiskey" /></a>
<a href="https://github.com/Gledson-z"><img src="https://avatars.githubusercontent.com/u/201022241?v=4&amp;s=80" width="40" height="40" alt="Gledson-z" title="Gledson-z" /></a>
<a href="https://github.com/littleghost16"><img src="https://avatars.githubusercontent.com/u/317137731?v=4&amp;s=80" width="40" height="40" alt="littleghost16" title="littleghost16" /></a>
<a href="https://github.com/perashanid"><img src="https://avatars.githubusercontent.com/u/155494150?v=4&amp;s=80" width="40" height="40" alt="perashanid" title="perashanid" /></a>
<a href="https://github.com/hasanhuseyinakin"><img src="https://avatars.githubusercontent.com/u/165583469?v=4&amp;s=80" width="40" height="40" alt="hasanhuseyinakin" title="hasanhuseyinakin" /></a>
<a href="https://github.com/pirmber"><img src="https://avatars.githubusercontent.com/u/201049843?v=4&amp;s=80" width="40" height="40" alt="pirmber" title="pirmber" /></a>
<a href="https://github.com/Abishek0070"><img src="https://avatars.githubusercontent.com/u/221973912?v=4&amp;s=80" width="40" height="40" alt="Abishek0070" title="Abishek0070" /></a>
<a href="https://github.com/Daniele-Cangi"><img src="https://avatars.githubusercontent.com/u/217463740?v=4&amp;s=80" width="40" height="40" alt="Daniele-Cangi" title="Daniele-Cangi" /></a>
<a href="https://github.com/freeopensourcesorftwarelover"><img src="https://avatars.githubusercontent.com/u/354397807?v=4&amp;s=80" width="40" height="40" alt="freeopensourcesorftwarelover" title="freeopensourcesorftwarelover" /></a>
<a href="https://github.com/SrivarsanK"><img src="https://avatars.githubusercontent.com/u/199361054?v=4&amp;s=80" width="40" height="40" alt="SrivarsanK" title="SrivarsanK" /></a>
<a href="https://github.com/DMS-Menula"><img src="https://avatars.githubusercontent.com/u/186381241?v=4&amp;s=80" width="40" height="40" alt="DMS-Menula" title="DMS-Menula" /></a>
<a href="https://github.com/senoritekoti"><img src="https://avatars.githubusercontent.com/u/319553613?v=4&amp;s=80" width="40" height="40" alt="senoritekoti" title="senoritekoti" /></a>
<a href="https://github.com/iyawnnn"><img src="https://avatars.githubusercontent.com/u/151660400?v=4&amp;s=80" width="40" height="40" alt="iyawnnn" title="iyawnnn" /></a>
<a href="https://github.com/rudra-xi"><img src="https://avatars.githubusercontent.com/u/164514144?v=4&amp;s=80" width="40" height="40" alt="rudra-xi" title="rudra-xi" /></a>
<a href="https://github.com/MdArman09"><img src="https://avatars.githubusercontent.com/u/141524426?v=4&amp;s=80" width="40" height="40" alt="MdArman09" title="MdArman09" /></a>
<a href="https://github.com/deadsyntax"><img src="https://avatars.githubusercontent.com/u/244916980?v=4&amp;s=80" width="40" height="40" alt="deadsyntax" title="deadsyntax" /></a>
<a href="https://github.com/movendu1"><img src="https://avatars.githubusercontent.com/u/207234383?v=4&amp;s=80" width="40" height="40" alt="movendu1" title="movendu1" /></a>
<a href="https://github.com/abinasharma001"><img src="https://avatars.githubusercontent.com/u/83633679?v=4&amp;s=80" width="40" height="40" alt="abinasharma001" title="abinasharma001" /></a>
<a href="https://github.com/jamiejustcodes"><img src="https://avatars.githubusercontent.com/u/306206816?v=4&amp;s=80" width="40" height="40" alt="jamiejustcodes" title="jamiejustcodes" /></a>
<a href="https://github.com/khalidabdifetah9"><img src="https://avatars.githubusercontent.com/u/312366118?v=4&amp;s=80" width="40" height="40" alt="khalidabdifetah9" title="khalidabdifetah9" /></a>
<a href="https://github.com/spideythedev"><img src="https://avatars.githubusercontent.com/u/221688867?v=4&amp;s=80" width="40" height="40" alt="spideythedev" title="spideythedev" /></a>
<a href="https://github.com/fmoorenoo"><img src="https://avatars.githubusercontent.com/u/151165920?v=4&amp;s=80" width="40" height="40" alt="fmoorenoo" title="fmoorenoo" /></a>
<a href="https://github.com/krishty21"><img src="https://avatars.githubusercontent.com/u/179387436?v=4&amp;s=80" width="40" height="40" alt="krishty21" title="krishty21" /></a>
<a href="https://github.com/AMRITO-KUNDU"><img src="https://avatars.githubusercontent.com/u/158552346?v=4&amp;s=80" width="40" height="40" alt="AMRITO-KUNDU" title="AMRITO-KUNDU" /></a>
<a href="https://github.com/punit2911"><img src="https://avatars.githubusercontent.com/u/144655592?v=4&amp;s=80" width="40" height="40" alt="punit2911" title="punit2911" /></a>
<a href="https://github.com/navadeep0508"><img src="https://avatars.githubusercontent.com/u/199091183?v=4&amp;s=80" width="40" height="40" alt="navadeep0508" title="navadeep0508" /></a>
<a href="https://github.com/ampratapsingh"><img src="https://avatars.githubusercontent.com/u/179601648?v=4&amp;s=80" width="40" height="40" alt="ampratapsingh" title="ampratapsingh" /></a>
<a href="https://github.com/abhigyan6"><img src="https://avatars.githubusercontent.com/u/84132249?v=4&amp;s=80" width="40" height="40" alt="abhigyan6" title="abhigyan6" /></a>
<a href="https://github.com/Dark-Brain07"><img src="https://avatars.githubusercontent.com/u/85172976?v=4&amp;s=80" width="40" height="40" alt="Dark-Brain07" title="Dark-Brain07" /></a>
<a href="https://github.com/Aurokrishnaa"><img src="https://avatars.githubusercontent.com/u/191313144?v=4&amp;s=80" width="40" height="40" alt="Aurokrishnaa" title="Aurokrishnaa" /></a>
<a href="https://github.com/ARYA-mgc"><img src="https://avatars.githubusercontent.com/u/183252046?v=4&amp;s=80" width="40" height="40" alt="ARYA-mgc" title="ARYA-mgc" /></a>
<a href="https://github.com/akash3893"><img src="https://avatars.githubusercontent.com/u/353268786?v=4&amp;s=80" width="40" height="40" alt="akash3893" title="akash3893" /></a>
<a href="https://github.com/henry9438"><img src="https://avatars.githubusercontent.com/u/353799493?v=4&amp;s=80" width="40" height="40" alt="henry9438" title="henry9438" /></a>
<a href="https://github.com/Jinwookaisel"><img src="https://avatars.githubusercontent.com/u/283231218?v=4&amp;s=80" width="40" height="40" alt="Jinwookaisel" title="Jinwookaisel" /></a>
<a href="https://github.com/mauriciospark"><img src="https://avatars.githubusercontent.com/u/60632158?v=4&amp;s=80" width="40" height="40" alt="mauriciospark" title="mauriciospark" /></a>
<a href="https://github.com/screengui"><img src="https://avatars.githubusercontent.com/u/134831841?v=4&amp;s=80" width="40" height="40" alt="screengui" title="screengui" /></a>
<a href="https://github.com/ThomasWack"><img src="https://avatars.githubusercontent.com/u/264466934?v=4&amp;s=80" width="40" height="40" alt="ThomasWack" title="ThomasWack" /></a>
<a href="https://github.com/rrsd2769"><img src="https://avatars.githubusercontent.com/u/174997233?v=4&amp;s=80" width="40" height="40" alt="rrsd2769" title="rrsd2769" /></a>
<a href="https://github.com/Professor-101"><img src="https://avatars.githubusercontent.com/u/277202135?v=4&amp;s=80" width="40" height="40" alt="Professor-101" title="Professor-101" /></a>
<a href="https://github.com/andriymelnyk1997"><img src="https://avatars.githubusercontent.com/u/46633744?v=4&amp;s=80" width="40" height="40" alt="andriymelnyk1997" title="andriymelnyk1997" /></a>
<a href="https://github.com/infinityRazor3"><img src="https://avatars.githubusercontent.com/u/351104737?v=4&amp;s=80" width="40" height="40" alt="infinityRazor3" title="infinityRazor3" /></a>
<a href="https://github.com/sarbatra3"><img src="https://avatars.githubusercontent.com/u/352874139?v=4&amp;s=80" width="40" height="40" alt="sarbatra3" title="sarbatra3" /></a>
<a href="https://github.com/sarang-devb"><img src="https://avatars.githubusercontent.com/u/353216818?v=4&amp;s=80" width="40" height="40" alt="sarang-devb" title="sarang-devb" /></a>
<a href="https://github.com/dr1node"><img src="https://avatars.githubusercontent.com/u/235500152?v=4&amp;s=80" width="40" height="40" alt="dr1node" title="dr1node" /></a>
<a href="https://github.com/gogozza11"><img src="https://avatars.githubusercontent.com/u/273905449?v=4&amp;s=80" width="40" height="40" alt="gogozza11" title="gogozza11" /></a>
<a href="https://github.com/braachcc"><img src="https://avatars.githubusercontent.com/u/353682133?v=4&amp;s=80" width="40" height="40" alt="braachcc" title="braachcc" /></a>
<a href="https://github.com/atjos"><img src="https://avatars.githubusercontent.com/u/65507292?v=4&amp;s=80" width="40" height="40" alt="atjos" title="atjos" /></a>
<a href="https://github.com/lowlifecodezero"><img src="https://avatars.githubusercontent.com/u/353807470?v=4&amp;s=80" width="40" height="40" alt="lowlifecodezero" title="lowlifecodezero" /></a>
<a href="https://github.com/lartesh2"><img src="https://avatars.githubusercontent.com/u/353804809?v=4&amp;s=80" width="40" height="40" alt="lartesh2" title="lartesh2" /></a>
<a href="https://github.com/lovesmesjhy3"><img src="https://avatars.githubusercontent.com/u/353794131?v=4&amp;s=80" width="40" height="40" alt="lovesmesjhy3" title="lovesmesjhy3" /></a>
<a href="https://github.com/kdbewn23"><img src="https://avatars.githubusercontent.com/u/353790502?v=4&amp;s=80" width="40" height="40" alt="kdbewn23" title="kdbewn23" /></a>
<a href="https://github.com/callmevanshh"><img src="https://avatars.githubusercontent.com/u/143322008?v=4&amp;s=80" width="40" height="40" alt="callmevanshh" title="callmevanshh" /></a>
<a href="https://github.com/PrasannaSaiS"><img src="https://avatars.githubusercontent.com/u/167334438?v=4&amp;s=80" width="40" height="40" alt="PrasannaSaiS" title="PrasannaSaiS" /></a>
<a href="https://github.com/doom-cli"><img src="https://avatars.githubusercontent.com/u/266218443?v=4&amp;s=80" width="40" height="40" alt="doom-cli" title="doom-cli" /></a>
<a href="https://github.com/jay23606"><img src="https://avatars.githubusercontent.com/u/4602056?v=4&amp;s=80" width="40" height="40" alt="jay23606" title="jay23606" /></a>
<a href="https://github.com/notalkonlyxtc"><img src="https://avatars.githubusercontent.com/u/335617621?v=4&amp;s=80" width="40" height="40" alt="notalkonlyxtc" title="notalkonlyxtc" /></a>
<a href="https://github.com/tkersey"><img src="https://avatars.githubusercontent.com/u/217?v=4&amp;s=80" width="40" height="40" alt="tkersey" title="tkersey" /></a>
<a href="https://github.com/pa-ulander"><img src="https://avatars.githubusercontent.com/u/1719300?v=4&amp;s=80" width="40" height="40" alt="pa-ulander" title="pa-ulander" /></a>
<a href="https://github.com/yueffhjg"><img src="https://avatars.githubusercontent.com/u/352319362?v=4&amp;s=80" width="40" height="40" alt="yueffhjg" title="yueffhjg" /></a>
<a href="https://github.com/mzainulabideendev"><img src="https://avatars.githubusercontent.com/u/325703180?v=4&amp;s=80" width="40" height="40" alt="mzainulabideendev" title="mzainulabideendev" /></a>
<a href="https://github.com/Armen5570"><img src="https://avatars.githubusercontent.com/u/286051936?v=4&amp;s=80" width="40" height="40" alt="Armen5570" title="Armen5570" /></a>
<a href="https://github.com/Ernest-Kosmatko"><img src="https://avatars.githubusercontent.com/u/284277315?v=4&amp;s=80" width="40" height="40" alt="Ernest-Kosmatko" title="Ernest-Kosmatko" /></a>
<a href="https://github.com/ozrd"><img src="https://avatars.githubusercontent.com/u/272019955?v=4&amp;s=80" width="40" height="40" alt="ozrd" title="ozrd" /></a>
<a href="https://github.com/clementbouni-arch"><img src="https://avatars.githubusercontent.com/u/237706224?v=4&amp;s=80" width="40" height="40" alt="clementbouni-arch" title="clementbouni-arch" /></a>
<a href="https://github.com/BhuwanJoshi-01"><img src="https://avatars.githubusercontent.com/u/109661126?v=4&amp;s=80" width="40" height="40" alt="BhuwanJoshi-01" title="BhuwanJoshi-01" /></a>
<a href="https://github.com/nopedal"><img src="https://avatars.githubusercontent.com/u/84512230?v=4&amp;s=80" width="40" height="40" alt="nopedal" title="nopedal" /></a>
<a href="https://github.com/codeby-Vishwajeet"><img src="https://avatars.githubusercontent.com/u/280482873?v=4&amp;s=80" width="40" height="40" alt="codeby-Vishwajeet" title="codeby-Vishwajeet" /></a>
<a href="https://github.com/NathanX23"><img src="https://avatars.githubusercontent.com/u/201589790?v=4&amp;s=80" width="40" height="40" alt="NathanX23" title="NathanX23" /></a>
<a href="https://github.com/Juan-Miguel-alvarado"><img src="https://avatars.githubusercontent.com/u/109107814?v=4&amp;s=80" width="40" height="40" alt="Juan-Miguel-alvarado" title="Juan-Miguel-alvarado" /></a>
<a href="https://github.com/Berserk-hub150"><img src="https://avatars.githubusercontent.com/u/89993099?v=4&amp;s=80" width="40" height="40" alt="Berserk-hub150" title="Berserk-hub150" /></a>
<a href="https://github.com/Kukzze"><img src="https://avatars.githubusercontent.com/u/91667682?v=4&amp;s=80" width="40" height="40" alt="Kukzze" title="Kukzze" /></a>
<a href="https://github.com/gotkunal15"><img src="https://avatars.githubusercontent.com/u/311084442?v=4&amp;s=80" width="40" height="40" alt="gotkunal15" title="gotkunal15" /></a>
<a href="https://github.com/samertall"><img src="https://avatars.githubusercontent.com/u/52387110?v=4&amp;s=80" width="40" height="40" alt="samertall" title="samertall" /></a>
<a href="https://github.com/ryugacodesgit"><img src="https://avatars.githubusercontent.com/u/349170142?v=4&amp;s=80" width="40" height="40" alt="ryugacodesgit" title="ryugacodesgit" /></a>
<a href="https://github.com/ineedfoundmyway"><img src="https://avatars.githubusercontent.com/u/329826984?v=4&amp;s=80" width="40" height="40" alt="ineedfoundmyway" title="ineedfoundmyway" /></a>
<a href="https://github.com/rust-spielberg"><img src="https://avatars.githubusercontent.com/u/288422319?v=4&amp;s=80" width="40" height="40" alt="rust-spielberg" title="rust-spielberg" /></a>
<a href="https://github.com/Suraj-codes1410"><img src="https://avatars.githubusercontent.com/u/196093439?v=4&amp;s=80" width="40" height="40" alt="Suraj-codes1410" title="Suraj-codes1410" /></a>
<a href="https://github.com/leduc121"><img src="https://avatars.githubusercontent.com/u/143080413?v=4&amp;s=80" width="40" height="40" alt="leduc121" title="leduc121" /></a>
<a href="https://github.com/pranishkoirala90394"><img src="https://avatars.githubusercontent.com/u/334437461?v=4&amp;s=80" width="40" height="40" alt="pranishkoirala90394" title="pranishkoirala90394" /></a>
<a href="https://github.com/marlone-prog"><img src="https://avatars.githubusercontent.com/u/345758342?v=4&amp;s=80" width="40" height="40" alt="marlone-prog" title="marlone-prog" /></a>
<a href="https://github.com/bishal-og"><img src="https://avatars.githubusercontent.com/u/336500620?v=4&amp;s=80" width="40" height="40" alt="bishal-og" title="bishal-og" /></a>
<a href="https://github.com/bat-verse"><img src="https://avatars.githubusercontent.com/u/310876741?v=4&amp;s=80" width="40" height="40" alt="bat-verse" title="bat-verse" /></a>
<a href="https://github.com/ChakraDev1999"><img src="https://avatars.githubusercontent.com/u/257418439?v=4&amp;s=80" width="40" height="40" alt="ChakraDev1999" title="ChakraDev1999" /></a>
<a href="https://github.com/AlexOesTech"><img src="https://avatars.githubusercontent.com/u/257420406?v=4&amp;s=80" width="40" height="40" alt="AlexOesTech" title="AlexOesTech" /></a>
<a href="https://github.com/nerfsaksham"><img src="https://avatars.githubusercontent.com/u/325280059?v=4&amp;s=80" width="40" height="40" alt="nerfsaksham" title="nerfsaksham" /></a>
<a href="https://github.com/data-probe-1"><img src="https://avatars.githubusercontent.com/u/292077293?v=4&amp;s=80" width="40" height="40" alt="data-probe-1" title="data-probe-1" /></a>
<a href="https://github.com/anshk1234"><img src="https://avatars.githubusercontent.com/u/160382375?v=4&amp;s=80" width="40" height="40" alt="anshk1234" title="anshk1234" /></a>
<a href="https://github.com/andrefetch"><img src="https://avatars.githubusercontent.com/u/244600452?v=4&amp;s=80" width="40" height="40" alt="andrefetch" title="andrefetch" /></a>
<a href="https://github.com/LegedsDaD"><img src="https://avatars.githubusercontent.com/u/234332968?v=4&amp;s=80" width="40" height="40" alt="LegedsDaD" title="LegedsDaD" /></a>
<a href="https://github.com/binitkafle"><img src="https://avatars.githubusercontent.com/u/257916351?v=4&amp;s=80" width="40" height="40" alt="binitkafle" title="binitkafle" /></a>
<a href="https://github.com/donaldraph"><img src="https://avatars.githubusercontent.com/u/62525712?v=4&amp;s=80" width="40" height="40" alt="donaldraph" title="donaldraph" /></a>
<a href="https://github.com/Rosy-Dev"><img src="https://avatars.githubusercontent.com/u/258010841?v=4&amp;s=80" width="40" height="40" alt="Rosy-Dev" title="Rosy-Dev" /></a>
<a href="https://github.com/shaaravraghu"><img src="https://avatars.githubusercontent.com/u/195157135?v=4&amp;s=80" width="40" height="40" alt="shaaravraghu" title="shaaravraghu" /></a>
<a href="https://github.com/aksbhaskar"><img src="https://avatars.githubusercontent.com/u/153924313?v=4&amp;s=80" width="40" height="40" alt="aksbhaskar" title="aksbhaskar" /></a>
<a href="https://github.com/miyuki-05"><img src="https://avatars.githubusercontent.com/u/171423406?v=4&amp;s=80" width="40" height="40" alt="miyuki-05" title="miyuki-05" /></a>
<a href="https://github.com/Vineetpandey0"><img src="https://avatars.githubusercontent.com/u/184404216?v=4&amp;s=80" width="40" height="40" alt="Vineetpandey0" title="Vineetpandey0" /></a>
<a href="https://github.com/Satyanshgaur"><img src="https://avatars.githubusercontent.com/u/166907211?v=4&amp;s=80" width="40" height="40" alt="Satyanshgaur" title="Satyanshgaur" /></a>
<a href="https://github.com/saksham10arora-dotcom"><img src="https://avatars.githubusercontent.com/u/233152043?v=4&amp;s=80" width="40" height="40" alt="saksham10arora-dotcom" title="saksham10arora-dotcom" /></a>
</p>
<!-- wall:stars:end -->

Using ECX for something? [Tell us](https://github.com/saksham10arora-dotcom/everything-claude-codex/issues/new?title=Add%20me%20to%20the%20ECX%20wall) and you go on the wall at [saksham.digital/ecx](https://saksham.digital/ecx#wall).

## Star history

<a href="https://star-history.com/#saksham10arora-dotcom/everything-claude-codex&Date">
  <img src="https://api.star-history.com/svg?repos=saksham10arora-dotcom/everything-claude-codex&type=Date" alt="Star history" width="100%" />
</a>

## License

MIT. Take it, fork it, make it yours. If it saves you time, a star helps other people find it.
