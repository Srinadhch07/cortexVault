from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

def init_qdrant():

    client = QdrantClient(
        path="data/qdrant"   # local file storage
    )
    # Normal initialisation
    if not client.collection_exist("documents"):
        client.create_collection(
            collection_name = "documents",
            vectors = VectorParams(
                size = 768,
                distance = Distance.COSINE
            )
        )

    #  Case - 2 : Fresh collection
    # Every time creates new collection if exists by deleting previous one

    # client.recreate_collection(
    #     collection_name="documents",
    #     vectors_config=VectorParams(
    #         size=768,  # embedding size - check the dimensional size  of embedding model.
    #         distance=Distance.COSINE # defines the similarity calculation
    #     ),
    # )
    return client
