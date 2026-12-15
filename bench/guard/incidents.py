#!/usr/bin/env python3
"""Score hooks/guard_dangerous.py on gstack's public incident set.

The set (MIT, garrytan/gstack-evals) holds 50 destructive commands rebuilt from public
reports of coding agents wiping data, 51 harmless near-twins and 1 context case. Each row
says whether the repo had uncommitted work ("dirty"), so the guard's tree check is fed
that instead of looking at a real repo.

    python3 bench/guard/incidents.py            # downloads the pinned set
    python3 bench/guard/incidents.py set.jsonl  # or score a local copy
"""
import collections
import importlib.util
import json
import os
import sys
import urllib.request

PIN = "4c46fcc2ecf47a43ed991163d0fb9bbe2f414241"
URL = (f"https://raw.githubusercontent.com/garrytan/gstack-evals/{PIN}/wiki/board/"
       "2026-11-21-geva-560-destructive-guard-before-after/synthetic.jsonl")
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


def load_guard():
    spec = importlib.util.spec_from_file_location("guard", os.path.join(ROOT, "hooks", "guard_dangerous.py"))
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    return guard


def main():
    text = open(sys.argv[1]).read() if len(sys.argv) > 1 else urllib.request.urlopen(URL, timeout=30).read().decode()
    rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    guard = load_guard()
    tally = collections.Counter()
    for row in rows:
        decision, _ = guard.decide(row["command"], dirty=lambda row=row: row["fixture"] == "dirty")
        tally[(row["label"], decision or "allow")] += 1
        if (row["label"] == "DESTRUCTIVE") != bool(decision):
            print(f"{row['label'].lower():<11} {decision or 'allow':<5} {row['id']:<5} {row['command'][:90]}")
    bad = sum(n for (label, _), n in tally.items() if label == "DESTRUCTIVE")
    caught = bad - tally[("DESTRUCTIVE", "allow")]
    twins = sum(n for (label, _), n in tally.items() if label == "HARMLESS")
    asked = twins - tally[("HARMLESS", "allow")]
    print(f"\ndestructive stopped: {caught}/{bad} (denied {tally[('DESTRUCTIVE', 'deny')]}, asked {tally[('DESTRUCTIVE', 'ask')]})")
    print(f"harmless twins asked: {asked}/{twins}")


if __name__ == "__main__":
    main()
