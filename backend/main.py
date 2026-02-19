import os
import uuid
from fastapi import FastAPI, UploadFile
from pypdf import PdfReader

from backend.models import load_models
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct


app = FastAPI()


def chunk_text(text, size=300, overlap=30):
    chunks = []
    for i in range(0, len(text), size - overlap):
        chunks.append(text[i:i + size])
    return chunks


@app.on_event("startup")
async def startup():

    print("Loading LLM models...")
    chat_model, embed_model = load_models()

    app.state.chat_model = chat_model
    app.state.embed_model = embed_model

    print("Initializing Qdrant (local)...")

    os.makedirs("data/qdrant", exist_ok=True)

    client = QdrantClient(path="data/qdrant")

    # Get embedding dimension dynamically
    test_embedding = embed_model.create_embedding("test")["data"][0]["embedding"]
    vector_size = len(test_embedding)

    # Create collection if not exists
    if "documents" not in [c.name for c in client.get_collections().collections]:
        client.create_collection(
            collection_name="documents",
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE
            )
        )

    app.state.qdrant = client

    print("Startup complete.")


@app.post("/upload")
async def upload(file: UploadFile):

    os.makedirs("data/docs", exist_ok=True)

    path = f"data/docs/{file.filename}"

    with open(path, "wb") as f:
        f.write(await file.read())

    reader = PdfReader(path)

    full_text = ""
    for page in reader.pages:
        full_text += page.extract_text() or ""

    chunks = chunk_text(full_text)

    embed_model = app.state.embed_model
    client = app.state.qdrant

    points = []

    for chunk in chunks:
        embedding = embed_model.create_embedding(chunk)["data"][0]["embedding"]

        points.append(
            PointStruct(
                id=str(uuid.uuid4()),
                vector=embedding,
                payload={
                    "text": chunk,
                    "source": file.filename
                }
            )
        )

    client.upsert(
        collection_name="documents",
        points=points
    )

    return {"chunks_stored": len(points)}




@app.post("/chat")
async def chat(q: str):

    embed_model = app.state.embed_model
    chat_model = app.state.chat_model
    client = app.state.qdrant

    # Embed question
    q_embedding = embed_model.create_embedding(q)["data"][0]["embedding"]

    # Search similar chunks
    results = client.query_points(
        collection_name="documents",
        query=q_embedding,
        limit=8
    )
    sorted_points = sorted(
        results.points,
        key=lambda x: x.score,
        reverse=True
    )

    context_chunks = []
    seen = set()

    for point in sorted_points:
        text = point.payload["text"]
        if text not in seen:
            seen.add(text)
            context_chunks.append(text)

    context = "\n\n".join(context_chunks[:3])  # only top 3
    context = context[:2000]

    prompt = f"""
Answer using the context below.

Context:
{context}

Question:
{q}
"""

    response = chat_model.create_chat_completion(
        messages=[{"role": "user", "content": prompt}],
        max_tokens=200,
        temperature=0.3
    )

    answer = response["choices"][0]["message"]["content"]

    return {"answer": answer}
