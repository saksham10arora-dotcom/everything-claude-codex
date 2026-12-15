# Your first handoff

Five minutes to see the core idea of ECX work on your machine: tell Codex something, then ask Claude about it, and Claude knows without reading a file.

## Before you start

- ECX installed: `./install.sh --vault ~/vault --name Ada` (any vault path works).
- `~/ecx/bin/ecx doctor` shows `Codex: agent-sync` as passing. If it fails, open Codex in the vault, type `/hooks` and press `t` to trust the ECX hooks.

## 1. Tell Codex a fact

```bash
cd ~/vault && codex
```

Type, or say it with Codex voice:

```text
The codeword for today is mango-42. Just remember it.
```

## 2. Ask Claude

In a new terminal:

```bash
cd ~/vault && claude
```

```text
What codeword did I give Codex?
```

**Expected:** Claude answers `mango-42` at once, with no tool calls. Before your message reached Claude, the agent-sync hook added the newest Codex turns as context, marked as data from the other agent.

## 3. Try mail between the agents

Mail is for things one agent wants the other to act on. In Claude:

```text
Mail Codex: please list the three newest files in inbox/.
```

Claude runs `sync.py send --from claude --to codex ...`. Your next message to Codex arrives with that mail attached, and the whole exchange is written to `agents/AGENT_CHAT.md` in your vault so you can read it later.

From a terminal you can do the same by hand:

```bash
python3 ~/ecx/agent-sync/sync.py send --from claude --to codex "hello from the terminal"
python3 ~/ecx/agent-sync/sync.py inbox --me codex --peek
```

On Windows, use `python` instead of `python3`.

## If it did not work

| What you saw | Why | Fix |
|---|---|---|
| Claude says it has no idea | The Claude hook is not in this vault's `.claude/settings.json`, or Claude was opened outside the vault | Open Claude in the vault folder; run `ecx doctor` |
| Codex never shows Claude's mail | Codex has not trusted the hooks yet | In Codex: `/hooks`, press `t` |
| Claude sees turns from an old chat | agent-sync shows only turns since the last message you sent Claude, from the last day | Send one more message to Codex, then ask again |

More fixes: [troubleshooting](troubleshooting.md).
