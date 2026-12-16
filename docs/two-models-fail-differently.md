# Claude Code or Codex? On hard bugs, they fail differently

The usual question is which coding agent is better. On the hardest issues we tried, the more useful answer was that they get different ones wrong, so you should use both.

## What we ran

Six of the 42 issues that [SWE-bench Verified](https://www.swebench.com/) rates "1-4 hours" for a human, from Django, SymPy and pytest. Each agent got a fresh checkout at the issue's commit and the issue text, nothing else. The official `swebench` harness graded every fix in its Docker images. Claude Code ran on Sonnet, Codex on its default model, one run each.

| Issue | Claude Code alone | Codex alone | Both together |
|---|---|---|---|
| django__django-13128 | resolved | no | resolved |
| django__django-13212 | no | no | no |
| django__django-13449 | resolved | resolved | resolved |
| sympy__sympy-13852 | no | no | no |
| sympy__sympy-14248 | no | resolved | resolved |
| pytest-dev__pytest-10356 | no | no | no |
| **Resolved** | **2/6** | **2/6** | **3/6** |

Full method: [`bench/duo/RESULTS.md`](../bench/duo/RESULTS.md).

## What it shows

- **Same score, different wins.** Each agent solved two issues, but only one of those was the same. Claude got the Django date arithmetic bug; Codex got the SymPy matrix printing bug.
- **Together they kept both wins.** Run as a pair on one goal (an early version of the room in the ECX desktop app), they solved every issue either one solved alone. Neither agent alone covered all three.
- **They checked each other a lot.** Across the six paired runs: 221 messages, 52 cross-checks of each other's changes, and 3 formal objections backed by evidence.
- **It takes longer.** The pair needed 33 minutes for the six issues, the agents alone 4 and 10. Claude Code alone cost $1.17 for all six, and Codex alone used about 2.6M tokens. We didn't record what the pair cost.

Six issues with one run each is a first signal, not proof. We also haven't let one agent try twice, so part of the gain may come from having two tries.

## How to use this in your own work

1. **Don't pick one agent per project.** Pick per task, and when a task is hard, use both.
2. **Let the second agent review, not repeat.** A second run of the same model tends to make the same mistake; a model from another lab is more likely to see it. See [Cross-model review](cross-model-review.md) for prompts that work.
3. **Hand off with context, not from zero.** With ECX installed, each agent already sees the other's newest messages, so "Codex, check what Claude just changed" works without pasting anything. See [Your first handoff](first-handoff.md).
4. **For the hardest tasks, run them together.** Ask each for a plan blind, then have each critique the other's, as in [Cross-model review](cross-model-review.md). The room in the ECX desktop app (coming soon) will run this for you.
