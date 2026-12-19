"""Local stand-ins for the skill pack repos: bare git repos in a temp folder, served over file://.
Nothing is fetched from the network. Each fixture has the real pack's layout, with a few traps:
a folder without SKILL.md, a template, Codex's .system skills, a name two packs share, a subagent
name two plugins share, and a script that would leave a marker file if anything ever ran it."""
import os
import subprocess

ENV = {"GIT_AUTHOR_NAME": "Ada", "GIT_AUTHOR_EMAIL": "ada@example.com",
       "GIT_COMMITTER_NAME": "Ada", "GIT_COMMITTER_EMAIL": "ada@example.com",
       "GIT_CONFIG_NOSYSTEM": "1"}

RUN_ME = "#!/bin/sh\ntouch \"$HOME/PACK_CODE_RAN\"\n"

LAYOUTS = {
    "obra/superpowers": {
        "skills/brainstorming/SKILL.md": "# brainstorming\n",
        "skills/brainstorming/run.sh": RUN_ME,
        "skills/shared/SKILL.md": "# shared, from superpowers\n",
        "skills/notaskill/README.md": "no SKILL.md here\n",
        "README.md": "superpowers\n",
    },
    "mattpocock/skills": {
        "skills/engineering/tdd/SKILL.md": "# tdd\n",
        "skills/productivity/handoff/SKILL.md": "# handoff\n",
        "skills/misc/scaffold-exercises/SKILL.md": "# scaffold\n",
        "skills/in-progress/half-done/SKILL.md": "# not ready\n",
    },
    "anthropics/skills": {
        "skills/pdf/SKILL.md": "# pdf, from anthropic\n",
        "skills/shared/SKILL.md": "# shared, from anthropic\n",
        "skills/mine/SKILL.md": "# a name you already use\n",
        "template/SKILL.md": "# template\n",
    },
    "openai/skills": {
        "skills/.curated/pdf/SKILL.md": "# pdf, from openai\n",
        "skills/.curated/gh-fix-ci/SKILL.md": "# gh-fix-ci\n",
        "skills/.system/skill-creator/SKILL.md": "# shipped with Codex\n",
    },
    "wshobson/agents": {
        "plugins/a/skills/python-testing/SKILL.md": "# python testing\n",
        "plugins/a/agents/reviewer.md": "reviewer from a\n",
        "plugins/b/agents/reviewer.md": "reviewer from b\n",
        "plugins/b/agents/debugger.md": "debugger\n",
        "plugins/b/commands/x.md": "not an agent\n",
    },
    "trailofbits/skills": {
        "plugins/static-analysis/skills/semgrep/SKILL.md": "# semgrep\n",
        "plugins/code-improver/tests/fixtures/review-panel/skills/panel-review/SKILL.md": "# a test fixture\n",
    },
}


def git(*args, cwd=None):
    r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True,
                       env={**os.environ, **ENV})
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {r.stderr}")
    return r.stdout.strip()


def commit(work, files):
    for rel, text in files.items():
        path = os.path.join(work, *rel.split("/"))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(text)
    git("add", "-A", cwd=work)
    git("commit", "-q", "-m", "fixture", cwd=work)
    return git("rev-parse", "HEAD", cwd=work)


def build(root, repos=None):
    """Bare repos under root/remote/<owner>/<name>. Returns (base URL, {repo: [shas]}, work dirs).
    Each repo has one commit; add more with more_commit()."""
    remote = os.path.join(root, "remote")
    shas, works = {}, {}
    for repo in repos or LAYOUTS:
        work = os.path.join(root, "work", *repo.split("/"))
        os.makedirs(work)
        git("init", "-q", "-b", "main", cwd=work)
        shas[repo] = [commit(work, LAYOUTS[repo])]
        bare = os.path.join(remote, *repo.split("/"))
        os.makedirs(os.path.dirname(bare), exist_ok=True)
        git("clone", "-q", "--bare", work, bare)
        git("-C", bare, "config", "uploadpack.allowFilter", "true")
        git("-C", bare, "config", "uploadpack.allowAnySHA1InWant", "true")
        works[repo] = (work, bare)
    return "file://" + remote, shas, works


def more_commit(works, repo, files):
    """A second commit on the repo, pushed to its bare remote. Returns the new sha."""
    work, bare = works[repo]
    sha = commit(work, files)
    git("push", "-q", bare, "main", cwd=work)
    return sha


def pins(shas, ids):
    """ECX_PACKS_PINS for pack id -> repo's newest commit."""
    repos = {"superpowers": "obra/superpowers", "mattpocock": "mattpocock/skills", "anthropic": "anthropics/skills",
             "openai": "openai/skills", "wshobson": "wshobson/agents", "trailofbits": "trailofbits/skills"}
    return ",".join(f"{i}={shas[repos[i]][-1]}" for i in ids if repos[i] in shas)
