import re

from retriever import (
    retrieve_documents,
    collection
)

from ontology_handler import (
    analyze_query,
    get_concept_classes,
    get_search_terms
)

from academic_validator import (
    extract_academic_context,
    requires_academic_clarification
)


# ==================================================
# 1. CONFIGURATION
# ==================================================

TOP_K = 3

CANDIDATE_COUNT = 30


# Faculty-specific PDF pages
# Applicable to the KDU Degree Regulations 2024
# 81-page PDF edition

FACULTY_PAGES = {

    "Engineering": {59, 60},

    "Computing": {75},

    "Built Environment": {
        70, 71, 72, 73, 74
    }
}


# ==================================================
# 2. NORMALIZE TEXT
# ==================================================

def normalize_text(text):

    text = text.lower()

    text = re.sub(
        r"[^a-z0-9]+",
        " ",
        text
    )

    return " ".join(text.split())


# ==================================================
# 3. CHECK KEYWORD MATCHES
# ==================================================

def contains_phrase(text, phrase):

    normalized_phrase = normalize_text(phrase)

    if not normalized_phrase:

        return False

    return (
        f" {normalized_phrase} "
        in f" {text} "
    )


# ==================================================
# 4. IDENTIFY DOCUMENT SCOPE
# ==================================================

def identify_document_scope(document, faculty):

    source = document.get(
        "source", ""
    ).lower()

    valid_sources = {

        "kdu_degree_regulations_2024.pdf",

        "kdu_degree_regulations_2024.pdf.pdf"
    }

    if source not in valid_sources:

        return None

    try:

        page = int(document.get("page"))

    except (ValueError, TypeError):

        return None

    # General university regulations
    if 4 <= page <= 34:

        return "general"

    # Faculty-specific regulations
    if page in FACULTY_PAGES.get(faculty, set()):

        return "faculty"

    # Other faculty regulations
    return None


# ==================================================
# 5. KEYWORD SEARCH
# ==================================================

def keyword_search(search_terms):

    if not search_terms:

        return []

    results = collection.get(

        include=[
            "documents",
            "metadatas"
        ]
    )

    matches = []

    for i, text in enumerate(
        results["documents"]
    ):

        metadata = results["metadatas"][i]

        normalized = normalize_text(text)

        matched_terms = [

            term for term in search_terms

            if contains_phrase(
                normalized,
                term
            )
        ]

        if not matched_terms:

            continue

        matches.append({

            "chunk_id": results["ids"][i],

            "text": text,

            "source": metadata["source"],

            "page": metadata["page"],

            "category": metadata["category"],

            "distance": None,

            "keyword_count": len(matched_terms),

            "matched_terms": matched_terms
        })

    matches.sort(

        key=lambda item: item["keyword_count"],

        reverse=True
    )

    return matches


# ==================================================
# 6. COMBINE RETRIEVAL RESULTS
# ==================================================

def combine_results(
    original_results,
    expanded_results,
    keyword_results,
    faculty=None,
    faculty_filter=False
):

    candidates = {}

    result_groups = [

        (original_results, 1.0),

        (expanded_results, 0.8),

        (keyword_results, 1.0)
    ]

    for results, weight in result_groups:

        for rank, document in enumerate(
            results, start=1
        ):

            chunk_id = document["chunk_id"]

            document_scope = identify_document_scope(
                document,
                faculty
            )

            # Exclude unrelated faculty documents
            if faculty_filter:

                if document_scope is None:

                    continue

            # Remove duplicate chunks
            if chunk_id not in candidates:

                candidates[chunk_id] = {

                    **document,

                    "score": 0.0,

                    "scope": document_scope
                }

            # Rank-based scoring
            candidates[chunk_id]["score"] += (

                weight / (10 + rank)
            )

    return list(candidates.values())


# ==================================================
# 7. ONTOLOGY-BASED RERANKING
# ==================================================

def rerank_documents(
    documents,
    analysis,
    search_terms,
    faculty_filter=False,
    repeat_question=False
):

    recommended = analysis.get(
        "recommended_documents", []
    )

    direct_terms = set()

    for concept in analysis.get(
        "detected_concepts", []
    ):

        direct_terms.update(
            get_search_terms(concept)
        )

    for document in documents:

        text = normalize_text(
            document["text"]
        )

        # Recommended document bonus
        if document["source"] in recommended:

            document["score"] += 0.05

        # Match ontology search terms
        matched_terms = [

            term for term in search_terms

            if contains_phrase(text, term)
        ]

        # Direct concept matches
        direct_matches = [

            term for term in direct_terms

            if contains_phrase(text, term)
        ]

        # Keyword relevance bonus
        document["score"] += (

            min(len(matched_terms), 4) * 0.015
        )

        # Direct concept bonus
        document["score"] += (

            min(len(direct_matches), 3) * 0.025
        )

        # Faculty-specific document bonus
        if (
            faculty_filter
            and document.get("scope") == "faculty"
            and matched_terms
        ):

            document["score"] += 0.06

        # Repeat examination registration bonus
        if (
            repeat_question
            and "repeat candidates" in text
        ):

            document["score"] += 0.10

        document["matched_terms"] = sorted(
            matched_terms
        )

    documents.sort(

        key=lambda item: item["score"],

        reverse=True
    )

    return documents


# ==================================================
# 8. DOCUMENT DIVERSITY
# ==================================================

def diversify_documents(documents, limit=5):

    selected = []

    used_sources = set()

    for document in documents:

        source = document["source"]

        if source not in used_sources:

            selected.append(document)

            used_sources.add(source)

        if len(selected) >= limit:

            break

    return selected


# ==================================================
# 9. FACULTY-AWARE DOCUMENT SELECTION
# ==================================================

def select_faculty_documents(
    ranked_documents,
    repeat_question,
    top_k
):

    faculty_documents = []

    general_documents = []

    for document in ranked_documents:

        # Require matching search terminology
        if not document.get("matched_terms"):

            continue

        if document.get("scope") == "faculty":

            faculty_documents.append(document)

        elif document.get("scope") == "general":

            general_documents.append(document)

    # Require relevant faculty evidence
    # for repeat examination questions
    if repeat_question:

        faculty_documents = [

            document
            for document in faculty_documents

            if re.search(

                r"\b(repeat\w*|re[- ]?sit\w*)\b",

                document["text"],

                re.IGNORECASE
            )
        ]

        if not faculty_documents:

            return []

    # Select the strongest faculty passage first,
    # followed by relevant general regulations

    selected = (

        faculty_documents[:1]

        + general_documents

        + faculty_documents[1:]
    )

    return selected[:top_k]


# ==================================================
# 10. MAIN ENHANCED RETRIEVAL FUNCTION
# ==================================================


# Topic-specific terms supplement the ontology without rebuilding Chroma.
# Concerns whose evidence should come only from the documents the
# ontology links to them. A general search for "homesick" otherwise
# returns unrelated conduct rules from the handbooks.
FOCUS_CLASSES = {
    "WellbeingConcern", "FinancialConcern",
    "StudyConcern", "CounsellingConcern"
}


def focus_sources(concepts, analysis):

    if not concepts or not analysis.get("direct_documents"):

        return None

    if all(
        get_concept_classes(concept) & FOCUS_CLASSES
        for concept in concepts
    ):

        return analysis["direct_documents"]

    return None


PROFILES = {
    "counselling": ("counselling_services", ["counsellor",
        "clinical psychologist", "consultant psychologist"]),
    "report": ("ragging", ["reporting channels", "reporting hotline", "hotlines",
        "report to", "reported to", "complaints can", "lodge a complaint",
        "talk to vc", "reporting mechanism", "submit a complaint", "reporting incidents"]),
    "career": ("career", ["career counselling", "career education", "workshops",
        "employability skills", "career information", "career guidance sessions",
        "career fairs", "job fairs", "internships", "mock interviews"]),
    "leave": ("medical", ["medical certificate", "assistant registrar", "government hospital",
        "medical centre", "within seven"]),
    "class": ("degree_regulations", ["award of a class", "first class", "minimum prescribed period",
        "award of classes", "supplementary examination of the last semester"]),
    "repeat": ("degree_regulations", ["repeat candidates", "additional credit load",
        "repeat examinations", "examination fee", "making the payment"])
}


def profile_for(question, concepts, repeat):
    q = normalize_text(question)
    if repeat:
        if concepts & {"FirstClassEligibility", "DegreeClassification"} or re.search(
                r"\b(class|classification|honours)\b", q):
            return "class"
        return "repeat"
    if "UniversityPolicies" in concepts:
        return None
    if ("Ragging" in concepts or "ragging" in q) and re.search(
            r"\b(report\w*|complain\w*|contact|tell|notify|inform|hotline)\b", q):
        return "report"
    if "StudentCounselling" in concepts and re.search(
            r"\b(contacts?|phone|call|email|numbers?|who|reach|details|"
            r"appointment|book|talk to|speak to|see a)\b", q):
        return "counselling"
    if "CareerGuidance" in concepts and not re.search(r"\b(staff|director|duties|committee)\b", q):
        return "career"
    if "MedicalLeave" in concepts:
        return "leave"
    return None


def prioritize(ranked, profile):
    source, terms = PROFILES[profile]
    for doc in ranked:
        if source not in doc["source"].lower():
            continue
        t = normalize_text(doc["text"])
        hits = sum(contains_phrase(t, term) for term in terms)
        if hits:
            doc["score"] += 0.18 + min(hits, 5) * 0.09
        if profile == "report" and re.search(
                r"hotlines?|talk to vc|report(?:ed)? (?:directly )?to|complaints? (?:may|can|should) be (?:made|sent|lodged)", t):
            doc["score"] += 0.65
        if profile == "career" and re.search(r"policy review|implementation responsibility|staff composition|01 post", t):
            doc["score"] -= 0.25
    ranked.sort(key=lambda d: d["score"], reverse=True)


def enhanced_retrieve(question, top_k=TOP_K):

    # ----------------------------------------------
    # Step 1: Analyze ontology
    # ----------------------------------------------

    analysis = analyze_query(question)

    # ----------------------------------------------
    # Step 2: Extract academic context
    # ----------------------------------------------

    context = extract_academic_context(
        question
    )

    analysis["academic_context"] = context

    faculty = context["faculty"]

    intake = context["intake"]

    student_category = context["student_category"]


    # ----------------------------------------------
    # Step 3: Identify question type
    # ----------------------------------------------

    concepts = set(
        analysis.get("detected_concepts", [])
    )

    broad_question = (
        "UniversityPolicies" in concepts
    )

    repeat_question = bool(

        concepts.intersection({

            "RepeatExamination",

            "ExaminationFailure"
        })

        or re.search(

            r"\b(repeat(?:ing|s|ed)?|"
            r"re[- ]?sit(?:ting)?|retake)\b",

            question,

            re.IGNORECASE
        )
    )

    # Add missing repeat concept if necessary
    if (
        repeat_question
        and "RepeatExamination" not in concepts
    ):

        concepts.add("RepeatExamination")

        analysis["detected_concepts"] = sorted(
            concepts
        )

    faculty_filter = (

        repeat_question

        or requires_academic_clarification(
            analysis
        )
    )


    # ----------------------------------------------
    # Step 4: Check missing academic details
    # ----------------------------------------------

    if faculty_filter:

        if (
            faculty is None
            or intake is None
            or student_category is None
        ):

            analysis["scope_status"] = (
                "Missing academic details"
            )

            return [], analysis


    # ----------------------------------------------
    # Step 5: Prepare search terminology
    # ----------------------------------------------

    expanded_query = analysis.get(
        "expanded_query",
        question
    )

    search_terms = set(
        analysis.get("search_terms", [])
    )

    for concept in concepts:

        search_terms.update(
            get_search_terms(concept)
        )

    # Additional repeat examination keywords
    if repeat_question:

        search_terms.update({

            "repeat candidates",

            "repeat examination",

            "re sitting",

            "supplementary examination",

            "scheduled attempts",

            "registration for modules",

            "maximum possible grade",

            "maximum grade"
        })

    profile = profile_for(question, concepts, repeat_question)
    analysis["evidence_profile"] = profile
    if profile:
        terms = PROFILES[profile][1]
        search_terms.update(terms)
        expanded_query += " " + " ".join(terms[:5])
        analysis["expanded_query"] = expanded_query

    analysis["search_terms"] = sorted(
        search_terms
    )

    # Ontology-based filter for wellbeing, study and money concerns
    sources = (
        focus_sources(concepts, analysis)
        if profile in (None, "counselling") else None
    )

    analysis["focused_sources"] = sources or []


    # ----------------------------------------------
    # Step 6: Original semantic search
    # ----------------------------------------------

    original_results = retrieve_documents(

        question,

        top_k=CANDIDATE_COUNT,

        sources=sources
    )


    # ----------------------------------------------
    # Step 7: Ontology-expanded semantic search
    # ----------------------------------------------

    expanded_results = []

    if expanded_query != question:

        expanded_results = retrieve_documents(

            expanded_query,

            top_k=CANDIDATE_COUNT,

            sources=sources
        )


    # ----------------------------------------------
    # Step 8: Keyword search
    # ----------------------------------------------

    keyword_results = keyword_search(
        search_terms
    )

    if sources:

        keyword_results = [
            document for document in keyword_results
            if document["source"] in sources
        ]


    # ----------------------------------------------
    # Step 9: Combine search results
    # ----------------------------------------------

    candidates = combine_results(

        original_results,

        expanded_results,

        keyword_results,

        faculty=faculty,

        faculty_filter=faculty_filter
    )


    # ----------------------------------------------
    # Step 10: Relevance reranking
    # ----------------------------------------------

    ranked = rerank_documents(

        candidates,

        analysis,

        search_terms,

        faculty_filter=faculty_filter,

        repeat_question=repeat_question
    )


    # ----------------------------------------------
    # Step 11: Faculty-specific retrieval
    # ----------------------------------------------

    if profile:
        prioritize(ranked, profile)

    if faculty_filter:

        selected = select_faculty_documents(

            ranked,

            repeat_question,

            top_k
        )

        if not selected:

            analysis["scope_status"] = (
                "No verified faculty passage"
            )

            return [], analysis

        analysis["scope_status"] = (
            "Faculty-aware retrieval enabled"
        )

        return selected, analysis


    # ----------------------------------------------
    # Step 12: Broad university policy questions
    # ----------------------------------------------

    if broad_question:

        selected = diversify_documents(

            ranked,

            limit=5
        )

        analysis["scope_status"] = (
            "Document diversity enabled"
        )

        return selected, analysis


    # ----------------------------------------------
    # Step 13: Standard enhanced retrieval
    # ----------------------------------------------

    analysis["scope_status"] = (
        "Limited to ontology-recommended documents"
        if sources else
        "Standard ontology-enhanced retrieval"
    )

    return ranked[:top_k], analysis


# ==================================================
# 11. INTERACTIVE TESTING
# ==================================================

if __name__ == "__main__":

    print("\n==========================================")

    print("       UNICARE ENHANCED RETRIEVER")

    print("       Faculty-Aware Retrieval")

    print("==========================================")

    print(f"\nStored chunks: {collection.count()}")

    print("Ontology integration enabled")

    print("Faculty filtering enabled")

    print("Type 'exit' to stop.\n")

    while True:

        question = input(
            "Student question: "
        ).strip()

        if question.lower() == "exit":

            print("Retriever stopped.")

            break

        if not question:

            continue

        try:

            print("\nAnalyzing student question...")

            documents, analysis = enhanced_retrieve(
                question
            )

            context = analysis.get(
                "academic_context", {}
            )

            print("\n===== ACADEMIC CONTEXT =====")

            print(
                "Faculty:",
                context.get("faculty")
            )

            print(
                "Intake:",
                context.get("intake")
            )

            print(
                "Student Category:",
                context.get("student_category")
            )

            print("\n===== ONTOLOGY ANALYSIS =====")

            print(
                "Detected Concepts:",
                analysis.get("detected_concepts")
            )

            print(
                "Related Concepts:",
                analysis.get("related_concepts")
            )

            print(
                "Recommended Documents:",
                analysis.get("recommended_documents")
            )

            print(
                "Search Terms:",
                analysis.get("search_terms")
            )

            print(
                "Retrieval Status:",
                analysis.get("scope_status")
            )

            print("\n===== RETRIEVED DOCUMENTS =====")

            print(
                "Total retrieved documents:",
                len(documents)
            )

            if not documents:

                print(
                    "\nNo applicable documents "
                    "were retrieved."
                )

                print(
                    "Additional student details "
                    "or applicable regulations "
                    "may be required."
                )

                print("\n" + "=" * 60 + "\n")

                continue

            for index, document in enumerate(
                documents, start=1
            ):

                print("\n" + "=" * 60)

                print("RESULT:", index)

                print(
                    "Chunk ID:",
                    document["chunk_id"]
                )

                print(
                    "Source:",
                    document["source"]
                )

                print(
                    "PDF Page:",
                    document["page"]
                )

                print(
                    "Document Scope:",
                    document.get("scope")
                )

                print(
                    "Relevance Score:",
                    round(document["score"], 4)
                )

                print(
                    "Matched Terms:",
                    document["matched_terms"]
                )

                print("\nContent:")

                print(document["text"])

                print("=" * 60)

            print()

        except Exception as error:

            print("\nError:", error)