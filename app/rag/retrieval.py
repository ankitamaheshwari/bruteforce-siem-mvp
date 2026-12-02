from functools import lru_cache
from app.config import settings

@lru_cache(maxsize=1)
def _embedder():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(settings.embedding_model_path or settings.embedding_model_name)

def search_playbooks(query, limit=None):
    from qdrant_client import QdrantClient
    from qdrant_client.models import Distance, VectorParams
    vector = _embedder().encode(query, normalize_embeddings=True).tolist()
    client = QdrantClient(url=settings.qdrant_url)
    name = settings.qdrant_collection
    if not client.collection_exists(name):
        client.create_collection(name, vectors_config=VectorParams(size=len(vector), distance=Distance.COSINE))
        return []
    hits = client.query_points(collection_name=name, query=vector, limit=limit or settings.rag_top_k).points
    return [{"text": h.payload.get("text", ""), "source": h.payload.get("source", "unknown"), "score": h.score}
            for h in hits if h.payload.get("approved", False)]
