"""Settings and helpers shared by the advanced memory stack (and by scripts/ecx_advanced.py).

Standard library only at import time, so the installer, doctor and the session-start hook can
load it with any Python. The heavy packages (chromadb, lightrag, torch, open_clip) are imported
inside the functions that need them, from the ~/.ecx/venv that `install.py --with-search advanced`
creates.

The vault comes from ECX_VAULT. Each vault gets its own index folder under ~/.ecx/indexes.
"""
import asyncio
import hashlib
import json
import os
import re
import sys
import threading
import urllib.request

DEFAULTS = {"ECX_OLLAMA_HOST": "http://localhost:11434",
            "ECX_LLM_MODEL": "gemma4:31b-cloud",   # free Ollama cloud model: run `ollama signin` once
            "ECX_EMBED_MODEL": "nomic-embed-text"}
EMBED_DIM = 768

TEXT_COLLECTION = "vault"
VISUAL_COLLECTION = "vault_visual"
SKIP_DIRS = {".claude", ".codex", ".obsidian", ".git", ".github", "archive", ".agents", "node_modules",
             "graphify-out", ".margin-history", ".superpowers", ".impeccable", ".trash"}
SKIP_FILES = {"MEMORY.md"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
PDF_EXTS = {".pdf"}


def vault():
    """The notes folder: ECX_VAULT, or ~/vault."""
    return os.path.realpath(os.path.expanduser(os.environ.get("ECX_VAULT", "~/vault")))


def load_settings(vault_path=None):
    """Set the Ollama address and models: from the environment, else what install saved for this vault in
    ~/.ecx/search.json, else the defaults. Apps start the search server without the shell's variables."""
    global OLLAMA_HOST, LLM_MODEL, EMBED_MODEL
    entry = load_json(os.path.join(os.path.expanduser("~"), ".ecx", "search.json")).get(vault_path or vault())
    for key in ("advanced", "settings"):
        entry = entry.get(key) if isinstance(entry, dict) else None
    saved = entry if isinstance(entry, dict) else {}
    OLLAMA_HOST, LLM_MODEL, EMBED_MODEL = (os.environ.get(k) or saved.get(k) or d for k, d in DEFAULTS.items())


def index_dir(home, vault_path):
    """This vault's own index: ~/.ecx/indexes/<name>-<hash of the real path>."""
    real = os.path.normcase(os.path.realpath(os.path.expanduser(vault_path)))
    slug = re.sub(r"[^A-Za-z0-9_-]", "-", os.path.basename(real.rstrip("/\\")) or "vault")[:32]
    digest = hashlib.sha256(real.encode("utf-8", "surrogateescape")).hexdigest()[:16]
    return os.path.join(home, ".ecx", "indexes", f"{slug}-{digest}")


def data_dir(vault_path=None):
    return index_dir(os.path.expanduser("~"), vault_path or vault())


def chroma_path(vault_path=None):
    return os.path.join(data_dir(vault_path), "chroma_db")


def lightrag_path(vault_path=None):
    return os.path.join(data_dir(vault_path), "lightrag_db")


def walk(vault_path, exts):
    """(relative path, absolute path) of every file under the vault with one of exts, skipping
    tool folders and the archive."""
    for root, dirs, files in os.walk(vault_path):
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
        for name in sorted(files):
            if os.path.splitext(name)[1].lower() in exts and name not in SKIP_FILES:
                full = os.path.join(root, name)
                yield os.path.relpath(full, vault_path), full


def fingerprint(vault_path, images=False):
    """A hash of every indexed file's path, size and change time. Equal hashes: nothing to index."""
    exts = {".md"} | (IMAGE_EXTS | PDF_EXTS if images else set())
    h = hashlib.sha256()
    for rel, full in walk(vault_path, exts):
        try:
            st = os.stat(full)
        except OSError:
            continue
        h.update(f"{rel}\0{st.st_size}\0{st.st_mtime_ns}\n".encode("utf-8", "surrogateescape"))
    return h.hexdigest()


def load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


load_settings()


def utf8_stdout():
    """Note names are UTF-8; Windows gives pipes cp1252, which can't print them."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):   # None under pythonw
            stream.reconfigure(encoding="utf-8", errors="replace")


# Ollama: needed for the knowledge graph (LightRAG), never for semantic search.

def ollama_models(host=None, timeout=2):
    """Names of the models Ollama has, or None when Ollama is not reachable."""
    try:
        with urllib.request.urlopen((host or OLLAMA_HOST).rstrip("/") + "/api/tags", timeout=timeout) as r:
            data = json.loads(r.read().decode("utf-8", "replace"))
    except Exception:
        return None
    return [m.get("name", "") for m in data.get("models", []) if isinstance(m, dict)]


def has_model(models, name):
    return any(m == name or m.startswith(name + ":") for m in models or [])


async def ollama_embed(texts, **kwargs):
    import aiohttp
    import numpy as np
    if isinstance(texts, str):
        texts = [texts]
    async with aiohttp.ClientSession() as s:
        async with s.post(f"{OLLAMA_HOST}/api/embed", json={"model": EMBED_MODEL, "input": texts},
                          timeout=aiohttp.ClientTimeout(total=120)) as r:
            data = await r.json()
    if "embeddings" not in data:
        raise RuntimeError(f"Ollama could not embed with {EMBED_MODEL}: {data.get('error', data)}")
    return np.array(data["embeddings"], dtype=np.float32)


async def build_rag(vault_path=None):
    """A LightRAG instance over this vault's graph, using Ollama for the LLM and embeddings."""
    from lightrag import LightRAG
    from lightrag.llm.ollama import ollama_model_complete
    from lightrag.utils import EmbeddingFunc

    path = lightrag_path(vault_path)
    os.makedirs(path, exist_ok=True)
    rag = LightRAG(
        working_dir=path,
        llm_model_func=ollama_model_complete,
        llm_model_name=LLM_MODEL,
        llm_model_kwargs={"host": OLLAMA_HOST, "options": {"num_ctx": 8192}},
        embedding_func=EmbeddingFunc(embedding_dim=EMBED_DIM, max_token_size=8192, func=ollama_embed),
    )
    await rag.initialize_storages()
    return rag


def graph_ready(vault_path=None):
    """True when a graph has been built and Ollama answers."""
    path = lightrag_path(vault_path)
    return os.path.isdir(path) and bool(os.listdir(path)) and ollama_models() is not None


# ChromaDB text search. The embedding is chromadb's built-in all-MiniLM-L6-v2 (ONNX, no torch);
# it downloads about 80 MB the first time.

def text_embedding():
    from chromadb.utils import embedding_functions
    return embedding_functions.DefaultEmbeddingFunction()


def search_text(query, n=5, vault_path=None):
    import chromadb
    client = chromadb.PersistentClient(path=chroma_path(vault_path))
    col = client.get_collection(TEXT_COLLECTION, embedding_function=text_embedding())
    res = col.query(query_texts=[query], n_results=n)
    docs, metas = res["documents"][0], res["metadatas"][0]
    return "\n\n---\n\n".join(f"[{m.get('source', '?')}]\n{d[:600]}" for d, m in zip(docs, metas))


# CLIP image and PDF search (only with the optional image packages).

def images_available():
    import importlib.util
    return all(importlib.util.find_spec(m) for m in ("torch", "open_clip"))


_clip = None


def clip():
    """CLIP ViT-B-32 (model, preprocess, tokenizer), loaded once. Downloads about 350 MB the first time."""
    global _clip
    if _clip is None:
        import open_clip
        model, _, preprocess = open_clip.create_model_and_transforms("ViT-B-32", pretrained="openai")
        model.eval()
        _clip = (model, preprocess, open_clip.get_tokenizer("ViT-B-32"))
    return _clip


def clip_text(text):
    import torch
    model, _, tok = clip()
    with torch.no_grad():
        emb = model.encode_text(tok([text]))
        emb = emb / emb.norm(dim=-1, keepdim=True)
    return emb[0].tolist()


def notes_embedding(rel, vault_path):
    """Notes in the image's folder or its parent that embed it, so a hit can open the note."""
    name = os.path.basename(rel)
    found = []
    folder = os.path.dirname(os.path.join(vault_path, rel))
    for d in {folder, os.path.dirname(folder)}:
        try:
            entries = os.listdir(d)
        except OSError:
            continue
        for f in entries:
            if f.endswith(".md"):
                fp = os.path.join(d, f)
                try:
                    with open(fp, encoding="utf-8", errors="ignore") as fh:
                        if name in fh.read():
                            found.append(os.path.relpath(fp, vault_path))
                except OSError:
                    pass
                if len(found) == 3:
                    return found
    return found


def search_images(query, n=5, vault_path=None):
    import chromadb
    vault_path = vault_path or vault()
    client = chromadb.PersistentClient(path=chroma_path(vault_path))
    col = client.get_collection(VISUAL_COLLECTION, embedding_function=None)
    res = col.query(query_embeddings=[clip_text(query)], n_results=n * 4)
    out, seen = [], set()
    for meta, dist in zip(res["metadatas"][0], res["distances"][0]):
        key = (meta["source"].rsplit("/", 1)[-1], meta.get("page"))   # the same file copied in two folders
        if key in seen:
            continue
        seen.add(key)
        if len(out) == n:
            break
        line = f"[{meta['source']}]" + (f" page {meta['page'] + 1}" if meta.get("type") == "pdf_page" else "")
        line += f"  (similarity {1 - dist:.2f})"
        notes = notes_embedding(meta["source"], vault_path) if meta.get("type") == "image" else []
        if notes:
            line += "\n  appears in: " + ", ".join(notes)
        out.append(line)
    return "\n".join(out)


# A minimal MCP server over stdio: one JSON-RPC message per line.

def reply(mid, result=None, error=None):
    msg = {"jsonrpc": "2.0", "id": mid}
    if error:
        msg["error"] = {"code": -32601, "message": error}
    else:
        msg["result"] = result
    return msg


def text_result(mid, text):
    return reply(mid, {"content": [{"type": "text", "text": text}]})


def initialize(mid, name):
    return reply(mid, {"protocolVersion": "2024-11-05", "capabilities": {"tools": {}},
                       "serverInfo": {"name": name, "version": "2.0.0"}})


def _read_stdin(loop, reader):
    """Runs in a thread and passes stdin to the loop: on Windows asyncio can't read the pipe itself."""
    fd = sys.stdin.fileno()
    while chunk := os.read(fd, 4096):
        loop.call_soon_threadsafe(reader.feed_data, chunk)
    loop.call_soon_threadsafe(reader.feed_eof)


async def _serve(handle):
    loop = asyncio.get_running_loop()
    reader = asyncio.StreamReader()
    threading.Thread(target=_read_stdin, args=(loop, reader), daemon=True).start()
    buffer = b""
    while True:
        chunk = await reader.read(4096)
        if not chunk:
            break
        buffer += chunk
        while b"\n" in buffer:
            line, buffer = buffer.split(b"\n", 1)
            if not line.strip():
                continue
            try:
                msg = json.loads(line.decode("utf-8", "replace"))
            except json.JSONDecodeError:
                continue
            if "id" not in msg:          # a notification: no reply
                continue
            resp = await handle(msg)
            if resp is not None:
                sys.stdout.write(json.dumps(resp) + "\n")
                sys.stdout.flush()


def serve(handle):
    """Run an MCP server whose handle(msg) is a coroutine returning the reply (or None)."""
    utf8_stdout()
    asyncio.run(_serve(handle))
