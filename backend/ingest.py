from pypdf import PdfReader
from qdrant_client.models import PointStruct
import uuid

from utils.chunk_generator import universal_chunk
from utils.data_normalisation import clean_text

BATCH_SIZE = 64 # To avoid huge bulk batch size at a time


def ingest_pdf(path, embed_model, client):

    reader = PdfReader(path)
    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""
    text = clean_text(text)
    chunks = universal_chunk(text)
    total_inserted = 0
    for i in range(0, len(chunks), BATCH_SIZE):
        batch_chunks = chunks[i: i+ BATCH_SIZE]
        response = embed_model.create_embedding(batch_chunks)
        embeddings = [item["embedding"] for item in response["data"]]
        points = []
        for chunk, embedding in zip(batch_chunks, embeddings):
            points.append({
                "id": str(uuid.uuid4()),
                "vector": embedding, 
                "payload": {
                    "text": chunk, 
                    "source": path
                }
            })
        client.upsert( collection_name = "documents",  points = points)
        total_inserted += len(points)


    return len(total_inserted)
