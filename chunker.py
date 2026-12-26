from pdf_loader import load_documents

CHUNK_SIZE = 200
CHUNK_OVERLAP = 40


def split_text(text, chunk_size=CHUNK_SIZE,
               overlap=CHUNK_OVERLAP):

    if not 0 <= overlap < chunk_size:
        raise ValueError(
            "Overlap must be smaller than chunk size"
        )

    words = text.split()
    chunks = []

    start = 0

    while start < len(words):

        end = start + chunk_size

        chunk = " ".join(words[start:end])

        chunks.append(chunk)

        if end >= len(words):
            break

        start = end - overlap

    return chunks


def create_chunks(documents):

    all_chunks = []

    for document in documents:

        text_chunks = split_text(document["text"])

        for index, chunk in enumerate(text_chunks):

            all_chunks.append({
                "chunk_id": f"chunk_{len(all_chunks) + 1}",
                "text": chunk,
                "source": document["source"],
                "page": document["page"],
                "category": document["category"],
                "chunk_index": index + 1
            })

    return all_chunks


if __name__ == "__main__":

    print("Loading PDF documents...")

    documents = load_documents()

    print("\nCreating text chunks...")

    chunks = create_chunks(documents)

    print("\n----- Chunking Summary -----")

    print(f"Total pages: {len(documents)}")
    print(f"Total chunks: {len(chunks)}")
    print(f"Chunk size: {CHUNK_SIZE} words")
    print(f"Chunk overlap: {CHUNK_OVERLAP} words")

    if chunks:

        sample = chunks[0]

        print("\n----- Sample Chunk -----")

        print("Chunk ID:", sample["chunk_id"])
        print("Source:", sample["source"])
        print("Page:", sample["page"])
        print("Category:", sample["category"])

        print(
            "Word count:",
            len(sample["text"].split())
        )

        print("\nContent:")
        print(sample["text"])

        print("\nChunking completed successfully!")

    else:
        print("No chunks were created.")