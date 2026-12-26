"""Knowledge graph of the vault with LightRAG, through Ollama. Incremental: only notes that
changed since the last run are sent, deleted notes leave the graph, and failed notes are retried first.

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
import tempfile

import shared


def in_scope(rel, folders):
    """A folder selection matches path components, not a string prefix."""
    return any(folder == "." or os.path.commonpath((rel, folder)) == folder for folder in folders)


async def docs_by_status(rag, status):
    # LightRAG 1.5 removed the singular method used by 1.4.
    if hasattr(rag.doc_status, "get_docs_by_statuses"):
        return await rag.doc_status.get_docs_by_statuses([status])
    return await rag.doc_status.get_docs_by_status(status)


async def legacy_ids(rag, paths, doc_status):
    """Old state stored no hashes. Recover only exact Source headers from full documents."""
    found = {rel: [] for rel in paths}
    if found:
        for status in doc_status:
            for doc_id in await docs_by_status(rag, status):
                if not doc_id.startswith("doc-"):
                    continue
                doc = await rag.full_docs.get_by_id(doc_id)
                header = (doc or {}).get("content", "").partition("\n\n")[0]
                if header.startswith("Source: ") and header[8:] in found:
                    found[header[8:]].append(doc_id)
    return found


def save_state(path, state):
    """Journal atomically so interruption cannot leave a truncated sync state."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, temp = tempfile.mkstemp(dir=os.path.dirname(path))
    os.close(fd)
    try:
        shared.save_json(temp, state)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.remove(temp)


async def remove_document(rag, doc_id):
    result = await rag.adelete_by_doc_id(doc_id)
    if result.status not in ("success", "not_found"):
        raise RuntimeError(f"could not delete {doc_id}: {result.message}")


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

        if not os.path.isdir(vault):
            print(f"Knowledge graph: vault {vault} does not exist, skipped.")
            return 1
        folders = [os.path.normpath(f) for f in a.folder] if a.folder else ["."]
        if any(os.path.isabs(f) or f == ".." or f.startswith(".." + os.sep) for f in folders):
            print("Knowledge graph: --folder must stay inside the vault.")
            return 1
        roots = [os.path.join(vault, f) for f in folders]
        files = {}
        for root in roots:
            if not os.path.isdir(root):
                print(f"  {root} does not exist, skipped")
                continue
            files.update((os.path.relpath(full, vault), full) for _, full in shared.walk(root, {".md"}))

        # A legacy timestamp cannot identify the old document if its text changed or vanished.
        # Read LightRAG's stored full documents, not a hash of the current file.
        legacy = await legacy_ids(rag, [rel for rel, value in state.items()
                                       if not isinstance(value, dict) and in_scope(rel, folders)], DocStatus)
        changed = [(rel, full) for rel, full in files.items()
                   if a.force or not isinstance(state.get(rel), dict)
                   or state[rel].get("pending_ids")
                   or state[rel].get("mtime") != os.path.getmtime(full)]
        deleted = [rel for rel in state if in_scope(rel, folders) and rel not in files]
        print(f"Knowledge graph: {len(changed)} changed notes", flush=True)
        errors = False

        def previous_ids(rel):
            value = state.get(rel)
            if isinstance(value, dict):
                return list(dict.fromkeys(([value["doc_id"]] if value.get("doc_id") else [])
                                          + value.get("pending_ids", [])))
            return legacy.get(rel, [])

        for i, (rel, full) in enumerate(changed, 1):
            try:
                mtime = os.path.getmtime(full)
                with open(full, encoding="utf-8", errors="ignore") as f:
                    text = f.read().strip()
                doc_id = None
                old_ids = previous_ids(rel)
                if len(text) >= 100:
                    doc = f"Source: {rel}\n\n{text}"
                    doc_id = compute_mdhash_id(doc, prefix="doc-")
                # Journal all IDs before side effects. A failed or interrupted insertion/deletion
                # must also be recoverable if the note vanishes before the next sync.
                pending = list(dict.fromkeys(old_ids + ([doc_id] if doc_id else [])))
                state[rel] = {"mtime": mtime, "doc_id": None, "pending_ids": pending}
                save_state(state_file, state)
                if doc_id:
                    status = await rag.doc_status.get_by_id(doc_id)
                    if (status or {}).get("status") != "processed":
                        await rag.ainsert(doc)
                        status = await rag.doc_status.get_by_id(doc_id)
                    if (status or {}).get("status") != "processed":
                        print(f"  [{i}/{len(changed)}] FAILED {rel}: {(status or {}).get('error_msg', 'no status')}"[:300], flush=True)
                        errors = True
                        continue
                for old_id in old_ids:
                    if old_id != doc_id:
                        await remove_document(rag, old_id)
                state[rel] = {"mtime": mtime, "doc_id": doc_id}
                save_state(state_file, state)
                print(f"  [{i}/{len(changed)}] indexed: {rel}", flush=True)
            except Exception as e:
                errors = True
                print(f"  [{i}/{len(changed)}] ERROR {rel}: {e}", flush=True)

        for rel in deleted:
            try:
                # A scan may miss unreadable or excluded files; only remove a truly absent note.
                try:
                    os.stat(os.path.join(vault, rel))
                except FileNotFoundError:
                    pass
                else:
                    continue
                for old_id in previous_ids(rel):
                    await remove_document(rag, old_id)
                del state[rel]
                print(f"  removed: {rel}", flush=True)
            except Exception as e:
                errors = True
                print(f"  ERROR removing {rel}: {e}", flush=True)
        save_state(state_file, state)

        failed = await docs_by_status(rag, DocStatus.FAILED)
        # "failed" also covers duplicate content (the same text indexed twice), which is not a real failure
        real = [k for k, v in failed.items()
                if not str(getattr(v, "error_msg", "") or "").startswith("Content already exists")]
        if real:
            print(f"Knowledge graph: {len(real)} notes FAILED (is Ollama running, and signed in for a cloud model?)")
            return 1
        print("Knowledge graph: done." if not errors else "Knowledge graph: some notes could not be synced.")
        return int(errors)
    finally:
        await rag.finalize_storages()


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
