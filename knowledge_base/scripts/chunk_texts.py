from pathlib import Path
import json

from langchain_text_splitters import RecursiveCharacterTextSplitter

ROOT = Path(__file__).resolve().parent
KB_DIR = ROOT.parent
PROJECT_DIR = KB_DIR.parent
OUT_DIR = KB_DIR / "chunks"
OUT_FILE = OUT_DIR / "chunks.jsonl"


def word_count(text: str) -> int:
    return len(text.split())


def read_title(path: Path, text: str) -> str:
    for line in text.splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem


def merge_short_chunks(text: str, docs: list) -> list[tuple[int, int]]:
    spans = []
    for doc in docs:
        start = int(doc.metadata.get("start_index", 0))
        end = start + len(doc.page_content)
        spans.append((start, end))

    merged: list[tuple[int, int]] = []
    for start, end in spans:
        if not merged:
            merged.append((start, end))
            continue
        prev_start, prev_end = merged[-1]
        prev_words = word_count(text[prev_start:prev_end])
        cur_words = word_count(text[start:end])
        combined_words = word_count(text[prev_start:end])
        if (prev_words < 100 or cur_words < 100) and combined_words <= 300:
            merged[-1] = (prev_start, end)
        else:
            merged.append((start, end))
    return merged


splitter = RecursiveCharacterTextSplitter(
    chunk_size=250,
    chunk_overlap=40,
    length_function=word_count,
    separators=["\n\n", "\n", ". ", "? ", "! ", "; ", ", ", " ", ""],
    keep_separator="end",
    add_start_index=True,
)

OUT_DIR.mkdir(parents=True, exist_ok=True)
records = []

for path in sorted(KB_DIR.glob("*.md")):
    text = path.read_text(encoding="utf-8")
    title = read_title(path, text)
    source = path.relative_to(PROJECT_DIR).as_posix()
    docs = splitter.create_documents(
        [text],
        metadatas=[{"source": source, "filename": path.name, "title": title}],
    )
    for index, (start, end) in enumerate(merge_short_chunks(text, docs)):
        chunk_text = text[start:end].strip()
        if not chunk_text:
            continue
        records.append(
            {
                "chunk_id": f"{path.stem}_{index:04d}",
                "chunk_index": index,
                "source": source,
                "filename": path.name,
                "title": title,
                "start_index": start,
                "end_index": end,
                "word_count": word_count(chunk_text),
                "text": chunk_text,
            }
        )

with OUT_FILE.open("w", encoding="utf-8") as fh:
    for record in records:
        fh.write(json.dumps(record, ensure_ascii=False) + "\n")

print(f"files={len(list(KB_DIR.glob('*.md')))} chunks={len(records)} out={OUT_FILE}")
