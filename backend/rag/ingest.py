from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from sentence_transformers import SentenceTransformer
from langchain.text_splitter import RecursiveCharacterTextSplitter
from backend.core.config import get_settings
from backend.core.database import SessionLocal
from backend.models.db_models import RAGDocument
import uuid
import logging

logger = logging.getLogger(__name__)
settings = get_settings()

EMBEDDING_MODEL = "BAAI/bge-m3"
EMBEDDING_DIM = 1024

text_splitter = RecursiveCharacterTextSplitter(chunk_size=512, chunk_overlap=50)

MOCK_ARTICLES = [
    {"title": "HIIT and Metabolic Health", "source_id": "pubmed_001",
     "text": "High-intensity interval training (HIIT) significantly improves cardiovascular fitness. Studies show 20-30 minutes of HIIT 3x/week produces similar or greater improvements in VO2max vs continuous exercise. HIIT alternates 30-60s high intensity (85-95% max HR) with 1-2 min recovery. Post-exercise oxygen consumption following HIIT elevates metabolism up to 24 hours."},
    {"title": "Protein and Muscle Hypertrophy", "source_id": "pubmed_002",
     "text": "Muscle protein synthesis is maximized with 0.4g/kg/meal across 4 meals (1.6g/kg/day total). Leucine content is critical — meals need at least 2-3g leucine to maximally stimulate MPS. Animal proteins are superior due to higher leucine and digestibility. Total daily protein matters more than timing. 20-40g protein within 2 hours post-workout aids recovery."},
    {"title": "تأثير التمارين على صحة القلب", "source_id": "pubmed_003",
     "text": "أثبتت الدراسات أن ممارسة التمارين الهوائية بانتظام تقلل من خطر أمراض القلب بنسبة 35%. يُنصح بـ 150 دقيقة أسبوعياً من التمارين المعتدلة. المشي السريع والسباحة من أفضل التمارين. للمبتدئين ابدأ بـ 10 دقائق يومياً وزد تدريجياً."},
]

def get_qdrant_client():
    return QdrantClient(host=settings.qdrant_host, port=settings.qdrant_port)

def setup_collection(client):
    existing = [c.name for c in client.get_collections().collections]
    if settings.qdrant_collection not in existing:
        client.create_collection(
            collection_name=settings.qdrant_collection,
            vectors_config=VectorParams(size=EMBEDDING_DIM, distance=Distance.COSINE)
        )
        logger.info(f"Created collection: {settings.qdrant_collection}")

async def ingest_documents():
    client = get_qdrant_client()
    setup_collection(client)
    model = SentenceTransformer(EMBEDDING_MODEL)
    db = SessionLocal()
    points = []

    for doc in MOCK_ARTICLES:
        chunks = text_splitter.split_text(doc["text"])
        for i, chunk in enumerate(chunks):
            embedding = model.encode(chunk, normalize_embeddings=True).tolist()
            point_id = str(uuid.uuid4())
            points.append(PointStruct(
                id=point_id, vector=embedding,
                payload={"text": chunk, "title": doc["title"], "source_id": doc["source_id"], "chunk_index": i}
            ))
            db.add(RAGDocument(
                source_type="pubmed", source_id=doc["source_id"],
                title=doc["title"], chunk_index=i, qdrant_id=point_id
            ))

    if points:
        client.upsert(collection_name=settings.qdrant_collection, points=points)
    db.commit()
    db.close()
    logger.info(f"Ingested {len(points)} chunks")

if __name__ == "__main__":
    import asyncio
    logging.basicConfig(level=logging.INFO)
    asyncio.run(ingest_documents())
