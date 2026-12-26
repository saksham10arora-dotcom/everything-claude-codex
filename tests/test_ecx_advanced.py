"""--with-search advanced: the venv, pip, Ollama and qmd are all fakes on a PATH of their own,
and HOME is a temp folder, so nothing is installed, downloaded or written to the real home."""
import asyncio
import importlib.util
import io
import hashlib
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import types
import time
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fake_tools import SKIP_WINDOWS, FakeTools  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
ADV = os.path.join(ROOT, "memory", "advanced")
INSTALL = os.path.join(SCRIPTS, "install.py")
UNINSTALL = os.path.join(SCRIPTS, "uninstall.py")
DOCTOR = os.path.join(SCRIPTS, "doctor.py")
SETUP = os.path.join(SCRIPTS, "ecx_setup.py")
HELPER = os.path.join(SCRIPTS, "ecx_advanced.py")
REQS = os.path.join(ADV, "requirements.txt")
IMAGE_REQS = os.path.join(ADV, "requirements-images.txt")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


ecx_advanced = load("ecx_advanced_under_test", HELPER)
USER_TOML = '# my codex settings\nmodel = "gpt-5"\n\n[mcp_servers.other]\ncommand = "other"\n'


class Helpers(unittest.TestCase):
    def test_image_lookup_stops_after_three_matching_notes(self):
        entries = ["empty.md", "a.md", "b.md", "c.md", "d.md"]

        def note(path, **kwargs):
            return io.StringIO("" if os.path.basename(path) == "empty.md" else "![[plot.png]]")

        with mock.patch("os.listdir", return_value=entries) as listing, mock.patch("builtins.open", side_effect=note) as opened:
            paths = ecx_advanced.shared.notes_embedding(os.path.join("images", "plot.png"), os.path.abspath("vault"))
        self.assertEqual([os.path.basename(p) for p in paths], ["a.md", "b.md", "c.md"])
        self.assertEqual(opened.call_count, 4)
        listing.assert_called_once()

    def test_codex_block_is_valid_toml_and_comes_out_exactly(self):
        reg = ecx_advanced.registration("/home/ada", '/notes/my "vault"')
        added = ecx_advanced.codex_add(USER_TOML, reg)
        self.assertTrue(added.startswith(USER_TOML))
        self.assertIs(ecx_advanced.codex_has(added), True)
        self.assertIs(ecx_advanced.codex_has(USER_TOML), False)
        self.assertEqual(ecx_advanced.codex_remove(added), USER_TOML)
        self.assertEqual(ecx_advanced.codex_remove(ecx_advanced.codex_add("", reg)), "")
        if sys.version_info >= (3, 11):
            import tomllib
            server = tomllib.loads(added)["mcp_servers"]["ecx-vault-search"]
            self.assertEqual(server, reg)

    @unittest.skipIf(sys.version_info < (3, 11), "tomllib")
    def test_codex_block_is_valid_toml_for_a_vault_named_with_an_emoji(self):
        import tomllib
        reg = ecx_advanced.registration("/home/ada", "/home/ada/\U0001F9E0 vault")
        self.assertEqual(tomllib.loads(ecx_advanced.codex_block(reg))["mcp_servers"]["ecx-vault-search"], reg)

    def test_settings_come_from_the_environment_then_the_install_then_the_defaults(self):
        shared = ecx_advanced.shared
        self.addCleanup(shared.load_settings)
        with tempfile.TemporaryDirectory() as home:
            vault = os.path.realpath(os.path.join(home, "notes"))
            shared.save_json(os.path.join(home, ".ecx", "search.json"),
                             {vault: {"advanced": {"settings": {"ECX_LLM_MODEL": "local"}}}})
            with mock.patch.dict(os.environ, {"HOME": home, "USERPROFILE": home, "ECX_VAULT": vault}):
                for k in shared.DEFAULTS:
                    os.environ.pop(k, None)
                shared.load_settings()
                self.assertEqual((shared.LLM_MODEL, shared.EMBED_MODEL), ("local", "nomic-embed-text"))
                shared.load_settings(os.path.join(home, "other"))
                self.assertEqual(shared.LLM_MODEL, shared.DEFAULTS["ECX_LLM_MODEL"])
                os.environ["ECX_LLM_MODEL"] = "mine"
                shared.load_settings()
                self.assertEqual(shared.LLM_MODEL, "mine")

    def test_a_graph_that_was_not_built_is_tried_again_once_ollama_is_ready(self):
        shared = ecx_advanced.shared
        with tempfile.TemporaryDirectory() as home:
            vault = os.path.join(home, "notes")
            os.makedirs(vault)
            python = ecx_advanced.venv_python(home)
            os.makedirs(os.path.dirname(python))
            open(python, "w").close()
            stamp = ecx_advanced.stamp_path(home, vault)
            fp = shared.fingerprint(vault)
            with mock.patch.object(ecx_advanced.subprocess, "Popen") as popen:
                popen.return_value.poll.return_value = 0
                for graph, ready, expected in ((True, True, "unchanged"), (False, False, "unchanged"), (False, True, "started")):
                    shared.save_json(stamp, {"fingerprint": fp, "graph": graph})
                    with mock.patch.object(ecx_advanced, "graph_possible", return_value=ready):
                        self.assertEqual(ecx_advanced.start_index(home, vault, False), expected, (graph, ready))
                self.assertEqual(popen.call_count, 1)

    def test_a_table_of_your_own_is_never_removed(self):
        own = '[mcp_servers.ecx-vault-search]\ncommand = "/mine"\n'
        self.assertIs(ecx_advanced.codex_has(own), True)
        self.assertEqual(ecx_advanced.codex_remove(own), own)

    def test_mcp_add_never_replaces_a_different_server(self):
        reg = ecx_advanced.registration("/home/ada", "/notes")
        cfg = {"mcpServers": {"ecx-vault-search": {"command": "mine"}}}
        self.assertEqual(ecx_advanced.mcp_add(cfg, reg), "other")
        self.assertEqual(ecx_advanced.mcp_strip(cfg, reg), [])
        cfg = {}
        self.assertEqual(ecx_advanced.mcp_add(cfg, reg), "added")
        self.assertEqual(ecx_advanced.mcp_strip(cfg, reg), ["advanced search server"])
        self.assertEqual(cfg, {})

    def test_fingerprint_changes_with_notes_and_ignores_tool_folders(self):
        vault = tempfile.mkdtemp()
        os.makedirs(os.path.join(vault, ".git"))
        with open(os.path.join(vault, "a.md"), "w") as f:
            f.write("one")
        fp = ecx_advanced.shared.fingerprint(vault)
        with open(os.path.join(vault, ".git", "x.md"), "w") as f:
            f.write("tool file")
        with open(os.path.join(vault, "pic.png"), "wb") as f:
            f.write(b"png")
        self.assertEqual(ecx_advanced.shared.fingerprint(vault), fp)
        self.assertNotEqual(ecx_advanced.shared.fingerprint(vault, images=True), fp)
        with open(os.path.join(vault, "b.md"), "w") as f:
            f.write("two")
        self.assertNotEqual(ecx_advanced.shared.fingerprint(vault), fp)


class RouterServer(unittest.TestCase):
    """The router speaks MCP with only the standard library loaded: the heavy packages load per query."""

    def test_initialize_and_tools_list_over_stdio(self):
        home = tempfile.mkdtemp()
        env = {**os.environ, "HOME": home, "USERPROFILE": home, "ECX_VAULT": os.path.join(home, "vault"),
               "ECX_OLLAMA_HOST": "http://127.0.0.1:9"}
        msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
                {"jsonrpc": "2.0", "method": "notifications/initialized"},
                {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}]
        r = subprocess.run([sys.executable, os.path.join(ADV, "smart_router_mcp_server.py")], env=env,
                           input="".join(json.dumps(m) + "\n" for m in msgs), capture_output=True, text=True, timeout=60)
        replies = [json.loads(line) for line in r.stdout.splitlines()]
        self.assertEqual([x["id"] for x in replies], [1, 2], r.stderr)
        self.assertEqual(replies[0]["result"]["serverInfo"]["name"], "ecx-vault-search")
        self.assertIn("smart_search_vault", [t["name"] for t in replies[1]["result"]["tools"]])
        self.assertEqual(os.listdir(home), [])   # answering wrote nothing

    def test_classify_routes_relationship_questions_to_the_graph(self):
        sys.path.insert(0, ADV)
        try:
            router = load("router_under_test", os.path.join(ADV, "smart_router_mcp_server.py"))
        finally:
            sys.path.remove(ADV)
        self.assertEqual(router.classify("how does attention relate to memory"), "graph")
        self.assertEqual(router.classify("find the definition of entropy"), "vector")
        self.assertEqual(router.classify("transformers"), "hybrid")


class GraphSync(unittest.TestCase):
    def test_changed_deleted_and_unchanged_notes(self):
        self.check_sync(legacy=False)

    def test_legacy_timestamps_are_migrated_without_leaving_old_versions(self):
        self.check_sync(legacy=True)

    def check_sync(self, legacy):
        with tempfile.TemporaryDirectory() as home:
            vault = os.path.join(home, "vault")
            os.makedirs(os.path.join(vault, "inside"))
            os.makedirs(os.path.join(vault, "inside-other"))
            state_file = os.path.join(home, "lightrag_sync_state.json")

            def digest(doc, prefix="doc-"):
                return prefix + hashlib.md5(doc.encode()).hexdigest()

            def doc(rel, text):
                return f"Source: {rel}\n\n{text.strip()}"

            def write(rel, text):
                full = os.path.join(vault, rel)
                with open(full, "w", encoding="utf-8") as f:
                    f.write(text)
                return os.path.getmtime(full)

            old = "old information " * 10
            new = "new information " * 10
            changed = os.path.join("inside", "changed.md")
            deleted = os.path.join("inside", "deleted.md")
            unchanged = os.path.join("inside", "unchanged.md")
            outside = os.path.join("inside-other", "deleted.md")
            short = os.path.join("inside", "short.md")
            failed = os.path.join("inside", "failed.md")
            retry = os.path.join("inside", "retry.md")
            mtimes = {rel: write(rel, text) for rel, text in ((changed, new), (unchanged, old),
                      (short, "tiny"), (failed, new), (retry, new))}
            docs = {digest(doc(rel, old)): {"content": doc(rel, old)}
                    for rel in (changed, deleted, unchanged, outside, short, failed, retry)}
            ids = {rel: digest(doc(rel, old)) for rel in (changed, deleted, unchanged, outside, short, failed, retry)}
            state = {rel: (mtimes[rel] if rel == unchanged else 0) for rel in ids}
            if not legacy:
                state = {rel: {"mtime": t, "doc_id": ids[rel]} for rel, t in state.items()}
            with open(state_file, "w") as f:
                json.dump(state, f)
            statuses = dict.fromkeys(docs, "processed")
            events = []
            rag = mock.Mock()
            rag.doc_status.get_status_counts = mock.AsyncMock(return_value={})
            if legacy:  # LightRAG 1.4 still exposes the singular API.
                del rag.doc_status.get_docs_by_statuses
                rag.doc_status.get_docs_by_status = mock.AsyncMock(side_effect=lambda status: {
                    k: {} for k, v in statuses.items() if v == status})
            else:  # LightRAG 1.5 removed the singular API.
                rag.doc_status.get_docs_by_statuses = mock.AsyncMock(side_effect=lambda selected: {
                    k: {} for k, v in statuses.items() if v in selected})
            rag.doc_status.get_by_id = mock.AsyncMock(side_effect=lambda doc_id: {"status": statuses[doc_id]}
                                                     if doc_id in statuses else None)
            rag.full_docs.get_by_id = mock.AsyncMock(side_effect=docs.get)
            rag.finalize_storages = mock.AsyncMock()

            async def insert(text):
                doc_id = digest(text)
                events.append(("insert", doc_id))
                if text.startswith(f"Source: {failed}\n\n"):
                    statuses[doc_id] = "failed"
                else:
                    statuses[doc_id] = "processed"
                    docs[doc_id] = {"content": text}

            fail_deletion = True

            async def delete(doc_id):
                events.append(("delete", doc_id))
                if fail_deletion and doc_id == ids[retry]:
                    return types.SimpleNamespace(status="fail", message="temporary error")
                statuses.pop(doc_id, None)
                docs.pop(doc_id, None)
                return types.SimpleNamespace(status="success")

            rag.ainsert = mock.AsyncMock(side_effect=insert)
            rag.adelete_by_doc_id = mock.AsyncMock(side_effect=delete)
            modules = {"lightrag.base": types.SimpleNamespace(DocStatus=("processed", "failed")),
                       "lightrag.utils": types.SimpleNamespace(compute_mdhash_id=digest)}
            # The script imports DocStatus.FAILED as well as iterating all statuses.
            from enum import Enum
            modules["lightrag.base"].DocStatus = Enum("DocStatus", {"PROCESSED": "processed", "FAILED": "failed"}, type=str)
            with mock.patch.dict(sys.modules, modules):
                sys.path.insert(0, ADV)
                try:
                    ingest = load("graph_sync_under_test", os.path.join(ADV, "lightrag_ingest.py"))
                finally:
                    sys.path.remove(ADV)
                shared = ingest.shared
                with mock.patch.object(shared, "vault", return_value=vault), \
                     mock.patch.object(shared, "data_dir", return_value=home), \
                     mock.patch.object(shared, "ollama_models", return_value=[shared.EMBED_MODEL]), \
                     mock.patch.object(shared, "build_rag", new=mock.AsyncMock(return_value=rag)):
                    self.assertEqual(asyncio.run(ingest.main(["--folder", "inside"])), 1)
            with open(state_file) as f:
                after = json.load(f)
            self.assertEqual(after[changed], {"mtime": mtimes[changed], "doc_id": digest(doc(changed, new))})
            self.assertEqual(after[unchanged], {"mtime": mtimes[unchanged], "doc_id": ids[unchanged]})
            self.assertEqual(after[short], {"mtime": mtimes[short], "doc_id": None})
            self.assertNotIn(deleted, after)
            self.assertEqual(after[outside], state[outside])
            # Both the old and newly attempted document IDs remain in the recovery journal.
            for rel in (failed, retry):
                self.assertEqual(set(after[rel]["pending_ids"]), {ids[rel], digest(doc(rel, new))})
            self.assertEqual(set(x for t, x in events if t == "delete"),
                             {ids[changed], ids[deleted], ids[short], ids[retry]})
            self.assertLess(events.index(("insert", digest(doc(changed, new)))), events.index(("delete", ids[changed])))
            self.assertNotIn(("insert", ids[unchanged]), events)
            self.assertNotIn(("delete", ids[unchanged]), events)

            # If a file disappears after a partial sync, delete both indexed versions.
            fail_deletion = False
            os.remove(os.path.join(vault, retry))
            os.remove(os.path.join(vault, failed))
            events.clear()
            with mock.patch.dict(sys.modules, modules), \
                 mock.patch.object(shared, "vault", return_value=vault), \
                 mock.patch.object(shared, "data_dir", return_value=home), \
                 mock.patch.object(shared, "ollama_models", return_value=[shared.EMBED_MODEL]), \
                 mock.patch.object(shared, "build_rag", new=mock.AsyncMock(return_value=rag)):
                self.assertEqual(asyncio.run(ingest.main(["--folder", "inside"])), 0)
            with open(state_file) as f:
                after = json.load(f)
            self.assertNotIn(failed, after)
            self.assertNotIn(retry, after)
            self.assertEqual(set(x for t, x in events if t == "delete"),
                             {ids[retry], digest(doc(retry, new)), ids[failed], digest(doc(failed, new))})


class Modules(unittest.TestCase):
    """Import every module of the stack. Skips when chromadb is not installed (it is not in CI)."""

    def test_all_modules_import_without_side_effects(self):
        if importlib.util.find_spec("chromadb") is None:
            self.skipTest("chromadb is not installed")
        home = tempfile.mkdtemp()
        with mock.patch.dict(os.environ, {"HOME": home, "USERPROFILE": home, "ECX_VAULT": os.path.join(home, "v")}):
            sys.path.insert(0, ADV)
            try:
                names = ["shared", "ingest", "mcp_server", "lightrag_ingest", "lightrag_mcp_server",
                         "smart_router_mcp_server"]
                if importlib.util.find_spec("open_clip") is not None:
                    names.append("multimodal_ingest")
                mods = {n: load(n, os.path.join(ADV, n + ".py")) for n in names}
            finally:
                sys.path.remove(ADV)
            self.assertEqual(mods["ingest"].chunk_markdown("short"), [])
            self.assertEqual(mods["shared"].text_embedding().name(), "default")   # builds, downloads nothing yet
            if importlib.util.find_spec("lightrag") is not None and importlib.util.find_spec("ollama") is not None:
                from lightrag import LightRAG, QueryParam  # noqa: F401
                from lightrag.base import DocStatus  # noqa: F401
                from lightrag.llm.ollama import ollama_model_complete  # noqa: F401
                from lightrag.utils import EmbeddingFunc, compute_mdhash_id  # noqa: F401
            reply = asyncio.run(mods["mcp_server"].handle({"id": 1, "method": "tools/list"}))
            self.assertIn("search_vault", [t["name"] for t in reply["result"]["tools"]])
            self.assertEqual(os.listdir(home), [])


@SKIP_WINDOWS
class AdvancedInstall(unittest.TestCase):
    def setUp(self):
        self.home = os.path.realpath(tempfile.mkdtemp())
        self.vault = os.path.join(self.home, "vault")
        self.fake = FakeTools(self.home, tools=("npm", "git", "ollama", "python3.12"))
        self.env = self.fake.env({**os.environ, "HOME": self.home, "USERPROFILE": self.home,
                                  "PYTHONIOENCODING": "utf-8"})
        self.env["ECX_VENV_PYTHON"] = os.path.join(self.fake.bin, "python3.12")
        self.mcp = os.path.join(self.vault, ".mcp.json")
        self.toml = os.path.join(self.home, ".codex", "config.toml")
        self.venv = os.path.join(self.home, ".ecx", "venv")
        self.index = ecx_advanced.index_dir(self.home, self.vault)

    def run_py(self, script, *args, code=0):
        r = subprocess.run([sys.executable, script, "--vault", self.vault, *args], env=self.env,
                           capture_output=True, text=True, encoding="utf-8", timeout=180)
        if code is not None:
            self.assertEqual(r.returncode, code, r.stdout[-3000:] + r.stderr[-3000:])
        return r.stdout

    def install(self, *args):
        return self.run_py(INSTALL, "--name", "Ada", *args)

    def own_settings(self):
        os.makedirs(self.vault)
        with open(self.mcp, "w") as f:
            json.dump({"mcpServers": {"mine": {"command": "mine"}}}, f)
        os.makedirs(os.path.dirname(self.toml))
        with open(self.toml, "w") as f:
            f.write(USER_TOML)
        with open(os.path.join(self.vault, "note.md"), "w") as f:
            f.write("# My note\n")

    def read(self, path):
        with open(path) as f:
            return json.load(f) if path.endswith(".json") else f.read()

    def python_calls(self):
        return [c[1:] for c in self.fake.calls("python")]

    def index_runs(self):
        return [c for c in self.python_calls() if c[:1] == [HELPER] and "--run" in c]

    def wait_for_index_runs(self, n=1):
        for _ in range(100):
            if len(self.index_runs()) >= n:
                break
            time.sleep(0.1)
        return self.index_runs()

    def state(self):
        return self.read(os.path.join(self.home, ".ecx", "search.json"))[self.vault]

    def tree(self):
        return sorted(os.path.join(d, n) for d, ds, fs in os.walk(self.home) for n in ds + fs)

    def test_dry_run_writes_nothing_runs_nothing_and_states_sizes(self):
        self.own_settings()
        before = self.tree()
        out = self.install("--with-search", "advanced", "--with-advanced-images", "--dry-run")
        self.assertEqual(self.fake.calls(), [])
        self.assertEqual(self.tree(), before)
        self.assertEqual(self.read(self.toml), USER_TOML)
        for text in ("would create the Python environment ~/.ecx/venv", "480 MB", "2 GB",
                     "would run `ollama pull nomic-embed-text` (nomic-embed-text, 274 MB)",
                     "would add [mcp_servers.ecx-vault-search]", "would start the first index in the background"):
            self.assertIn(text, out)

    def test_install_creates_the_venv_pip_installs_registers_both_agents_and_indexes_in_the_background(self):
        self.own_settings()
        out = self.install("--with-search", "advanced")
        calls = self.python_calls()
        self.assertIn(["-m", "venv", self.venv], calls)
        self.assertIn(["-m", "pip", "install", "-r", REQS], calls)
        self.assertNotIn(IMAGE_REQS, sum(calls, []))
        self.assertEqual(self.fake.calls("ollama"), [["ollama", "pull", "nomic-embed-text"]])
        self.assertIn(["qmd", "collection", "add", self.vault, "--name", "ecx-vault"], self.fake.calls("qmd"))
        self.assertNotIn(["qmd", "embed"], self.fake.calls("qmd"))
        reg = {"command": os.path.join(self.venv, "bin", "python"),
               "args": [os.path.join(ADV, "smart_router_mcp_server.py")], "env": {"ECX_VAULT": self.vault}}
        self.assertEqual(self.read(self.mcp)["mcpServers"],
                         {"mine": {"command": "mine"}, "qmd": {"command": "qmd", "args": ["mcp"]}, "ecx-vault-search": reg})
        toml = self.read(self.toml)
        self.assertTrue(toml.startswith(USER_TOML))
        self.assertIn("[mcp_servers.qmd]", toml)
        self.assertIn("[mcp_servers.ecx-vault-search]", toml)
        hooks = json.dumps(self.read(os.path.join(self.vault, ".claude", "settings.json"))["hooks"]["SessionStart"])
        self.assertIn("ecx_advanced.py", hooks)
        self.assertIn("ollama signin", out)
        state = self.state()
        self.assertEqual((state["level"], state["images"], state["qmd"]), ("advanced", False, True))
        self.assertEqual(state["advanced"], {"venv_created": True, "mcp_json": True,
                                             "settings": {"ECX_OLLAMA_HOST": self.env["ECX_OLLAMA_HOST"]}})
        runs = self.wait_for_index_runs()
        self.assertEqual(len(runs), 1)
        self.assertNotIn("--force", runs[0])
        self.assertNotIn("--images", runs[0])

    def test_install_keeps_a_local_model_and_a_rerun_without_it_does_not_lose_it(self):
        self.env["ECX_LLM_MODEL"] = "llama3"
        self.assertIn("the graph's LLM is llama3, saved for this vault", self.install("--with-search", "advanced"))
        del self.env["ECX_LLM_MODEL"]
        self.assertNotIn("cloud", self.install("--with-search", "advanced"))
        self.assertEqual(self.state()["advanced"]["settings"]["ECX_LLM_MODEL"], "llama3")

    def test_rerun_adds_nothing_twice(self):
        self.install("--with-search", "advanced")
        out = self.install("--with-search", "advanced")
        self.assertIn("~/.ecx/venv exists, reused", out)
        self.assertEqual(len([c for c in self.python_calls() if c[:2] == ["-m", "venv"]]), 1)
        self.assertEqual(self.read(self.toml).count("[mcp_servers.ecx-vault-search]"), 1)
        hooks = json.dumps(self.read(os.path.join(self.vault, ".claude", "settings.json")))
        self.assertEqual(hooks.count("ecx_advanced.py"), 1)
        self.assertTrue(self.state()["advanced"]["venv_created"])

    def test_images_flag_adds_the_image_requirements(self):
        self.install("--with-advanced-images")
        self.assertIn(["-m", "pip", "install", "-r", REQS, "-r", IMAGE_REQS], self.python_calls())
        self.assertIs(self.state()["images"], True)
        self.assertIn("--images", self.wait_for_index_runs()[0])

    def test_without_ollama_the_graph_is_skipped_and_the_rest_installs(self):
        self.fake.remove("ollama")
        out = self.install("--with-search", "advanced")
        self.assertIn("https://ollama.com/download", out)
        self.assertIn("Semantic search works without it", out)
        self.assertEqual(self.fake.calls("ollama"), [])
        self.assertIn("ecx-vault-search", self.read(self.mcp)["mcpServers"])
        self.assertEqual(len(self.wait_for_index_runs()), 1)

    def test_a_failed_ollama_pull_is_said_and_the_rest_installs(self):
        self.env["FAKE_OLLAMA_FAILS"] = "1"
        out = self.install("--with-search", "advanced")
        self.assertIn("ollama pull failed", out)
        self.assertIn("ecx-vault-search", self.read(self.mcp)["mcpServers"])

    def test_a_failed_pip_install_registers_nothing(self):
        self.env["FAKE_PIP_FAILS"] = "1"
        out = self.install("--with-search", "advanced")
        self.assertIn("pip could not install the packages", out)
        self.assertNotIn("ecx-vault-search", self.read(self.mcp)["mcpServers"])
        self.assertEqual(self.fake.calls("ollama"), [])
        self.assertEqual(self.index_runs(), [])

    def test_an_old_python_skips_advanced_and_keeps_keyword_search(self):
        self.env["FAKE_PY_VERSION"] = "3.9"
        out = self.install("--with-search", "advanced")
        self.assertIn("needs Python 3.10 or newer", out)
        self.assertFalse(os.path.exists(self.venv))
        self.assertEqual(self.read(self.mcp)["mcpServers"], {"qmd": {"command": "qmd", "args": ["mcp"]}})
        self.assertEqual(self.state()["level"], "keyword")

    def test_without_npm_advanced_still_installs_and_doctor_warns_about_qmd(self):
        self.fake.remove("npm")
        out = self.install("--with-search", "advanced")
        self.assertIn("needs Node.js (npm) or Bun", out)
        self.assertEqual(list(self.read(self.mcp)["mcpServers"]), ["ecx-vault-search"])
        self.assertIs(self.state()["qmd"], False)
        checks = self.doctor_checks()
        self.assertIsNone(checks["qmd keyword search is not set up"])
        self.assertNotIn("qmd on PATH (vault search)", checks)

    def test_uninstall_removes_only_what_ecx_added(self):
        self.own_settings()
        self.install("--with-search", "advanced")
        self.wait_for_index_runs()
        os.makedirs(os.path.join(self.index, "chroma_db"), exist_ok=True)
        self.run_py(UNINSTALL)
        self.assertEqual(self.read(self.mcp), {"mcpServers": {"mine": {"command": "mine"}}})
        self.assertEqual(self.read(self.toml), USER_TOML)
        self.assertFalse(os.path.exists(self.venv))
        self.assertFalse(os.path.exists(self.index))
        self.assertTrue(os.path.exists(os.path.join(self.vault, "note.md")))
        self.assertFalse(os.path.exists(os.path.join(self.home, ".ecx", "search.json")))
        settings = os.path.join(self.vault, ".claude", "settings.json")   # gone when ECX created it
        self.assertFalse(os.path.exists(settings) and "ecx_advanced.py" in self.read(settings))
        self.assertTrue(os.path.exists(os.path.join(self.fake.bin, "ollama")))   # Ollama itself stays

    def test_uninstall_keeps_a_venv_that_was_there_before_ecx(self):
        os.makedirs(os.path.join(self.venv, "bin"))
        os.symlink(os.path.join(self.fake.bin, "python3.12"), os.path.join(self.venv, "bin", "python"))
        out = self.install("--with-search", "advanced")
        self.assertIn("~/.ecx/venv exists, reused", out)
        self.assertIs(self.state()["advanced"]["venv_created"], False)
        self.run_py(UNINSTALL)
        self.assertTrue(os.path.exists(os.path.join(self.venv, "bin", "python")))

    def test_uninstall_dry_run_changes_nothing(self):
        self.install("--with-search", "advanced")
        self.wait_for_index_runs()
        before = self.tree()
        out = self.run_py(UNINSTALL, "--dry-run")
        self.assertIn("would remove the advanced search environment", out)
        self.assertEqual(self.tree(), before)

    def hook(self, *args):
        r = subprocess.run([sys.executable, HELPER, "reindex", "--vault", self.vault, *args], env=self.env,
                           capture_output=True, text=True, timeout=60)
        self.assertEqual(r.returncode, 0, r.stderr)
        return r.stdout

    def test_session_start_reindex_runs_only_when_notes_changed(self):
        self.own_settings()
        self.install("--with-search", "advanced")
        self.wait_for_index_runs()
        lock = ecx_advanced.lock_path(self.home, self.vault)
        if os.path.exists(lock):
            os.remove(lock)   # the real run removes its own lock; the fake one only logs
        ecx_advanced.shared.save_json(ecx_advanced.stamp_path(self.home, self.vault),
                                      {"fingerprint": ecx_advanced.shared.fingerprint(self.vault)})
        self.assertEqual(self.hook(), "")
        time.sleep(0.5)
        self.assertEqual(len(self.index_runs()), 1)
        with open(os.path.join(self.vault, "new.md"), "w") as f:
            f.write("# New\n")
        self.hook()
        runs = self.wait_for_index_runs(2)
        self.assertEqual(len(runs), 2)
        self.assertNotIn("--force", runs[1])

    def test_reindex_is_a_no_op_for_a_vault_without_advanced_search(self):
        os.makedirs(self.vault)
        self.assertEqual(self.hook(), "")
        self.assertEqual(self.fake.calls(), [])
        self.assertFalse(os.path.exists(os.path.join(self.home, ".ecx")))

    def test_the_background_run_writes_its_stamp_and_skips_the_graph_without_ollama(self):
        os.makedirs(self.vault)   # an empty vault: ingest.py has nothing to embed, so no chromadb is needed
        env = {**self.env, "PATH": os.environ["PATH"]}
        r = subprocess.run([sys.executable, HELPER, "reindex", "--run", "--vault", self.vault, "--fingerprint", "abc"],
                           env=env, capture_output=True, text=True, timeout=120)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("Knowledge graph skipped", r.stdout)
        self.assertEqual(self.read(ecx_advanced.stamp_path(self.home, self.vault))["fingerprint"], "abc")
        self.assertFalse(os.path.exists(ecx_advanced.lock_path(self.home, self.vault)))

    def doctor_checks(self, quick=True):
        code = textwrap.dedent(f"""
            import importlib.util, json, sys
            sys.path.insert(0, {SCRIPTS!r})
            spec = importlib.util.spec_from_file_location("doctor", {DOCTOR!r})
            doctor = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(doctor)
            doctor.run({self.vault!r}, quick={quick!r})
            print("CHECKS " + json.dumps(doctor._checks_log))
        """)
        r = subprocess.run([sys.executable, "-c", code], env=self.env, capture_output=True, text=True,
                           encoding="utf-8", timeout=180)
        line = next((ln for ln in r.stdout.splitlines() if ln.startswith("CHECKS ")), None)
        self.assertIsNotNone(line, r.stdout[-2000:] + r.stderr[-2000:])
        return {c["name"]: c["ok"] for c in json.loads(line[len("CHECKS "):])}

    def test_doctor_rows(self):
        os.makedirs(self.vault)
        self.assertNotIn("advanced search venv (~/.ecx/venv)", self.doctor_checks())
        self.install("--with-search", "advanced")
        self.wait_for_index_runs()
        lock = ecx_advanced.lock_path(self.home, self.vault)
        if os.path.exists(lock):
            os.remove(lock)
        checks = self.doctor_checks()
        self.assertIs(checks["advanced search venv (~/.ecx/venv)"], True)
        self.assertIs(checks["advanced search packages import in the venv (chromadb, lightrag)"], True)
        self.assertIs(checks["advanced search index"], False)
        self.assertIs(checks["advanced search server registered for Claude Code (ecx-vault-search)"], True)
        self.assertNotIn("Ollama not installed (knowledge graph off)", checks)
        os.makedirs(os.path.join(self.index, "chroma_db"))
        self.env["FAKE_IMPORT_FAILS"] = "1"
        self.fake.remove("ollama")
        checks = self.doctor_checks(quick=False)
        self.assertIs(checks["advanced search index"], True)
        self.assertIs(checks["advanced search packages import in the venv (chromadb, lightrag)"], False)
        self.assertIsNone(checks["Ollama not installed (knowledge graph off)"])

    def test_doctor_warns_when_ollama_is_not_reachable(self):
        self.install("--with-search", "advanced")
        checks = self.doctor_checks(quick=False)
        self.assertIsNone(checks["Ollama not reachable (knowledge graph off)"])

    def test_setup_plan_passes_advanced_and_images_and_states_sizes(self):
        r = subprocess.run([sys.executable, SETUP, "plan", "--vault", self.vault, "--mode", "new",
                            "--search", "advanced", "--images"], env=self.env, capture_output=True, text=True, timeout=180)
        out = json.loads(r.stdout)
        self.assertTrue(out["ok"], out)
        self.assertEqual(out["search"], "advanced")
        changes = "\n".join(out["changes"])
        self.assertIn("480 MB", changes)
        self.assertIn("2 GB", changes)
        self.assertEqual(self.fake.calls(), [])
        self.assertFalse(os.path.exists(self.vault))

    def test_setup_status_and_remove_search_cover_advanced(self):
        os.makedirs(self.vault)
        self.install("--with-advanced-images")
        self.wait_for_index_runs()

        def setup(*args):
            r = subprocess.run([sys.executable, SETUP, *args, "--vault", self.vault], env=self.env,
                               capture_output=True, text=True, timeout=180)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            return r.stdout

        parts = {p["id"]: p for p in json.loads(setup("status"))["parts"]}
        self.assertEqual(parts["search"]["level"], "advanced")
        self.assertIn("CLIP", parts["search"]["detail"])
        setup("remove", "--part", "search")
        self.assertFalse(os.path.exists(self.venv))
        self.assertFalse(os.path.exists(self.mcp))
        self.assertFalse(os.path.exists(self.toml))
        settings = os.path.join(self.vault, ".claude", "settings.json")
        with open(settings) as f:
            self.assertNotIn("ecx_advanced.py", f.read())
        self.assertIn("inject --me claude", open(settings).read())   # the rest of ECX stays


if __name__ == "__main__":
    unittest.main()
