from qdrant_client import QdrantClient
from langchain_ollama import OllamaEmbeddings
from langchain_qdrant import QdrantVectorStore


QDRANT_URL = "http://localhost:6333"
COLLECTION_NAME = "pdf_collection"


# Connect to Qdrant
client = QdrantClient(url=QDRANT_URL)


# Same embedding model used during ingestion
embeddings = OllamaEmbeddings(
    model="nomic-embed-text"
)


# Connect to our PDF collection
vector_store = QdrantVectorStore(
    client=client,
    collection_name=COLLECTION_NAME,
    embedding=embeddings,
)


def retrieve_chunks(query: str, k: int = 5):
    """
    Retrieve the top-k relevant chunks from Qdrant.
    """
    return vector_store.similarity_search(query, k=k)