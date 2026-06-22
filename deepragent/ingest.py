import os
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")

from pathlib import Path
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
DB_DIR = Path(__file__).resolve().parent.parent / "db"

_embedder: SentenceTransformer | None = None


def get_embedder() -> SentenceTransformer:
    global _embedder
    if _embedder is None:
        _embedder = SentenceTransformer("BAAI/bge-large-zh-v1.5")
    return _embedder


def get_collection():
    client = chromadb.PersistentClient(
        path=str(DB_DIR),
        settings=Settings(anonymized_telemetry=False),
    )
    return client.get_or_create_collection(
        name="documents",
        metadata={"hnsw:space": "cosine"},
    )


def chunk_text(text: str) -> list[str]:
    paragraphs = text.split("\n\n")
    chunks = []
    buffer = ""
    for p in paragraphs:
        p = p.strip()
        if not p:
            continue
        if len(buffer) + len(p) < CHUNK_SIZE:
            buffer += p + "\n\n"
        else:
            if buffer:
                chunks.append(buffer.strip())
            buffer = p + "\n\n"
    if buffer:
        chunks.append(buffer.strip())
    return chunks


def read_file(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".md":
        return path.read_text(encoding="utf-8")
    if ext == ".txt":
        return path.read_text(encoding="utf-8")
    if ext == ".pdf":
        import fitz
        text = ""
        with fitz.open(str(path)) as doc:
            for page in doc:
                text += page.get_text()
        return text
    if ext == ".docx":
        from docx import Document
        doc = Document(str(path))
        return "\n".join(p.text for p in doc.paragraphs)
    return ""


def ingest(path_str: str):
    path = Path(path_str)
    if not path.exists():
        print(f"文件不存在: {path}")
        return

    text = read_file(path)
    if not text.strip():
        print(f"无法读取内容: {path}")
        return

    chunks = chunk_text(text)
    embedder = get_embedder()
    collection = get_collection()

    existing = collection.count()
    ids = [f"chunk_{existing + i}" for i in range(len(chunks))]
    metadatas = [{"source": str(path), "chunk": i} for i in range(len(chunks))]

    collection.add(
        ids=ids,
        documents=chunks,
        metadatas=metadatas,
        embeddings=embedder.encode(chunks, show_progress_bar=False).tolist(),
    )
    print(f"已导入 {len(chunks)} 个文本块: {path}")


def ingest_all(data_dir: str = "data"):
    base = Path(__file__).resolve().parent.parent / data_dir
    exts = (".md", ".txt", ".pdf", ".docx")
    files = [f for f in base.iterdir() if f.suffix.lower() in exts]
    if not files:
        print(f"{base} 目录下没有可导入的文档")
        return
    for f in files:
        ingest(str(f))
