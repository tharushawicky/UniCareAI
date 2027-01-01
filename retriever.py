from pathlib import Path

import chromadb
import ollama


# Configuration
DB_PATH = Path(__file__).resolve().parent / "vector_db"

COLLECTION_NAME = "unicare_knowledge_v2"

EMBEDDING_MODEL = "nomic-embed-text"

TOP_K = 3


# Connect to existing vector database
client = chromadb.PersistentClient(
    path=str(DB_PATH)
)

collection = client.get_collection(
    name=COLLECTION_NAME,
    embedding_function=None
)


def retrieve_documents(query, top_k=TOP_K, sources=None):

    if not query.strip():
        return []

    total = collection.count()

    if total == 0:
        return []

    # Generate embedding for student question
    response = ollama.embed(
        model=EMBEDDING_MODEL,
        input="search_query: " + query
    )

    query_embedding = response["embeddings"][0]

    # Search the vector database
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=min(top_k, total),
        # Optional filter to files recommended by the ontology
        where={"source": {"$in": list(sources)}} if sources else None,
        include=[
            "documents",
            "metadatas",
            "distances"
        ]
    )

    retrieved_documents = []

    # Organize retrieved results
    for i in range(len(results["documents"][0])):

        metadata = results["metadatas"][0][i]

        retrieved_documents.append({

            "chunk_id": results["ids"][0][i],

            "text": results["documents"][0][i],

            "source": metadata["source"],

            "page": metadata["page"],

            "category": metadata["category"],

            "distance": results["distances"][0][i]
        })

    return retrieved_documents


if __name__ == "__main__":

    print("\n===== UniCare AI Retriever =====")

    print(f"Stored chunks: {collection.count()}")

    print("Type 'exit' to stop.\n")

    while True:

        query = input("Enter your question: ").strip()

        if query.lower() == "exit":
            print("Retriever stopped.")
            break

        if not query:
            print("Please enter a question.")
            continue

        print("\nSearching knowledge base...\n")

        documents = retrieve_documents(query)

        if not documents:
            print("No documents found.")
            continue

        for index, document in enumerate(
            documents, start=1
        ):

            print("=" * 60)

            print(f"RESULT {index}")

            print("Chunk ID:", document["chunk_id"])

            print("Source:", document["source"])

            print("Page:", document["page"])

            print("Category:", document["category"])

            print(
                "Distance:",
                round(document["distance"], 4)
            )

            print("\nContent:")

            print(document["text"])

            print("=" * 60)

        print()