from .ingest import get_collection, get_embedder

TOP_K = 3


def retrieve(query: str, top_k: int = TOP_K) -> list[dict]:
    embedder = get_embedder()
    collection = get_collection()

    q_emb = embedder.encode([query], show_progress_bar=False).tolist()
    results = collection.query(
        query_embeddings=q_emb,
        n_results=min(top_k, collection.count()),
    )

    docs = []
    for i in range(len(results["ids"][0])):
        docs.append({
            "id": results["ids"][0][i],
            "content": results["documents"][0][i],
            "score": results["distances"][0][i] if results["distances"] else 0,
            "source": results["metadatas"][0][i].get("source", ""),
        })
    return docs


def format_context(docs: list[dict]) -> str:
    parts = []
    for i, d in enumerate(docs, 1):
        parts.append(f"[{i}] 来源: {d['source']}\n{d['content']}")
    return "\n\n".join(parts)
