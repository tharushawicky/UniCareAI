from pathlib import Path
from pypdf import PdfReader

# Knowledge base folder
DATA_DIR = Path(__file__).resolve().parent / "data"


def load_documents():
    documents = []

    # Find PDFs inside all subfolders
    for pdf_file in sorted(DATA_DIR.rglob("*.pdf")):

        print(f"\nReading: {pdf_file.name}")

        try:
            reader = PdfReader(pdf_file)

            # Read each page separately
            for page_number, page in enumerate(reader.pages, start=1):

                text = page.extract_text() or ""

                if not text.strip():
                    print(f"Page {page_number}: No text extracted")
                    continue

                documents.append({
                    "text": text.strip(),
                    "source": pdf_file.name,
                    "page": page_number,
                    "category": pdf_file.parent.name
                })

            print(f"Total PDF pages: {len(reader.pages)}")

        except Exception as error:
            print(f"Error reading {pdf_file.name}: {error}")

    return documents


if __name__ == "__main__":

    documents = load_documents()

    print("\n----- Extraction Summary -----")
    print(f"Pages extracted: {len(documents)}")

    if documents:
        print("\n----- Sample Document -----")
        print("Source:", documents[0]["source"])
        print("Category:", documents[0]["category"])
        print("Page:", documents[0]["page"])
        print("Content:", documents[0]["text"][:500])
    else:
        print("No readable PDF text found.")