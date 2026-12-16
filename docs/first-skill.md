# Write your first skill

A skill in ECX is one folder with one `SKILL.md` file in it. No code, no build step. The file tells the agent three things: when to use the skill, what to read or do, and what the answer should look like.

This guide walks through a real one, `/standup`, which ships in [ecx-personal-os](https://github.com/saksham10arora-dotcom/ecx-personal-os) (the maintainer's own workflow skills). Every part of it is shown below. By the end you will have written your own, linked it into Claude Code and Codex, and tested that it actually triggers.

## The shape of a skill

Every skill lives at `skills/<name>/SKILL.md`:

```text
skills/
  standup/
    SKILL.md
```

The folder name is the skill name. Keep it short, lowercase, and hyphenated if it needs two words (`debug-loop`, not `Debug Loop`).

## Step 1: the frontmatter decides when it fires

The top of `SKILL.md` is YAML frontmatter with exactly two fields:

```markdown
---
name: standup
description: Use when the user says "/standup", "standup", "stand-up", "daily standup", "what did I do yesterday", "what am I doing today", "what are my blockers", or wants a quick standup summary
---
```

- `name` matches the folder name.
- `description` is the trigger. The agent reads descriptions to decide whether a request matches a skill, so write it as a list of things a person would actually say, starting with "Use when the user says...". Include the slash form (`/standup`) and the plain-English forms. A vague description ("helps with daily updates") will not fire reliably; the exact phrases will.

This is the part most first skills get wrong. If your skill never triggers, the description is the first place to look.

## Step 2: the body says what to do

After the frontmatter, write plain instructions. `/standup` is a good model because it has the three parts every skill needs:

**What to read.** Name the exact files, so the agent does not go exploring:

```markdown
Read in parallel:
1. `daily/<yesterday>.md`: what was done yesterday
2. `daily/<today>.md`: what is planned for today
3. `.remember/hot.md`: active projects, tracks, hard rules (blockers live here)

Date arithmetic: yesterday = today - 1 calendar day. Use ISO format `YYYY-MM-DD` for filenames.
```

Note the date rule. Anything the agent would otherwise have to guess (date maths, filename formats, which folder) belongs in the skill, written once.

**The exact output.** Show the shape, not a description of the shape:

```markdown
## Output (exactly this, no intro)

**STANDUP: <date>**

### Yesterday
One bullet per item found in yesterday's daily note. If the file is missing: "No note for <date>."

### Today
One bullet per item found in today's daily note. If the file is missing: "No note for <date>."

### Blockers
One bullet per blocker found across today's daily note and `.remember/hot.md`. If none appear: "None."
```

Every section has a fallback for the empty case. A skill that only describes the happy path will improvise on the first missing file.

**The rules.** The guardrails that keep the output honest:

```markdown
## Rules
- Never invent items. Every bullet must trace directly to text in one of the three files.
- Do not summarise, paraphrase beyond light clean-up, or merge items from different files.
- If a file does not exist, say so in one line and move on. Do not error.
- Keep each bullet to one line; drop markdown formatting noise (extra `#`, `---` dividers).
- Do not add commentary, greetings, or follow-up questions after the three sections.
```

"Never invent" and "say so and move on" are worth copying into almost any skill that reads your notes.

## Step 3: write your own

Copy the pattern, not the topic. Say you want a `/gratitude` skill that pulls three good things from today's note:

```bash
mkdir -p skills/gratitude
```

```markdown
---
name: gratitude
description: Use when the user says "/gratitude", "gratitude", "three good things", or asks what went well today
---

# /gratitude: three good things from today

Read `daily/<today>.md` (ISO format `YYYY-MM-DD`).

## Output (exactly this, no intro)

**GRATITUDE: <date>**

- <one good thing, in the words of the note>
- <a second one>
- <a third one>

If the note has fewer than three, list what is there and stop.
If there is no note for today: "No note for <date> yet."

## Rules
- Only use items that appear in today's note. Never invent a good thing.
- Keep each bullet to one line.
- No commentary after the list.
```

## Step 4: link it in

Re-run the installer. It links every folder in `skills/`, so your new skill shows up in both Claude Code and Codex:

```bash
./install.sh
```

On Windows, re-run `./install.sh` from Git Bash, the same as on macOS and Linux.

## Step 5: test it in both agents

Give the skill something real to read. In your vault, make sure today's note exists:

```bash
mkdir -p daily
[ -e "daily/$(date +%F).md" ] || printf -- '- Shipped the first-skill guide\n- Blocked on review\n' > "daily/$(date +%F).md"
```

Then, in Claude Code opened in the vault:

```text
/gratitude
```

You should get the `GRATITUDE:` block with the items from today's note, and nothing else. Then try a trigger phrase instead of the slash form:

```text
what went well today?
```

If the same format comes back, the description is doing its job. Repeat both checks in Codex. A skill that works in one agent and not the other usually means the installer has not been re-run since you added the folder.

Test the empty case too: rename today's note, run `/gratitude` again, and check you get "No note for <date> yet." instead of an invented list. Put the note back afterwards.

## Before you open a PR

- One skill (or one docs change) per PR, linked to its issue with `Closes #N`.
- Run the tests: `python3 -m unittest discover -s tests -v` (`python` on Windows).
- Be able to explain every line. AI help is fine; a PR you cannot answer questions about will be closed.

## If it did not work

| What you saw | Why | Fix |
|---|---|---|
| The skill never triggers | The `description` does not contain the phrases you are typing | Add the exact phrases, starting with "Use when the user says..." |
| It triggers in Claude Code but not Codex (or the reverse) | The installer has not linked the new folder yet | Re-run `./install.sh` |
| The output format drifts | The skill describes the output instead of showing it | Paste the exact output shape into the skill, with fallbacks for empty cases |
| It invents items | No honesty rule in the skill | Add "Never invent items" and a missing-file fallback |
