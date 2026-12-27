from pathlib import Path
import argparse
import os
import sys

import chromadb
import torch
from sentence_transformers import SentenceTransformer

ROOT = Path(__file__).resolve().parent
KB_DIR = ROOT.parent
PROJECT_DIR = KB_DIR.parent
INDEX_DIR = Path("knowledge_base") / "chroma"
COLLECTION_NAME = "warhammer_kb"
MODEL_NAME = "BAAI/bge-m3"
DEFAULT_QUERY = "Кто такой Каэлор?"
DEFAULT_TOP_K = 3


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Пример поиска по индексу ChromaDB"
    )
    parser.add_argument(
        "query",
        nargs="?",
        default=DEFAULT_QUERY,
        help="Поисковый запрос на русском или английском",
    )
    parser.add_argument(
        "-k",
        type=int,
        default=DEFAULT_TOP_K,
        help="Сколько чанков вернуть",
    )
    return parser.parse_args()


def preview(text: str, limit: int = 500) -> str:
    compact = " ".join(text.split())
    if len(compact) <= limit:
        return compact
    return compact[:limit].rstrip() + "..."


args = parse_args()
query = args.query.strip()
if not query:
    raise SystemExit("Пустой запрос")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

device = "cuda" if torch.cuda.is_available() else "cpu"
model = SentenceTransformer(MODEL_NAME, device=device)
query_vector = model.encode(
    [query],
    normalize_embeddings=True,
    convert_to_numpy=True,
).tolist()

os.chdir(PROJECT_DIR)
client = chromadb.PersistentClient(path=str(INDEX_DIR))
collection = client.get_collection(COLLECTION_NAME)
result = collection.query(
    query_embeddings=query_vector,
    n_results=args.k,
    include=["documents", "metadatas", "distances"],
)

print(f"query: {query}")
print(f"model: {MODEL_NAME}")
print(f"collection: {COLLECTION_NAME}")
print(f"hits: {len(result['ids'][0])}")

for rank, chunk_id in enumerate(result["ids"][0], start=1):
    meta = result["metadatas"][0][rank - 1]
    text = result["documents"][0][rank - 1]
    distance = result["distances"][0][rank - 1]
    print()
    print(f"[{rank}] {chunk_id} distance={distance:.4f}")
    print(
        f"    title={meta['title']} source={meta['source']} "
        f"chunk_index={meta['chunk_index']} "
        f"pos={meta['start_index']}-{meta['end_index']}"
    )
    print(f"    {preview(text)}")
