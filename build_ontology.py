from pathlib import Path

from rdflib import (
    Graph,
    Namespace,
    Literal,
    RDF,
    RDFS,
    OWL,
    XSD
)


# Create ontology graph
g = Graph()

# Project namespace
UNI = Namespace("https://example.org/unicare#")

g.bind("uni", UNI)
g.bind("owl", OWL)
g.bind("rdfs", RDFS)

# Define ontology
g.add((UNI.UniCareOntology, RDF.type, OWL.Ontology))

g.add((
    UNI.UniCareOntology,
    RDFS.label,
    Literal("UniCare Student Support Ontology")
))


# ---------------------------------
# 1. CREATE CLASSES
# ---------------------------------

classes = {

    "StudentConcern": None,

    "AcademicConcern": "StudentConcern",
    "WellbeingConcern": "StudentConcern",
    "UniversityConcern": "StudentConcern",
    "SupportConcern": "StudentConcern",

    "ExaminationConcern": "AcademicConcern",
    "GradingConcern": "AcademicConcern",
    "DegreeConcern": "AcademicConcern",

    "StressConcern": "WellbeingConcern",
    "AdjustmentConcern": "WellbeingConcern",

    "AdmissionConcern": "UniversityConcern",
    "PolicyConcern": "UniversityConcern",

    "CounsellingConcern": "SupportConcern",
    "SafetyConcern": "SupportConcern",

    "GuidanceDocument": None,
    "SupportService": None
}


for class_name, parent in classes.items():

    g.add((
        UNI[class_name],
        RDF.type,
        OWL.Class
    ))

    if parent:

        g.add((
            UNI[class_name],
            RDFS.subClassOf,
            UNI[parent]
        ))


# ---------------------------------
# 2. CREATE OBJECT PROPERTIES
# ---------------------------------

object_properties = {

    "relatedTo": (
        "StudentConcern",
        "StudentConcern"
    ),

    "supportedBy": (
        "StudentConcern",
        "GuidanceDocument"
    ),

    "requiresReferral": (
        "StudentConcern",
        "SupportService"
    ),

    "hasResource": (
        "StudentConcern",
        "GuidanceDocument"
    )
}


for name, (domain, range_) in object_properties.items():

    prop = UNI[name]

    g.add((prop, RDF.type, OWL.ObjectProperty))

    g.add((prop, RDFS.domain, UNI[domain]))

    g.add((prop, RDFS.range, UNI[range_]))


# ---------------------------------
# 3. CREATE DATA PROPERTIES
# ---------------------------------

data_properties = {

    "hasKeyword": "StudentConcern",

    "hasSearchTerm": "StudentConcern",

    "hasFileName": "GuidanceDocument"
}


for name, domain in data_properties.items():

    prop = UNI[name]

    g.add((prop, RDF.type, OWL.DatatypeProperty))

    g.add((prop, RDFS.domain, UNI[domain]))

    g.add((prop, RDFS.range, XSD.string))


# ---------------------------------
# 4. CREATE INDIVIDUALS
# ---------------------------------

individuals = {

    "GPACalculation": "GradingConcern",

    "GradeRestriction": "GradingConcern",

    "RepeatExamination": "ExaminationConcern",

    "ExaminationFailure": "ExaminationConcern",

    "MedicalLeave": "ExaminationConcern",

    "DegreeClassification": "DegreeConcern",

    "FirstClassEligibility": "DegreeConcern",

    "ExaminationStress": "StressConcern",

    "TimeManagement": "StressConcern",

    "UniversityAdjustment": "AdjustmentConcern",

    "AdmissionRequirements": "AdmissionConcern",

    "UniversityExit": "PolicyConcern",

    "AcademicMisconduct": "PolicyConcern",

    "StudentCounselling": "CounsellingConcern",

    "CareerGuidance": "CounsellingConcern",

    "Ragging": "SafetyConcern",

    "Harassment": "SafetyConcern",

    "AcademicRegulations": "GuidanceDocument",

    "UniversityPolicies": "PolicyConcern",

    "MedicalLeavePolicy": "GuidanceDocument",

    "StressGuidance": "GuidanceDocument",

    "AcademicIntegrityPolicy": "GuidanceDocument",

    "RaggingPolicy": "GuidanceDocument",

    "UniversityCounsellingService": "SupportService",

    "StudentSupportService": "SupportService"
}


for name, class_name in individuals.items():

    g.add((
        UNI[name],
        RDF.type,
        OWL.NamedIndividual
    ))

    g.add((
        UNI[name],
        RDF.type,
        UNI[class_name]
    ))

    g.add((
        UNI[name],
        RDFS.label,
        Literal(name)
    ))


# ---------------------------------
# 5. CREATE RELATIONSHIPS
# ---------------------------------

relationships = [

    ("RepeatExamination",
     "relatedTo", "GPACalculation"),

    ("RepeatExamination",
     "relatedTo", "GradeRestriction"),

    ("RepeatExamination",
     "relatedTo", "DegreeClassification"),

    ("ExaminationFailure",
     "relatedTo", "RepeatExamination"),

    ("GPACalculation",
     "relatedTo", "DegreeClassification"),

    ("FirstClassEligibility",
     "relatedTo", "DegreeClassification"),

    ("FirstClassEligibility",
     "relatedTo", "GPACalculation"),

    ("GPACalculation",
     "supportedBy", "AcademicRegulations"),

    ("RepeatExamination",
     "supportedBy", "AcademicRegulations"),

    ("DegreeClassification",
     "supportedBy", "AcademicRegulations"),

    ("MedicalLeave",
     "supportedBy", "MedicalLeavePolicy"),

    ("ExaminationStress",
     "relatedTo", "TimeManagement"),

    ("ExaminationStress",
     "hasResource", "StressGuidance"),

    ("UniversityAdjustment",
     "relatedTo", "StudentCounselling"),

    ("AcademicMisconduct",
     "supportedBy", "AcademicIntegrityPolicy"),

    ("UniversityPolicies",
     "relatedTo", "AcademicMisconduct"),

    ("UniversityPolicies",
     "relatedTo", "MedicalLeave"),

    ("UniversityPolicies",
     "relatedTo", "Ragging"),

    ("UniversityPolicies",
     "relatedTo", "UniversityExit"),

    ("UniversityPolicies",
     "relatedTo", "RepeatExamination"),

    ("Ragging",
     "supportedBy", "RaggingPolicy"),

    ("Ragging",
     "requiresReferral", "StudentSupportService"),

    ("Harassment",
     "requiresReferral", "StudentSupportService"),

    ("StudentCounselling",
     "requiresReferral",
     "UniversityCounsellingService")
]


for subject, predicate, obj in relationships:

    g.add((
        UNI[subject],
        UNI[predicate],
        UNI[obj]
    ))


# ---------------------------------
# 6. ADD KEYWORDS
# ---------------------------------

keywords = {

    "GPACalculation": [
        "gpa", "cgpa", "sgpa", "fgpa",
        "grade point average"
    ],

    "RepeatExamination": [
    "repeat",
    "repeating",
    "resit",
    "re-sit",
    "repeat examination",
    "repeat exam",
    "repeat module",
    "repeat subject",
    "repeat a subject",
    "retake",
    "retake exam",
    "second attempt",
    "repeat attempt"
    ],

    "ExaminationFailure": [
        "fail an examination",
        "fail a subject",
        "failed a module",
        "exam failure"
    ],

    "GradeRestriction": [
        "grade restriction",
        "maximum grade"
    ],

    "DegreeClassification": [
        "degree classification",
        "degree class",
        "second class"
    ],

    "FirstClassEligibility": [
    "first class",
    "first-class",
    "1st class",
    "first class honours",
    "first class degree",
    "get a first",
    "first class eligibility"
    ],

    "MedicalLeave": [
        "medical leave",
        "medical certificate",
        "sick leave"
    ],

    "ExaminationStress": [
    "exam stress",
    "examination stress",
    "exam anxiety",
    "stressed about exams",
    "stress about exam",
    "stress about exams",
    "exam pressure",
    "exam fear",
    "afraid of exams",
    "scared of exams",
    "worried about exams",
    "exam tension",
    "stressed about exam",
    "overwhelmed by exams",
    "nervous about exams"
    ],

    "TimeManagement": [
        "time management",
        "study timetable",
        "study schedule"
    ],

    "UniversityAdjustment": [
        "homesick",
        "university adjustment",
        "adjust to university"
    ],

    "AdmissionRequirements": [
        "admission",
        "entry requirements"
    ],

    "UniversityExit": [
        "leave university",
        "withdraw",
        "exit policy"
    ],

    "AcademicMisconduct": [
        "academic misconduct",
        "plagiarism",
        "cheating"
    ],

    "StudentCounselling": [
        "counselling",
        "counseling",
        "counsellor"
    ],

    "UniversityPolicies": [
    "university policies",
    "university rules",
    "university regulations",
    "student rules",
    "campus rules",
    "student policies",
    "important policies",
    "policies of kdu",
    "kdu policies",
    "kdu rules"
    ],

    "CareerGuidance": [
        "career guidance",
        "career advice"
    ],

    "Ragging": [
        "ragging", "bullying"
    ],

    "Harassment": [
        "harassment", "intimidation"
    ]
}


for concept, words in keywords.items():

    for word in words:

        g.add((
            UNI[concept],
            UNI.hasKeyword,
            Literal(word)
        ))


# ---------------------------------
# 7. ADD SEARCH EXPANSION TERMS
# ---------------------------------

search_terms = {

    "GPACalculation": [
        "grade point average calculation",
        "grade point value",
        "credit weighted average",
        "semester grade point average"
    ],

    "RepeatExamination": [
        "repeat examination regulations",
        "re-sitting course units",
        "maximum possible grade"
    ],

    "GradeRestriction": [
        "maximum grade",
        "grade limitations"
    ],

    "UniversityPolicies": [
    "academic integrity",
    "student conduct",
    "examination regulations",
    "medical leave",
    "prevention of ragging",
    "university exit policy",
    "student disciplinary regulations"
    ],

    "DegreeClassification": [
        "award of classes",
        "degree classification requirements"
    ],

    "FirstClassEligibility": [
        "award of a first class",
        "final grade point average"
    ],

    "MedicalLeave": [
        "medical certificate",
        "absence due to illness"
    ],

    "ExaminationStress": [
        "exam preparation",
        "revision strategies",
        "stress management"
    ]
}


for concept, terms in search_terms.items():

    for term in terms:

        g.add((
            UNI[concept],
            UNI.hasSearchTerm,
            Literal(term)
        ))


# ---------------------------------
# 8. LINK DOCUMENT FILENAMES
# ---------------------------------

documents = {

    "AcademicRegulations":
        "KDU_Degree_Regulations_2024.pdf.pdf",

    "MedicalLeavePolicy":
        "By_Laws-SicknessandMedical_Leave.pdf",

    "StressGuidance":
        "Exam_Stress_Guidance_NHS.pdf",

    "AcademicIntegrityPolicy":
        "POLICY-ON-ACADEMIC-HONESTRY-INTEGRITY.pdf",

    "RaggingPolicy":
        "Policy-on-Prevention-of-Ragging-Bullying-Harassment-Discrimination.pdf"
}


for document, filename in documents.items():

    g.add((
        UNI[document],
        UNI.hasFileName,
        Literal(filename)
    ))


# ---------------------------------
# 9. SAVE ONTOLOGY
# ---------------------------------

output_dir = Path(__file__).resolve().parent / "ontology"

output_dir.mkdir(exist_ok=True)

g.serialize(
    destination=str(output_dir / "unicare.ttl"),
    format="turtle"
)

g.serialize(
    destination=str(output_dir / "unicare.owl"),
    format="xml"
)


# ---------------------------------
# 10. DISPLAY SUMMARY
# ---------------------------------

print("\n===== UniCare AI Ontology =====")

print("Classes:", len(classes))

print("Object properties:", len(object_properties))

print("Data properties:", len(data_properties))

print("Individuals:", len(individuals))

print("Relationships:", len(relationships))

print("Total RDF triples:", len(g))

print("\nOntology saved successfully!")

print("ontology/unicare.ttl")

print("ontology/unicare.owl")