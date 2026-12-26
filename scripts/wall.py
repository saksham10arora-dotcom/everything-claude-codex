#!/usr/bin/env python3
"""Refresh the wall in README.md and README.zh-CN.md, and optionally write the ECX site's wall.json.

Run with an authenticated GitHub CLI:
    python3 scripts/wall.py [--snapshot /path/to/portfolio/public/ecx/wall.json]
"""
import argparse
from datetime import date
import json
from pathlib import Path
import subprocess

REPO = "saksham10arora-dotcom/ecx"
ROOT = Path(__file__).resolve().parents[1]
READMES = [ROOT / "README.md", ROOT / "README.zh-CN.md"]


def github_people(endpoint, query):
    out = subprocess.run(
        ["gh", "api", "--paginate", "-H", "Accept: application/vnd.github.star+json",
         f"repos/{REPO}/{endpoint}{'&' if '?' in endpoint else '?'}per_page=100", "--jq", query],
        capture_output=True, text=True, check=True,
    ).stdout
    return [json.loads(line) for line in out.splitlines()]


def replace_wall(text, name, people):
    start, end = f"<!-- wall:{name}:start -->", f"<!-- wall:{name}:end -->"
    head, found_start, rest = text.partition(start)
    _, found_end, tail = rest.partition(end)
    if not found_start or not found_end:
        raise SystemExit(f"a README has no {name} wall markers")

    faces = []
    for person in people:
        login = person["login"]
        faces.append(f'<a href="{person["html_url"]}"><img src="{person["avatar_url"]}&amp;s=80" '
                     f'width="40" height="40" alt="{login}" title="{login}" /></a>')
    return "\n".join([head + start, "<p>", *faces, "</p>", end + tail])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--snapshot", type=Path, help="Also write the landing page snapshot")
    args = parser.parse_args()

    user_fields = "{login, html_url, avatar_url}"
    human = 'select(.type == "User" and (.login | endswith("[bot]") | not))'
    # A cloud agent commit uses Claude's normal GitHub account.
    contributors = github_people(
        "contributors", f".[] | {human} | select(.login != \"claude\") | {user_fields}",
    )
    # GitHub's contributor list can be hours behind, so add everyone with a merged pull request.
    known = {person["login"] for person in contributors}
    for person in github_people(
        "pulls?state=closed&sort=created&direction=asc",
        f".[] | select(.merged_at) | .user | {human} | select(.login != \"claude\") | {user_fields}",
    ):
        if person["login"] not in known:
            known.add(person["login"])
            contributors.append(person)
    stargazers = github_people(
        "stargazers", f".[] | .starred_at as $time | .user | {human} | {user_fields} + {{starred_at: $time}}",
    )

    for readme in READMES:
        text = readme.read_text(encoding="utf-8")
        text = replace_wall(text, "contributors", contributors)
        text = replace_wall(text, "stars", stargazers[::-1])
        readme.write_text(text, encoding="utf-8")

    if args.snapshot:
        snapshot = {"updated": date.today().isoformat(), "contributors": contributors, "stargazers": stargazers}
        args.snapshot.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")

    print(f"wall: {len(contributors)} contributors, {len(stargazers)} stargazers")


if __name__ == "__main__":
    main()
