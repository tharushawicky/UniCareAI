from retriever import collection
import re


# Topics and alternative terminology
TOPICS = {

    "GPA Calculation": [
        "GPA",
        "CGPA",
        "grade point",
        "grade point average",
        "weighted average"
    ],

    "Repeat Examination": [
        "repeat examination",
        "repeat exam",
        "repeat subject",
        "repeat module",
        "re-sit",
        "resit",
        "referred examination",
        "supplementary examination"
    ],

    "Degree Classification": [
        "first class",
        "second class",
        "degree classification",
        "class honours",
        "class honors"
    ],

    "Grading System": [
        "grading system",
        "grade point value",
        "grading scale",
        "credit hours",
        "letter grade"
    ],

    "Student Counselling": [
        "counselling",
        "counseling",
        "counsellor",
        "counselor",
        "psychological"
    ],

    "Student Wellbeing": [
        "stress management",
        "mental health",
        "anxiety",
        "examination stress",
        "time management"
    ]
}


def check_knowledge():

    results = collection.get(
        include=["documents", "metadatas"]
    )

    documents = results["documents"]
    metadatas = results["metadatas"]

    print("\n===== KNOWLEDGE BASE ANALYSIS =====")

    print(f"Total chunks: {len(documents)}")

    for topic, keywords in TOPICS.items():

        print("\n" + "=" * 60)
        print(f"TOPIC: {topic}")
        print("=" * 60)

        matches = []

        for i, text in enumerate(documents):

            for keyword in keywords:

                pattern = (
                    r"\b"
                    + re.escape(keyword)
                    + r"\b"
                )

                match = re.search(
                    pattern,
                    text,
                    re.IGNORECASE
                )

                if match:

                    start = max(0, match.start() - 80)

                    end = min(
                        len(text),
                        match.end() + 120
                    )

                    matches.append({
                        "keyword": keyword,
                        "source": metadatas[i]["source"],
                        "page": metadatas[i]["page"],
                        "content": text[start:end]
                    })

                    break

        print(f"Matching chunks: {len(matches)}")

        if matches:

            for item in matches[:5]:

                print("\nKeyword:", item["keyword"])
                print("Source:", item["source"])
                print("Page:", item["page"])
                print("Content:", item["content"])

        else:
            print("No matching keywords found.")

    print("\nKnowledge base analysis completed!")


if __name__ == "__main__":
    check_knowledge()