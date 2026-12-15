"""The vault search servers answer an MCP client over stdin and stdout, on Windows too.

On Windows the graph and router servers started but never answered: asyncio couldn't read the pipe they were given.
The meaning server read its requests as cp1252, so a search for "café" looked for "cafÃ©".

The libraries they import (chromadb, aiohttp, numpy) aren't installed for the tests, so small stand-ins take their place.
"""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import threading
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Runs a server as its own program, as Claude Code does. The stand-in index returns the query it was asked for.
RUN = textwrap.dedent("""
    import runpy, sys, types
    for name in ("aiohttp", "numpy", "chromadb", "chromadb.utils", "chromadb.utils.embedding_functions"):
        sys.modules[name] = types.ModuleType(name)
    class Index:
        def __init__(self, *a, **k): pass
        def get_collection(self, *a, **k): return self
        def query(self, query_texts, n_results):
            return {"documents": [["you asked for " + query_texts[0]]], "metadatas": [[{"source": "note.md"}]]}
    sys.modules["chromadb"].PersistentClient = Index
    sys.modules["chromadb.utils"].embedding_functions = sys.modules["chromadb.utils.embedding_functions"]
    sys.modules["chromadb.utils.embedding_functions"].SentenceTransformerEmbeddingFunction = Index
    sys.argv = sys.argv[1:]
    runpy.run_path(sys.argv[0], run_name="__main__")
""")


class SearchServers(unittest.TestCase):
    def ask(self, server, *requests, **env):
        """Start the server, send each request and wait for its answer, then close stdin and expect a clean exit."""
        home = tempfile.mkdtemp()
        base = {k: v for k, v in os.environ.items() if k not in ("PYTHONIOENCODING", "ECX_DATA")}
        p = subprocess.Popen([sys.executable, "-c", RUN, os.path.join(ROOT, "vault-search", server)],
                             env={**base, "HOME": home, "USERPROFILE": home, "ECX_VAULT": os.path.join(home, "vault"), **env},
                             stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        stop = threading.Timer(60, p.kill)   # a server that never answers must not hang the tests
        stop.start()
        errors = []
        drain = threading.Thread(target=lambda: errors.append(p.stderr.read()), daemon=True)
        drain.start()
        answers = []
        try:
            for i, (method, params) in enumerate(requests, 1):
                message = {"jsonrpc": "2.0", "id": i, "method": method, "params": params}
                p.stdin.write(json.dumps(message, ensure_ascii=False).encode("utf-8") + b"\n")
                p.stdin.flush()
                line = p.stdout.readline()
                if not line:
                    p.kill()
                    drain.join(10)
                    self.fail(f"{server} didn't answer {method}: {b''.join(errors).decode('utf-8', 'replace')[-1500:]}")
                answers.append(json.loads(line))
            p.stdin.close()
            self.assertEqual(p.wait(30), 0, f"{server} didn't exit when the client closed the connection")
        finally:
            stop.cancel()
            p.kill()
            p.wait()
            drain.join(10)
            for f in (p.stdin, p.stdout, p.stderr):
                f.close()
        self.assertEqual([a["id"] for a in answers], list(range(1, len(requests) + 1)))
        return [a["result"] for a in answers]

    def test_every_server_answers_and_exits_with_the_client(self):
        for server, tool in (("mcp_server.py", "search_vault"), ("lightrag_mcp_server.py", "graph_search_vault"),
                             ("smart_router_mcp_server.py", "smart_search_vault")):
            with self.subTest(server=server):
                hello, tools = self.ask(server, ("initialize", {}), ("tools/list", {}))
                self.assertIn("serverInfo", hello)
                self.assertIn(tool, [t["name"] for t in tools["tools"]])

    def test_a_search_keeps_the_letters_of_the_query(self):
        query = "café 日記"
        found, = self.ask("mcp_server.py", ("tools/call", {"name": "search_vault", "arguments": {"query": query}}),
                          LC_ALL="C", LANG="C", PYTHONUTF8="0", PYTHONCOERCECLOCALE="0")
        self.assertIn("you asked for " + query, found["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
