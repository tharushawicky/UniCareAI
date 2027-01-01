from pathlib import Path
from rdflib import Graph, Namespace
import re


# Ontology configuration
ONTOLOGY_PATH = (
    Path(__file__).resolve().parent
    / "ontology"
    / "unicare.ttl"
)

UNI = Namespace("https://example.org/unicare#")


# Load ontology
graph = Graph()

graph.parse(
    str(ONTOLOGY_PATH),
    format="turtle"
)


# Convert URI into readable concept name
def get_name(uri):

    return str(uri).split("#")[-1]


# 1. Identify concepts using ontology keywords
def identify_concepts(question):

    query = """
    PREFIX uni: <https://example.org/unicare#>

    SELECT ?concept ?keyword
    WHERE {
        ?concept uni:hasKeyword ?keyword .
    }
    """

    results = graph.query(query)

    detected = set()

    for row in results:

        keyword = str(row.keyword).lower()

        pattern = (
            r"\b"
            + re.escape(keyword)
            + r"\b"
        )

        if re.search(
            pattern,
            question,
            re.IGNORECASE
        ):

            detected.add(
                get_name(row.concept)
            )

    return sorted(detected)


# 2. Find related concepts
def get_related_concepts(concept):

    query = """
    PREFIX uni: <https://example.org/unicare#>

    SELECT ?related
    WHERE {
        ?concept uni:relatedTo ?related .
    }
    """

    results = graph.query(
        query,
        initBindings={
            "concept": UNI[concept]
        }
    )

    return sorted({
        get_name(row.related)
        for row in results
    })


# 3. Retrieve search expansion terms
def get_search_terms(concept):

    query = """
    PREFIX uni: <https://example.org/unicare#>

    SELECT ?term
    WHERE {
        ?concept uni:hasSearchTerm ?term .
    }
    """

    results = graph.query(
        query,
        initBindings={
            "concept": UNI[concept]
        }
    )

    return sorted({
        str(row.term)
        for row in results
    })


# 4. Identify relevant source documents
def get_documents(concept):

    query = """
    PREFIX uni: <https://example.org/unicare#>

    SELECT DISTINCT ?filename
    WHERE {

        ?concept
            (uni:supportedBy|uni:recommendsResource)
            ?document .

        ?document uni:hasFileName ?filename .
    }
    """

    results = graph.query(
        query,
        initBindings={
            "concept": UNI[concept]
        }
    )

    return sorted({
        str(row.filename)
        for row in results
    })


# 5. Identify referral services
def get_referrals(concept):

    query = """
    PREFIX uni: <https://example.org/unicare#>

    SELECT ?service
    WHERE {
        ?concept uni:requiresReferral ?service .
    }
    """

    results = graph.query(
        query,
        initBindings={
            "concept": UNI[concept]
        }
    )

    return sorted({
        get_name(row.service)
        for row in results
    })


# Describe a referral service using its ontology properties
def get_service_details(service):

    query = """
    PREFIX uni: <https://example.org/unicare#>

    SELECT ?title ?description ?source ?contact
    WHERE {
        ?service uni:resourceTitle ?title ;
                 uni:description ?description ;
                 uni:source ?source ;
                 uni:contactGuidance ?contact .
    }
    """

    for row in graph.query(
        query, initBindings={"service": UNI[service]}
    ):

        return {
            "title": str(row.title),
            "description": str(row.description),
            "source": str(row.source),
            "contact": str(row.contact)
        }

    return None


# Follow rdfs:subClassOf upwards, so ExaminationStress is
# recognised as a WellbeingConcern through StressConcern
def get_concept_classes(concept):

    query = """
    PREFIX uni: <https://example.org/unicare#>
    PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>

    SELECT DISTINCT ?class
    WHERE { ?concept a/rdfs:subClassOf* ?class . }
    """

    return {
        get_name(row["class"])
        for row in graph.query(
            query, initBindings={"concept": UNI[concept]}
        )
    }


# Files holding general advice instead of KDU information
def get_general_guidance_files():

    query = """
    PREFIX uni: <https://example.org/unicare#>

    SELECT ?filename
    WHERE {
        ?document uni:guidanceType "general" ;
                  uni:hasFileName ?filename .
    }
    """

    return {str(row.filename) for row in graph.query(query)}


# 6. Combine ontology information
def analyze_query(question):

    concepts = identify_concepts(question)

    related_concepts = set()
    search_terms = set()
    documents = set()
    referrals = set()
    concern_classes = set()
    direct_documents = set()

    # Process directly detected concepts
    for concept in concepts:

        related_concepts.update(
            get_related_concepts(concept)
        )

        search_terms.update(
            get_search_terms(concept)
        )

        documents.update(
            get_documents(concept)
        )

        referrals.update(
            get_referrals(concept)
        )

        concern_classes.update(
            get_concept_classes(concept)
        )

    direct_documents.update(documents)

    # Remove already detected concepts
    related_concepts.difference_update(concepts)

    # Process one level of related concepts
    for related in related_concepts:

        search_terms.update(
            get_search_terms(related)
        )

        documents.update(
            get_documents(related)
        )

    # Expand original question
    expanded_query = " ".join(
        [question] + sorted(search_terms)
    )

    return {

        "original_query": question,

        "detected_concepts": concepts,

        "related_concepts":
            sorted(related_concepts),

        "search_terms":
            sorted(search_terms),

        "recommended_documents":
            sorted(documents),

        "direct_documents":
            sorted(direct_documents),

        "concern_classes":
            sorted(concern_classes),

        "referral_services":
            sorted(referrals),

        "expanded_query": expanded_query
    }


# 7. Interactive testing
if __name__ == "__main__":

    print("\n===== UniCare Ontology Handler =====")

    print(f"Loaded RDF triples: {len(graph)}")

    print("Type 'exit' to stop.\n")

    while True:

        question = input(
            "Enter student question: "
        ).strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        result = analyze_query(question)

        print("\n" + "=" * 60)

        print("\nOriginal Question:")
        print(result["original_query"])

        print("\nDetected Concepts:")
        print(result["detected_concepts"])

        print("\nRelated Concepts:")
        print(result["related_concepts"])

        print("\nSearch Terms:")
        print(result["search_terms"])

        print("\nRecommended Documents:")
        print(result["recommended_documents"])

        print("\nReferral Services:")
        print(result["referral_services"])

        print("\nExpanded Query:")
        print(result["expanded_query"])

        print("\n" + "=" * 60 + "\n")