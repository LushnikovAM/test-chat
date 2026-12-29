from pathlib import Path
import json

import chromadb
import numpy as np

ROOT = Path(__file__).resolve().parent
KB_DIR = ROOT.parent
VECTORS_FILE = KB_DIR / "embeddings" / "embeddings.npy"
META_FILE = KB_DIR / "embeddings" / "metadata.jsonl"
INDEX_DIR = KB_DIR / "chroma"
COLLECTION_NAME = "warhammer_kb"
BATCH_SIZE = 200


def load_metadata(path: Path) -> list[dict]:
    rows = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


vectors = np.load(VECTORS_FILE)
rows = load_metadata(META_FILE)

if len(rows) != len(vectors):
    raise SystemExit(
        f"metadata={len(rows)} vectors={len(vectors)}: counts must match"
    )

INDEX_DIR.mkdir(parents=True, exist_ok=True)
client = chromadb.PersistentClient(path=str(INDEX_DIR))

existing = {collection.name for collection in client.list_collections()}
if COLLECTION_NAME in existing:
    client.delete_collection(COLLECTION_NAME)

collection = client.create_collection(
    name=COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"},
)

for start in range(0, len(rows), BATCH_SIZE):
    part = rows[start : start + BATCH_SIZE]
    collection.add(
        ids=[row["chunk_id"] for row in part],
        embeddings=vectors[start : start + BATCH_SIZE].tolist(),
        documents=[row["text"] for row in part],
        metadatas=[
            {
                "source": row["source"],
                "filename": row["filename"],
                "title": row["title"],
                "chunk_index": row["chunk_index"],
                "start_index": row["start_index"],
                "end_index": row["end_index"],
                "word_count": row["word_count"],
            }
            for row in part
        ],
    )

print(
    f"collection={COLLECTION_NAME} chunks={collection.count()} "
    f"dim={vectors.shape[1]} out={INDEX_DIR}"
)
