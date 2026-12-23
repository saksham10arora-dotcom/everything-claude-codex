# Cross-model review: let a second lab's model check your agent

Asking the same agent "are you sure?" rarely finds its mistakes, because it reviews with the same blind spots it wrote with. A model from another lab, given the same diff, is much more likely to see them. The Claude Code team gives the same advice: have a second agent review the plan, or use a different model for review.

This guide covers three ways to do it, from zero setup to fully automatic.

## 1. No setup: paste the diff

After Claude Code (or Codex) finishes a change, open the other agent in the same repo and send:

```text
Another agent just made the change in `git diff main`. Review it as if you will be paged when it breaks.
1. Run the tests, then read the diff line by line.
2. List every bug, missed case or risky assumption, each with the file and line and how you confirmed it
   (a command, a test, a source). Skip style comments.
3. If you find nothing, say what you checked and how. "Looks good" is not a review.
```

The important part is step 2: ask for evidence, not opinions. Reviews without evidence turn into two models agreeing politely.

## 2. Plan blind, then critique

Most expensive mistakes are made in the plan, before any code. Ask both agents for a plan **separately**, without showing either the other's, then give each the other's plan:

```text
Here is another agent's plan for the same task. Do not merge it with yours yet.
1. Where is it wrong or missing something? Show why: a file, a test, a command's output.
2. What does it do better than your plan?
3. Now write one plan that keeps the best of both, and list any point where you still disagree.
```

Planning blind matters: once a model has seen another plan, it mostly edits that one instead of thinking for itself.

## 3. Rules that keep two agents honest

If you let two agents work together, these rules stop the usual failure, where one gives in because the other sounds confident:

- **Disagree with evidence.** An objection needs a test, a command's output, or a file and line. So does settling it.
- **Never concede without new evidence.** Changing your mind because the other agent repeated itself is not allowed.
- **Done means verified by the other.** Each agent runs the tests and reads the other's latest changes before the task counts as done.
- **Unresolved means written down.** If evidence doesn't settle it, both positions go to you in the summary.

## 4. With ECX

ECX does most of this for Claude Code and Codex:

- **Shared context:** each agent already sees the other's newest messages, so "review what Claude just did" needs no pasting.
- **Agent mail:** one agent can send the other the diff and the review prompt above directly, and the answer comes back on the same thread.
- **Tests before done:** neither agent can finish while your tests fail.
- **The room in the [ECX desktop app](https://github.com/saksham10arora-dotcom/ecx-releases/releases/latest):** Claude, Codex and Antigravity on one goal, a blind planning round first, the evidence rules above built in, and risky actions waiting for your approval. Its first version solved 3 of 6 hard SWE-bench issues, against 2 for each agent alone ([results](../bench/duo/RESULTS.md)). Without the app, use sections 1 to 3 by hand.

Install: [README](../README.md#install-in-30-seconds). Why two models help: [They fail differently](two-models-fail-differently.md).
