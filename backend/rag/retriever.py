from qdrant_client import QdrantClient
from backend.core.config import get_settings
from functools import lru_cache

settings = get_settings()

@lru_cache(maxsize=1)
def _get_client():
    return QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)

async def retrieve_relevant_context(query: str, top_k: int = 3) -> str:
    return ""