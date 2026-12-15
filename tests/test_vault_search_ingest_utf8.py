"""vault-search/ingest.py prints note names as UTF-8, even when stdout's encoding cannot hold them.

On Windows the default is the ANSI code page (cp1252 on most machines), so a note named `日記.md` used to stop
the run with UnicodeEncodeError - and since progress is saved at the very end, every rerun stopped at the same
note. These tests run the script in a Python whose stdout encoding is not UTF-8.
"""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INGEST = os.path.join(ROOT, "vault-search", "ingest.py")


def legacy(code, **env):
    """Run code with stdout on a non-UTF-8 code page, and return what it printed."""
    env = {**os.environ, **env}
    r = subprocess.run(
        [sys.executable, "-"],
        input=textwrap.dedent(code),
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
    )
    if r.returncode:
        raise AssertionError(r.stderr[-3000:])
    return r.stdout


# chromadb isn't installed in CI, so the script gets tiny stand-ins through sys.modules.
STUBS = textwrap.dedent("""
    import json, os, runpy, sys, types

    chromadb = types.ModuleType("chromadb")
    utils = types.ModuleType("chromadb.utils")
    ef = types.ModuleType("chromadb.utils.embedding_functions")

    class SentenceTransformerEmbeddingFunction:
        def __init__(self, model_name):
            self.model_name = model_name

    class Collection:
        def __init__(self):
            self.chunks = []
        def delete(self, where):
            pass
        def add(self, documents, metadatas, ids):
            self.chunks.extend(ids)
        def count(self):
            return len(self.chunks)

    class Client:
        def __init__(self):
            self.col = Collection()
        def list_collections(self):
            return []
        def create_collection(self, name, embedding_function=None):
            return self.col
        def get_collection(self, name, embedding_function=None):
            return self.col

    ef.SentenceTransformerEmbeddingFunction = SentenceTransformerEmbeddingFunction
    utils.embedding_functions = ef
    chromadb.PersistentClient = lambda path: Client()
    chromadb.utils = utils
    sys.modules["chromadb"] = chromadb
    sys.modules["chromadb.utils"] = utils
    sys.modules["chromadb.utils.embedding_functions"] = ef

    # The code page Windows gives a pipe by default. Forced here so the test reproduces the crash anywhere.
    sys.stdout.reconfigure(encoding="cp1252")
""")


class VaultSearchIngestUtf8Test(unittest.TestCase):
    def test_indexes_notes_whose_names_stdout_cannot_encode(self):
        with tempfile.TemporaryDirectory() as td:
            vault = os.path.join(td, "vault")
            data = os.path.join(td, "data")
            os.makedirs(vault)
            os.makedirs(data)
            for name in ("first.md", "日記.md"):
                with open(os.path.join(vault, name), "w", encoding="utf-8") as f:
                    f.write(f"# {name}\n\nA note with more than fifty characters of text in it.\n")

            out = legacy(
                STUBS
                + textwrap.dedent(
                    f"""
                    runpy.run_path({INGEST!r}, run_name="__main__")
                    with open(os.path.join({data!r}, "chroma_sync_state.json")) as f:
                        print("STATE:" + json.dumps(sorted(json.load(f))))
                    """
                ),
                ECX_VAULT=vault,
                ECX_DATA=data,
            )

            self.assertIn("indexed: 日記.md", out)
            state = json.loads(out.rsplit("STATE:", 1)[1])
            self.assertEqual(state, ["first.md", "日記.md"])


if __name__ == "__main__":
    unittest.main()
