"""Knowledge graph of the vault with LightRAG, through Ollama. Incremental: only notes that
changed since the last run are sent, and notes LightRAG failed on are retried first.

    ECX_VAULT=~/vault ~/.ecx/venv/bin/python memory/advanced/lightrag_ingest.py [--folder research wiki] [--force]

Needs Ollama running with ECX_EMBED_MODEL (default nomic-embed-text) pulled, and an LLM for
entity extraction: ECX_LLM_MODEL, by default a free Ollama cloud model (run `ollama signin`
once; note text is then sent to Ollama's cloud). Set ECX_LLM_MODEL to a local model to keep
everything on this machine.
"""
import argparse
import asyncio
import os
import sys

import shared


async def main(argv=None):
    shared.utf8_stdout()
    ap = argparse.ArgumentParser()
    ap.add_argument("--folder", nargs="+", help="only these vault subfolders (default: the whole vault)")
    ap.add_argument("--force", action="store_true", help="re-send every note regardless of change")
    a = ap.parse_args(argv)
    vault = shared.vault()
    models = shared.ollama_models()
    if models is None:
        print(f"Knowledge graph: Ollama is not reachable at {shared.OLLAMA_HOST}, skipped.")
        return 0
    if not shared.has_model(models, shared.EMBED_MODEL):
        print(f"Knowledge graph: Ollama has no {shared.EMBED_MODEL}. Run: ollama pull {shared.EMBED_MODEL}")
        return 1

    from lightrag.base import DocStatus
    from lightrag.utils import compute_mdhash_id

    state_file = os.path.join(shared.data_dir(vault), "lightrag_sync_state.json")
    state = shared.load_json(state_file)
    rag = await shared.build_rag(vault)
    try:
        # LightRAG logs extraction errors without raising, so retry what an earlier run left behind.
        before = await rag.doc_status.get_status_counts()
        if before.get("failed") or before.get("pending"):
            print(f"Retrying {before.get('failed', 0)} failed / {before.get('pending', 0)} pending notes", flush=True)
            await rag.apipeline_process_enqueue_documents()

        roots = [os.path.join(vault, f) for f in a.folder] if a.folder else [vault]
        files = []
        for root in roots:
            if not os.path.isdir(root):
                print(f"  {root} does not exist, skipped")
                continue
            files += [(os.path.relpath(full, vault), full) for _, full in shared.walk(root, {".md"})]
        if not a.force:
            files = [(rel, full) for rel, full in files if state.get(rel) != os.path.getmtime(full)]
        print(f"Knowledge graph: {len(files)} changed notes", flush=True)

        for i, (rel, full) in enumerate(files, 1):
            try:
                with open(full, encoding="utf-8", errors="ignore") as f:
                    text = f.read().strip()
                if len(text) >= 100:
                    doc = f"Source: {rel}\n\n{text}"
                    await rag.ainsert(doc)
                    status = await rag.doc_status.get_by_id(compute_mdhash_id(doc, prefix="doc-"))
                    if (status or {}).get("status") != "processed":
                        print(f"  [{i}/{len(files)}] FAILED {rel}: {(status or {}).get('error_msg', 'no status')}"[:300], flush=True)
                        continue
                state[rel] = os.path.getmtime(full)
                print(f"  [{i}/{len(files)}] indexed: {rel}", flush=True)
            except Exception as e:
                print(f"  [{i}/{len(files)}] ERROR {rel}: {e}", flush=True)
        shared.save_json(state_file, state)

        failed = await rag.doc_status.get_docs_by_status(DocStatus.FAILED)
        # "failed" also covers duplicate content (the same text indexed twice), which is not a real failure
        real = [k for k, v in failed.items()
                if not str(getattr(v, "error_msg", "") or "").startswith("Content already exists")]
        if real:
            print(f"Knowledge graph: {len(real)} notes FAILED (is Ollama running, and signed in for a cloud model?)")
            return 1
        print("Knowledge graph: done.")
        return 0
    finally:
        await rag.finalize_storages()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
