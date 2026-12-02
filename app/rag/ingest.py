from pathlib import Path
from uuid import uuid4
from qdrant_client import QdrantClient, models
from app.config import settings
from app.rag.retrieval import _embedder

def main():
    docs = [(p.as_posix(), p.read_text(encoding="utf-8")) for p in Path("knowledge").rglob("*.md")]
    if not docs:
        print("No Markdown playbooks found."); return
    vectors = _embedder().encode([d[1] for d in docs], normalize_embeddings=True).tolist()
    client = QdrantClient(url=settings.qdrant_url)
    client.recreate_collection(settings.qdrant_collection,
        vectors_config=models.VectorParams(size=len(vectors[0]), distance=models.Distance.COSINE))
    points = [models.PointStruct(id=str(uuid4()), vector=vectors[i],
        payload={"source": docs[i][0], "text": docs[i][1], "approved": True}) for i in range(len(docs))]
    client.upsert(collection_name=settings.qdrant_collection, points=points)
    print(f"Ingested {len(points)} playbook(s).")

if __name__ == "__main__":
    main()
