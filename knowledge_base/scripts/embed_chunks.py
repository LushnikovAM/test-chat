from pathlib import Path
import json
import time

import numpy as np
import torch
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent
KB_DIR = ROOT.parent
CHUNKS_FILE = KB_DIR / "chunks" / "chunks.jsonl"
OUT_DIR = KB_DIR / "embeddings"
VECTORS_FILE = OUT_DIR / "embeddings.npy"
META_FILE = OUT_DIR / "metadata.jsonl"
INFO_FILE = OUT_DIR / "info.json"

MODEL_NAME = "BAAI/bge-m3"
BATCH_SIZE = 16


def load_chunks(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


chunks = load_chunks(CHUNKS_FILE)
device = "cuda" if torch.cuda.is_available() else "cpu"
model = SentenceTransformer(MODEL_NAME, device=device)

started = time.perf_counter()
vectors = model.encode(
    [row["text"] for row in chunks],
    batch_size=BATCH_SIZE,
    normalize_embeddings=True,
    show_progress_bar=True,
    convert_to_numpy=True,
)
elapsed = time.perf_counter() - started

OUT_DIR.mkdir(parents=True, exist_ok=True)
np.save(VECTORS_FILE, np.asarray(vectors, dtype=np.float32))

with META_FILE.open("w", encoding="utf-8") as fh:
    for row in chunks:
        meta = {
            "chunk_id": row["chunk_id"],
            "chunk_index": row["chunk_index"],
            "source": row["source"],
            "filename": row["filename"],
            "title": row["title"],
            "start_index": row["start_index"],
            "end_index": row["end_index"],
            "word_count": row["word_count"],
            "text": row["text"],
        }
        fh.write(json.dumps(meta, ensure_ascii=False) + "\n")

info = {
    "model": MODEL_NAME,
    "model_url": "https://huggingface.co/BAAI/bge-m3",
    "embedding_size": int(vectors.shape[1]),
    "chunks": len(chunks),
    "device": device,
    "seconds": round(elapsed, 2),
}
INFO_FILE.write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
print(
    f"model={MODEL_NAME} chunks={len(chunks)} dim={vectors.shape[1]} "
    f"device={device} seconds={elapsed:.2f} out={OUT_DIR}"
)
