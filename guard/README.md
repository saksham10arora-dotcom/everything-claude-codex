# ECX guard

The danger guard from [ECX](https://github.com/saksham10arora-dotcom/everything-claude-codex) on its own. It checks every Bash command Claude Code is about to run:

- **Blocks** commands that would wipe a disk or your home folder, such as `rm -rf ~` or `rm -rf /`.
- **Asks you first** before force pushes, recursive deletes, discarding uncommitted work (only when the repo has changes), `git clean`, and cloud or database wipes such as `terraform destroy`, `kubectl delete`, `aws s3 rm --recursive`, `prisma migrate reset` or `DROP TABLE`.
- **Lets everything else through.** On 21,583 real commands from six months of use it asked on 2.7% and blocked 0.04%.

It caught 50 of 50 destructive commands rebuilt from public reports of coding agents wiping data ([benchmark](https://github.com/saksham10arora-dotcom/everything-claude-codex/blob/main/bench/guard/RESULTS.md)).

Install in Claude Code:

```text
/plugin install ecx-guard --marketplace saksham10arora-dotcom/everything-claude-codex
```

It runs locally with Python 3 (`python3` or `python` on your `PATH`) and sends nothing anywhere. The full ECX setup (one memory for every coding agent, skills, notes search, phone access) is at https://github.com/saksham10arora-dotcom/everything-claude-codex.
