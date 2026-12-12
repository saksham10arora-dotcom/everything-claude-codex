# ECX public-readiness audit (December 2026)

Two duo runs (Claude + Codex) on branch `duo/20261212-165827-continue-the-ecx-public-readiness`, compared against
[everything-claude-code](https://github.com/affaan-m/everything-claude-code) (ECC) at commit
[`4adeee6`](https://github.com/affaan-m/everything-claude-code/tree/4adeee6732a12d1540f49a4d50a38ce8c97f9a53) (2026-11-20, latest release v2.2.3).
Every ECX finding was run locally or read in code. ECC rows come from its README and repo tree at that commit, not run. Nothing was pushed, tagged or published.

## What changed

| Commit | Change | Problem it fixed |
|---|---|---|
| `ef504fd` | `CleanEnv` test base in `tests/duo_fakes.py` | 6 duo tests failed when the user had `ECX_DUO_AUTOAPPROVE=1` set. CI only passed because its env was empty |
| `ab502fd` | `VERSION`, `ecx --version`, `ecx help`, `ecx doctor` | The CLI only knew `duo` and `trust`, and doctor had no front door |
| `7edbc83` | `sync.py --help` prints usage | It fell through to the hook and printed the other agent's newest private turns |
| `6c1dab3` | README "Before you install", `docs/troubleshooting.md`, `docs/first-handoff.md`, `docs/README.md`, release checklist, `tests/test_docs.py` | README said "317 tests" and had no prerequisites or list of what gets changed near the top. Undo was only covered in a FAQ (old README l.219), and the new section moves it up. Drift tests now check the skill/hook counts, doc links, and that every doctor line is documented |
| `5fcadf7` | Installer, doctor, uninstall, `scripts/ecx_search.py`, `tests/test_install_flow.py` | `./install.sh --help` printed nothing without a terminal. A default install registered 3 search MCP servers on a Python without chromadb, and `--with-search` never repointed them. Uninstall removed hand-edited servers |
| `2c78fcc` | One cron builder shared by install and uninstall. Uninstall removes jobs whose line matches exactly and reports re-timed ones. Install skips cron scheduling (the rest of setup continues) when another vault already uses the shared index, and a failed `crontab -l` changes nothing. README undo section rewritten. `AGENTS.md` added | README promised "a crontab line" and that uninstall "takes out exactly what ECX added". Install adds up to 4 jobs and uninstall left all of them. A second vault would have shared the first vault's index and wiped its search results |
| `9ab47c3` | `tests/sync_env.py` | agent-sync and duo-context tests could read the real transcripts of whichever agent ran them (the failures show the fixtures were bypassed), because `CODEX_HOME` / `CLAUDE_CONFIG_DIR` take precedence over the temp HOME |

**Tests:** `ECX_DUO_AUTOAPPROVE=1 ECX_VAULT=/tmp/x CODEX_HOME=… CLAUDE_CONFIG_DIR=… python3 -m unittest discover -s tests` gives 364 run, OK, 3 skipped (Windows-only), on Python 3.13.9 (Claude) and 3.14.5 (Codex). Ruff is clean. A manual smoke run in a fresh HOME with a space in the path and a fake `crontab` covered help without a terminal, dry-run (nothing changed), install (doctor 19/19), rerun (0 new jobs), a second vault (cron skipped with a warning, the rest of setup completed), and uninstall (3 jobs removed, the re-timed job and the user's own line kept). Uninstall now also keeps empty keys the user already had (`"hooks": {}`, an empty event list), using the `.ecx-bak` copy.

## ECX vs ECC

ECC is a different size of project: about 321k stars vs 136, 72 agents and 328 skills vs 21 skills, 15 CI workflows, 19 GitHub releases vs ECX's 2 (v1.0.0 and an `install-count` utility release), and an npm package covering a dozen agent harnesses. ECX shouldn't try to match that scope. The useful question is whether ECX is packaged as well for what it does.

| Area | ECC (source) | ECX now | Verdict |
|---|---|---|---|
| Install | `npx ecc-universal install`, guided wizard, profiles, per-harness targets (README l.252) | `./install.sh` with 3 prompts or flags, `--dry-run`, optional `--with-search/--with-cron/--with-phone` | ECC is broader. ECX is fine for one setup |
| Repair / undo | `doctor`, `repair`, `list-installed`, `uninstall --dry-run`, install-state tracking (README l.350, 478, 658) | `ecx doctor`, `--uninstall`, `.ecx-bak` copies; cron jobs now removed when they match exactly, re-timed ones reported (above). Left in place on purpose: `~/.ecx/venv` and the index | ECC ahead: it records what it installed, while ECX matches by pattern |
| Plugin route | `.claude-plugin/` with `plugin.json` + `marketplace.json` | none | ECC ahead. A plugin could ship skills, but ECX's vault templates, cron and search venv are written by `install.py`, so it would be a partial second route (judgement, not tested) |
| README | 118 KB, quick ref, zh-CN translation | 51 KB, prerequisites, what it changes, and undo near the top | Even. Both are long. ECX's facts are now checked by tests |
| Guides / examples | `TROUBLESHOOTING.md`, 63 docs entries, `examples/` with 16 entries | `docs/troubleshooting.md` (one row per doctor line), one worked example | ECC deeper. ECX covers the first run |
| Tests / CI | 59 test entries, reusable test/validate/release workflows, SLSA provenance, supply-chain watch | 364 stdlib `unittest` tests, macOS + Ubuntu on Python 3.9/3.12; duo tests ignore the user's `ECX_*` settings (`CleanEnv`), agent-sync tests ignore the agent's own home overrides; other suites not audited for this | ECC has more release and supply-chain automation. ECX tests are fast (about 29 s) and dependency-free |
| Releases | v2.2.x cadence, release workflow, `VERSION` | one versioned release (v1.0.0, 2026-11-10; the other release, `install-count`, is a utility), `VERSION` = `1.0.0+dev`, checklist in CONTRIBUTING | ECC ahead. ECX has a backlog of unreleased work |
| Community files | GitHub health 100%: CoC, SECURITY, CONTRIBUTING, templates | health 85%: no CODE_OF_CONDUCT | Small gap |
| Cross-agent context | Memory Vault: portable `ecc.memory.v1` notes and explicit `ecc memory handoff` between harnesses (README l.1268-1304) | agent-sync hands each agent the other's newest transcript turns on every message, automatically. Plus duo (two agents on one goal, on a live page) and a phone vault | Different models: ECC makes handoffs explicit, ECX shares live. Its README at 4adeee6 shows no automatic transcript hand-off and no duo equivalent |

**Verdict:** for a stranger installing it, ECX is now honest and recoverable. The README says what it changes, help works without a terminal, broken search servers aren't registered, doctor explains each line, and uninstall takes out the cron jobs and settings it added, and says what it leaves behind. It is behind ECC on install-state tracking, a plugin route, releases and docs depth. These are packaging gaps, not correctness bugs.

## Still worth doing (value per hour, highest first)

1. **Cut 1.1.0.** 40 changelog bullets plus both audit runs are unreleased. The checklist is in CONTRIBUTING. About 15 minutes, Saksham's call.
2. **Done:** ~~Add CODE_OF_CONDUCT.md~~ once a reporting contact is picked (SECURITY.md uses X DMs). It takes the GitHub community profile to 100%. About 10 minutes.
3. **Done (`ee32e63`):** ~~One index per vault.~~ All vaults share `~/.ecx/index` (`install.py:268`, `vault-search/ingest.py:15-17`), so a second scheduled vault would delete the first one's chunks. The installer now skips cron for a second vault and warns about this. The fix is an index dir keyed by vault path. About 1-2 hours, with tests.
4. **Started, not merged:** branch `wip/install-state` has the install side only. **Install-state file.** Record what install wrote (hooks, skill links, MCP entries, cron lines) and have uninstall read it, instead of matching by pattern. This is ECC's model and it removes the guesswork. Half a day.
5. **Skills-only plugin manifest**, for marketplace discovery. Only worth it if Saksham wants that channel, because it can't replace `./install.sh`.
6. **Leave alone for now:** `install.ps1` (no Windows CI to keep it honest; WSL is documented), an `examples/` folder (`docs/first-handoff.md` covers it), and moving the contributor wall (`scripts/wall.py` depends on where it is).

## Limits of this audit
shellcheck isn't installed on the audit machine, so shell lint is covered only by CI. There's no Windows CI. The search install was tested with a fake pip, not a real chromadb install. ECC claims were read from its README and repo tree at `4adeee6`, not run.
