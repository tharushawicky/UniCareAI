from pathlib import Path

import chromadb
import ollama

from pdf_loader import load_documents
from chunker import create_chunks


# Configuration
DB_PATH = Path(__file__).resolve().parent / "vector_db"

COLLECTION_NAME = "unicare_knowledge_v2"

EMBEDDING_MODEL = "nomic-embed-text"

BATCH_SIZE = 10


def create_vector_store():

    print("Loading PDF documents...")

    documents = load_documents()

    print("\nCreating chunks...")

    chunks = create_chunks(documents)

    total_chunks = len(chunks)

    print(f"Total chunks: {total_chunks}")

    if not chunks:
        print("No chunks found. Check your PDF files.")
        return

    # Create persistent ChromaDB database
    client = chromadb.PersistentClient(
        path=str(DB_PATH)
    )

    # Create or load collection
    collection = client.get_or_create_collection(
        name=COLLECTION_NAME,
        embedding_function=None
    )

    print("\nGenerating embeddings...")
    print("Please wait...\n")

    # Process chunks in batches
    for start in range(0, total_chunks, BATCH_SIZE):

        batch = chunks[start:start + BATCH_SIZE]

        texts = []
        ids = []
        metadatas = []

        for chunk in batch:

            texts.append(chunk["text"])

            ids.append(chunk["chunk_id"])

            metadatas.append({
                "source": chunk["source"],
                "page": chunk["page"],
                "category": chunk["category"],
                "chunk_index": chunk["chunk_index"]
            })

        # Generate document embeddings using Ollama
        response = ollama.embed(
            model=EMBEDDING_MODEL,
            input=[
                "search_document: " + text
                for text in texts
            ]
        )

        embeddings = response["embeddings"]

        # Store embeddings, text and metadata
        collection.upsert(
            ids=ids,
            documents=texts,
            embeddings=embeddings,
            metadatas=metadatas
        )

        completed = start + len(batch)

        percentage = (completed / total_chunks) * 100

        print(
            f"Progress: {completed}/{total_chunks} "
            f"({percentage:.1f}%)"
        )

    # Final summary
    print("\n----- Vector Database Summary -----")

    print(f"Collection: {COLLECTION_NAME}")

    print(f"Embedding model: {EMBEDDING_MODEL}")

    print(f"Total stored chunks: {collection.count()}")

    print(f"Database location: {DB_PATH}")

    print("\nVector database creation completed!")


if __name__ == "__main__":
    create_vector_store()