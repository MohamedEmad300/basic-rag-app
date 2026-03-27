from fastapi import APIRouter, UploadFile
from pdf_service import process_pdf
from vectorstore import all_docs, get_vectorstore
from config import embeddings
import numpy as np

router = APIRouter()


@router.post("/upload_pdf/")
async def upload_pdf(file: UploadFile):
    chunks, total = process_pdf(await file.read(), embeddings)
    return {
        "status": "PDF processed",
        "chunks_added": chunks,
        "total_chunks": total
    }


@router.get("/chunks/")
async def get_chunks():
    chunks = []
    for i, doc in enumerate(all_docs):
        page = doc.metadata.get("page")
        chunks.append({
            "index": i,
            "content": doc.page_content,
            "page": (page + 1) if isinstance(page, int) else (page or "?"),
            "length": len(doc.page_content),
        })
    return {"chunks": chunks, "total": len(chunks)}


@router.get("/similarity/")
async def get_similarity():
    if len(all_docs) < 2:
        return {"matrix": [], "labels": []}

    vs     = get_vectorstore(embeddings)
    result = vs._collection.get(include=["embeddings", "metadatas"])

    vecs  = result.get("embeddings")
    metas = result.get("metadatas")
    if vecs is None: vecs = []
    if metas is None: metas = []

    if len(vecs) < 2:
        return {"matrix": [], "labels": []}

    arr   = np.array(vecs, dtype=np.float32)
    norms = np.linalg.norm(arr, axis=1, keepdims=True)
    arr   = arr / np.maximum(norms, 1e-10)
    sim   = np.clip(np.dot(arr, arr.T), 0.0, 1.0)

    labels = []
    for meta in metas:
        page = (meta or {}).get("page")
        labels.append((page + 1) if isinstance(page, int) else str(page or "?"))

    matrix = [[round(float(v), 3) for v in row] for row in sim.tolist()]
    return {"matrix": matrix, "labels": labels}