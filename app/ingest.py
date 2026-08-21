from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import OllamaEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient


QDRANT_URL = "http://localhost:6333"
COLLECTION_NAME = "pdf_collection"


def ingest_pdf(pdf_path: str):
    """
    Load a PDF, split it into chunks,
    create embeddings, and store them in Qdrant.
    """

    print("Loading PDF...")

    loader = PyPDFLoader(pdf_path)
    documents = loader.load()

    print(f"Loaded {len(documents)} pages.")

    print("Splitting document into chunks...")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = text_splitter.split_documents(documents)

    print(f"Created {len(chunks)} chunks.")

    print("Loading embedding model...")

    embeddings = OllamaEmbeddings(
        model="nomic-embed-text"
    )

    print("Connecting to Qdrant...")

    client = QdrantClient(url=QDRANT_URL)

    # Remove the previous PDF collection
    if client.collection_exists(COLLECTION_NAME):
        print("Removing previous PDF collection...")
        client.delete_collection(COLLECTION_NAME)

    print("Storing embeddings in Qdrant...")

    QdrantVectorStore.from_documents(
        documents=chunks,
        embedding=embeddings,
        url=QDRANT_URL,
        collection_name=COLLECTION_NAME,
    )

    print("PDF successfully stored in Qdrant!")

    return len(chunks)