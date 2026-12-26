from retriever import collection


def check_faculty_documents():

    results = collection.get(
        include=["documents", "metadatas"]
    )

    print("\n===== Faculty Regulation Analysis =====")

    print("Total chunks:", len(results["documents"]))

    matched = 0

    for i, text in enumerate(results["documents"]):

        metadata = results["metadatas"][i]

        source = metadata.get("source", "")

        page = metadata.get("page")

        if (
            "kdu_degree_regulations_2024"
            in source.lower()
            and str(page) == "75"
        ):

            matched += 1

            print("\n" + "=" * 60)

            print("Chunk ID:", results["ids"][i])

            print("Source:", source)

            print("PDF Page:", page)

            print("Category:", metadata.get("category"))

            print("\nContent:\n")

            print(text)

            print("=" * 60)

    print("\nMatching chunks:", matched)

    if matched == 0:

        print("Computing annexure not found on page 75.")

    else:

        print("Computing annexure page retrieved.")


if __name__ == "__main__":

    check_faculty_documents()