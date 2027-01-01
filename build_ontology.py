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

    "FinancialConcern": "StudentConcern",
    "StudyConcern": "AcademicConcern",
    "EmotionalConcern": "WellbeingConcern",

    # A student asks about one or more concerns
    "Student": None,

    # Everything a concern can be directed to
    "SupportResource": None,
    "GuidanceDocument": "SupportResource",
    "SupportService": "SupportResource",
    "ReferralService": "SupportService"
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
        "ReferralService"
    ),

    "recommendsResource": (
        "StudentConcern",
        "SupportResource"
    ),

    "hasConcern": (
        "Student",
        "StudentConcern"
    ),

    # Reverse link from a resource to the concerns it covers
    "applicableConcern": (
        "SupportResource",
        "StudentConcern"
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

    "hasFileName": "GuidanceDocument",

    "resourceTitle": "SupportResource",

    "description": "SupportResource",

    "source": "SupportResource",

    "eligibility": "SupportResource",

    # "institutional" (KDU) or "general" (such as NHS advice)
    "guidanceType": "GuidanceDocument",

    "contactGuidance": "ReferralService"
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

    "UniversityCounsellingService": "ReferralService",

    "StudentSupportService": "ReferralService",

    "FacultyAdvisingService": "ReferralService",

    "FinancialDifficulty": "FinancialConcern",

    "AcademicDifficulty": "StudyConcern",

    "AcademicAdvising": "StudyConcern",

    "EmotionalDistress": "EmotionalConcern",

    "CareerPolicy": "GuidanceDocument",

    "DayScholarHandbook": "GuidanceDocument",

    "StudentServicesGuide": "GuidanceDocument",

    "CounsellorDirectory": "GuidanceDocument",

    # Fictional student, used only to illustrate hasConcern
    "ExampleStudent": "Student"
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
     "recommendsResource", "StressGuidance"),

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
     "UniversityCounsellingService"),

    ("StudentCounselling",
     "supportedBy", "StudentServicesGuide"),

    ("StudentCounselling",
     "recommendsResource", "CounsellorDirectory"),

    ("UniversityAdjustment",
     "recommendsResource", "StudentServicesGuide"),

    ("UniversityAdjustment",
     "requiresReferral", "UniversityCounsellingService"),

    ("EmotionalDistress",
     "recommendsResource", "StudentServicesGuide"),

    ("EmotionalDistress",
     "recommendsResource", "StressGuidance"),

    ("EmotionalDistress",
     "requiresReferral", "UniversityCounsellingService"),

    ("EmotionalDistress",
     "relatedTo", "StudentCounselling"),

    ("ExaminationStress",
     "requiresReferral", "UniversityCounsellingService"),

    ("TimeManagement",
     "recommendsResource", "StressGuidance"),

    ("AcademicDifficulty",
     "recommendsResource", "StressGuidance"),

    ("AcademicDifficulty",
     "relatedTo", "TimeManagement"),

    ("AcademicDifficulty",
     "requiresReferral", "FacultyAdvisingService"),

    ("AcademicAdvising",
     "supportedBy", "DayScholarHandbook"),

    ("AcademicAdvising",
     "requiresReferral", "FacultyAdvisingService"),

    ("FinancialDifficulty",
     "supportedBy", "DayScholarHandbook"),

    ("FinancialDifficulty",
     "requiresReferral", "FacultyAdvisingService"),

    ("CareerGuidance",
     "supportedBy", "CareerPolicy"),

    ("ExampleStudent",
     "hasConcern", "ExaminationStress"),

    ("ExampleStudent",
     "hasConcern", "RepeatExamination")
]


for subject, predicate, obj in relationships:

    g.add((
        UNI[subject],
        UNI[predicate],
        UNI[obj]
    ))

    # Store the reverse link so resources can be queried by concern
    if predicate in {
        "supportedBy", "recommendsResource", "requiresReferral"
    }:

        g.add((
            UNI[obj],
            UNI.applicableConcern,
            UNI[subject]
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
        "adjust to university",
        "adjusting to university",
        "adjust to campus",
        "settling in",
        "miss my family",
        "miss home",
        "making friends",
        "make friends",
        "new to university"
    ],

    "EmotionalDistress": [
        "lonely", "loneliness", "sad", "depressed",
        "depression", "anxious", "anxiety", "hopeless",
        "overwhelmed", "feeling down", "burnt out",
        "burned out", "burnout", "stressed", "mental health",
        "no friends", "panic attacks", "panic attack"
    ],

    "AcademicDifficulty": [
        "study help", "failing my modules",
        "failing my subjects", "falling behind",
        "academic difficulties", "academic difficulty",
        "struggling with my studies",
        "struggling with studies",
        "struggling with my modules",
        "study plan", "study planning", "study tips",
        "difficult to study", "can't concentrate",
        "cannot understand lectures"
    ],

    "AcademicAdvising": [
        "academic advisor", "academic adviser",
        "academic advising", "mentor", "mentoring",
        "course coordinator"
    ],

    "FinancialDifficulty": [
        "financial", "tuition fee", "tuition fees",
        "course fee", "course fees", "pay my fees",
        "can't afford", "cannot afford", "bank loan",
        "student loan", "scholarship", "scholarships",
        "bursary", "money problems"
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
    ],

    "StudentCounselling": [
        "trained counsellors",
        "schedule a consultation"
    ],

    "UniversityAdjustment": [
        "difficulties adjusting",
        "schedule a consultation"
    ],

    "EmotionalDistress": [
        "trained counsellors",
        "talk to someone you trust"
    ],

    "TimeManagement": [
        "revision schedule",
        "manageable chunks"
    ],

    "AcademicDifficulty": [
        "revision tips",
        "find a revision style"
    ],

    "AcademicAdvising": [
        "counseling mentoring",
        "course coordinator",
        "mentor and mentee"
    ],

    "FinancialDifficulty": [
        "bank loan facilities",
        "financial matters",
        "solution for their grievances",
        "failing to pay the course fee"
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
        "Policy-on-Prevention-of-Ragging-Bullying-Harassment-Discrimination.pdf",

    "CareerPolicy":
        "POLICY-ON-CAREER-GUIDENCE.pdf",

    "DayScholarHandbook":
        "Dayscholarhandbook09.08.2021.pdf",

    "StudentServicesGuide":
        "KDU_Student_Services.pdf",

    "CounsellorDirectory":
        "KDU_Counselling_Services.pdf"
}


for document, filename in documents.items():

    g.add((
        UNI[document],
        UNI.hasFileName,
        Literal(filename)
    ))


# Title, description, source, eligibility and guidance type.
# Eligibility is stated only as far as the source supports it.
KDU = "General Sir John Kotelawala Defence University"

CONFIRM = "KDU students. Confirm programme rules with your faculty."

resource_details = {

    "AcademicRegulations": (
        "KDU Degree Regulations 2024",
        "Rules for examinations, grades, GPA and degree classes.",
        KDU, CONFIRM, "institutional"),

    "MedicalLeavePolicy": (
        "By-Laws on Sickness and Medical Leave",
        "How to report sickness and submit medical certificates.",
        KDU, CONFIRM, "institutional"),

    "StressGuidance": (
        "Tips on preparing for exams",
        "Revision, exam-day and stress advice.",
        "NHS (United Kingdom)",
        "General advice for any student. Not a KDU rule.",
        "general"),

    "AcademicIntegrityPolicy": (
        "Policy on Academic Honesty and Integrity",
        "Defines academic misconduct and expected conduct.",
        KDU, CONFIRM, "institutional"),

    "RaggingPolicy": (
        "Policy on Prevention of Ragging, Bullying, "
        "Harassment and Discrimination",
        "Prohibited conduct, reporting and support for victims.",
        KDU, "KDU day scholars, officer cadets and staff.",
        "institutional"),

    "CareerPolicy": (
        "Policy on Career Guidance",
        "Career counselling, education and workshops.",
        KDU, "KDU students.", "institutional"),

    "DayScholarHandbook": (
        "Day Scholar Handbook (2021)",
        "Course fees, mentoring and rules for day scholars.",
        KDU, "KDU day scholars.", "institutional"),

    "StudentServicesGuide": (
        "KDU Student Services and Facilities",
        "Counselling, careers, medical and campus services.",
        "https://kdu.ac.lk/facilities-for-students/",
        "KDU students. Services vary by campus.",
        "institutional"),

    "CounsellorDirectory": (
        "KDU Counsellor Details",
        "University counsellors and Faculty of Computing "
        "counsellors.",
        "https://foc.kdu.ac.lk/counsellors-details/",
        "KDU students. The faculty counsellors listed are for "
        "the Faculty of Computing.",
        "institutional")
}


for name, details in resource_details.items():

    for prop, value in zip(
        ("resourceTitle", "description", "source",
         "eligibility", "guidanceType"),
        details
    ):

        g.add((UNI[name], UNI[prop], Literal(value)))


service_details = {

    "UniversityCounsellingService": (
        "University Counselling Service",
        "Trained counsellors support students with study, "
        "relationship or adjustment difficulties.",
        "https://kdu.ac.lk/facilities-for-students/",
        "KDU students.",
        "Ask me \u201cHow do I contact a KDU counsellor?\u201d "
        "for the listed contacts."),

    "StudentSupportService": (
        "KDU reporting channels",
        "Confidential reporting channels for ragging, bullying "
        "and harassment.",
        "Policy on Prevention of Ragging, Bullying, "
        "Harassment and Discrimination",
        "KDU day scholars, officer cadets and staff.",
        "The policy names your Troop or Squadron Commander, HOD, "
        "Dean and \u201cTalk to VC\u201d."),

    "FacultyAdvisingService": (
        "Course Coordinator, HOD or Dean",
        "Confidential consultation about a student's "
        "difficulties or grievances.",
        "Day Scholar Handbook (2021), paragraphs 89 to 91",
        "KDU day scholars.",
        "Start with your Course Coordinator or Squadron "
        "Commander, then your HOD or Dean.")
}


for name, details in service_details.items():

    for prop, value in zip(
        ("resourceTitle", "description", "source",
         "eligibility", "contactGuidance"),
        details
    ):

        g.add((UNI[name], UNI[prop], Literal(value)))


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