"""Semantic index of the vault's notes in ChromaDB. Incremental: only notes that changed since
the last run are re-embedded, and deleted notes leave the index.

    ECX_VAULT=~/vault ~/.ecx/venv/bin/python memory/advanced/ingest.py [--force]

Needs no Ollama: the embedding is chromadb's built-in all-MiniLM-L6-v2 (about 80 MB, downloaded
the first time).
"""
import argparse
import os
import re

import shared

COLLECTION = shared.TEXT_COLLECTION


def chunk_markdown(text, max_words=400):
    chunks = []
    for section in re.split(r"\n(?=#{1,3} )", text):
        section = section.strip()
        if len(section) < 50:
            continue
        words = section.split()
        for i in range(0, len(words), max_words):
            chunks.append(" ".join(words[i:i + max_words]))
    return chunks


def scan(vault_path):
    return {rel: os.path.getmtime(full) for rel, full in shared.walk(vault_path, {".md"})}


def main(argv=None):
    shared.utf8_stdout()
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="re-index every note")
    a = ap.parse_args(argv)
    vault = shared.vault()
    state_file = os.path.join(shared.data_dir(vault), "chroma_sync_state.json")
    state = {} if a.force else shared.load_json(state_file)
    current = scan(vault)
    changed = [f for f, mtime in current.items() if state.get(f) != mtime]
    deleted = [f for f in state if f not in current]
    if not changed and not deleted:
        print("Semantic index: nothing changed.")
        return

    import chromadb
    print(f"Semantic index: {len(changed)} changed, {len(deleted)} deleted", flush=True)
    os.makedirs(shared.chroma_path(vault), exist_ok=True)
    client = chromadb.PersistentClient(path=shared.chroma_path(vault))
    col = client.get_or_create_collection(COLLECTION, embedding_function=shared.text_embedding())
    stale = changed + deleted
    for i in range(0, len(stale), 500):
        col.delete(where={"source": {"$in": stale[i:i + 500]}})
    for rel in changed:
        try:
            with open(os.path.join(vault, rel), encoding="utf-8", errors="replace") as f:
                chunks = chunk_markdown(f.read())
        except OSError as e:
            print(f"  could not read {rel}: {e}")
            current.pop(rel, None)
            continue
        if chunks:
            col.add(documents=chunks, ids=[f"{rel}::{i}" for i in range(len(chunks))],
                    metadatas=[{"source": rel, "chunk": i} for i in range(len(chunks))])
            print(f"  indexed: {rel} ({len(chunks)} chunks)", flush=True)
    shared.save_json(state_file, current)
    print(f"Semantic index: done, {col.count()} chunks.")


if __name__ == "__main__":
    main()
