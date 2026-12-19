"""Image and PDF search: every image and PDF page in the vault goes into ChromaDB as a CLIP
(ViT-B-32) vector, in the collection vault_visual. A text query then finds pictures, because
CLIP puts text and images in the same space. Incremental: only changed files are re-embedded.

    ECX_VAULT=~/vault ~/.ecx/venv/bin/python memory/advanced/multimodal_ingest.py [--force]

Needs the optional image packages (requirements-images.txt: torch, open_clip, pymupdf, pillow).
The CLIP model (about 350 MB) downloads the first time. No Ollama needed.
"""
import argparse
import os

import shared

COLLECTION = shared.VISUAL_COLLECTION


def embed_image(img):
    import torch
    model, preprocess, _ = shared.clip()
    with torch.no_grad():
        emb = model.encode_image(preprocess(img).unsqueeze(0))
        emb = emb / emb.norm(dim=-1, keepdim=True)
    return emb[0].tolist()


def pdf_pages(path, dpi=150):
    import fitz   # pymupdf
    from PIL import Image
    doc = fitz.open(path)
    try:
        for page in doc:
            pix = page.get_pixmap(dpi=dpi)
            yield Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
    finally:
        doc.close()


def main(argv=None):
    shared.utf8_stdout()
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="re-embed every image and PDF")
    a = ap.parse_args(argv)
    vault = shared.vault()
    state_file = os.path.join(shared.data_dir(vault), "visual_sync_state.json")
    state = {} if a.force else shared.load_json(state_file)
    current = {rel: full for rel, full in shared.walk(vault, shared.IMAGE_EXTS | shared.PDF_EXTS)}
    changed = [rel for rel, full in current.items() if state.get(rel) != os.path.getmtime(full)]
    deleted = [rel for rel in state if rel not in current]
    if not changed and not deleted:
        print("Image index: nothing changed.")
        return

    import chromadb
    from PIL import Image
    print(f"Image index: {len(changed)} changed, {len(deleted)} deleted (loading CLIP)", flush=True)
    os.makedirs(shared.chroma_path(vault), exist_ok=True)
    client = chromadb.PersistentClient(path=shared.chroma_path(vault))
    col = client.get_or_create_collection(COLLECTION, embedding_function=None, metadata={"hnsw:space": "cosine"})
    for rel in deleted:
        col.delete(where={"source": rel})
        state.pop(rel, None)
    for rel in changed:
        full = current[rel]
        try:
            col.delete(where={"source": rel})
            if os.path.splitext(rel)[1].lower() in shared.PDF_EXTS:
                n = 0
                for i, img in enumerate(pdf_pages(full)):
                    col.add(ids=[f"{rel}::page{i}"], embeddings=[embed_image(img)],
                            documents=[f"Page {i + 1} of {os.path.basename(rel)}"],
                            metadatas=[{"source": rel, "type": "pdf_page", "page": i}])
                    n += 1
                print(f"  PDF: {rel} ({n} pages)", flush=True)
            else:
                with Image.open(full) as img:
                    emb = embed_image(img.convert("RGB"))
                col.add(ids=[f"{rel}::img"], embeddings=[emb], documents=[os.path.basename(rel)],
                        metadatas=[{"source": rel, "type": "image"}])
                print(f"  image: {rel}", flush=True)
            state[rel] = os.path.getmtime(full)
        except Exception as e:
            print(f"  ERROR {rel}: {e}", flush=True)
    shared.save_json(state_file, state)
    print(f"Image index: done, {col.count()} images and pages.")


if __name__ == "__main__":
    main()
