import re


# ==================================================
# 1. IDENTIFY GPA CALCULATION QUESTIONS
# ==================================================

def is_gpa_calculation_question(question):

    question = question.lower().strip()

    patterns = [

        r"how (?:is|do .*?)\s*(?:the |my )?"
        r"gpa\s*calculat",

        r"how to calculate (?:my |the )?gpa",

        r"how do i calculate (?:my )?gpa",

        r"what is the formula for gpa",

        r"gpa calculation formula",

        r"gpa formula",

        r"explain gpa calculation",

        r"how can i calculate (?:my )?gpa",

        r"how is grade point average calculated",

        r"calculate my gpa",

        r"how gpa is calculated"
    ]

    exclusions = [

        "repeat",
        "fail",
        "first class",
        "first-class",
        "classification",
        "resit",
        "re-sit",
        "retake"
    ]

    if any(word in question for word in exclusions):

        return False

    return any(
        re.search(pattern, question)
        for pattern in patterns
    )


# ==================================================
# 2. FIND GPA EVIDENCE
# ==================================================

def find_gpa_evidence(documents):

    for index, document in enumerate(
        documents, start=1
    ):

        text = document.get("text", "").lower()

        source = document.get("source", "").lower()

        text = re.sub(r"[-\s]+", " ", text)

        if (
            "credit weighted average" in text
            and "grade point" in text
            and "ngpa" in text
            and "kdu_degree_regulations" in source
        ):

            return index

    return None


# ==================================================
# 3. GENERATE GPA EXPLANATION
# ==================================================

def generate_gpa_explanation(reference):

    return f"""
GPA is calculated using the credit-weighted
average of grade point values.

**GPA Formula**

GPA = Sum(Grade Point × Credits) / Sum(Credits)

**Calculation Steps**

1. Multiply each GPA course unit's grade point
value by its number of credits.

2. Add all the weighted grade points.

3. Divide the result by the total credits
of the applicable GPA course units.

Non-GPA (NGPA) course units are excluded.

**Example Calculation**

| Module | Grade Point | Credits | Weighted Points |
|--------|-------------|---------|-----------------|
| Module A | 4.0 | 3 | 12 |
| Module B | 3.0 | 2 | 6 |

Total weighted points = 18

Total credits = 5

**GPA = 18 / 5 = 3.60**

This is an illustrative calculation.

Reference: [{reference}]
"""


# ==================================================
# 4. IDENTIFY STUDENT FACULTY
# ==================================================

def identify_faculty(question):

    question = question.lower().strip()

    # Remove unnecessary spaces
    question = re.sub(r"\s+", " ", question)

    faculty_keywords = {

        "Computing": [

            "faculty of computing",
            "computer engineering",
            "computer science",
            "software engineering",
            "information technology",
            "department of computer engineering",
            "foc"
        ],

        "Engineering": [

            "faculty of engineering",
            "civil engineering",
            "mechanical engineering",
            "electrical engineering",
            "electronic engineering",
            "aeronautical engineering",
            "biomedical engineering",
            "marine engineering",
            "foe"
        ],

        "Medicine": [

            "faculty of medicine",
            "mbbs"
        ],

        "Law": [

            "faculty of law",
            "llb"
        ],

        "Built Environment": [

            "built environment",
            "spatial sciences",
            "quantity surveying",
            "architecture"
        ],

        "Allied Health Sciences": [

            "allied health sciences",
            "physiotherapy",
            "nursing",
            "medical laboratory sciences"
        ],

        "Technology": [

            "faculty of technology"
        ],

        "Management": [

            "faculty of management",
            "management studies",
            "social sciences and humanities"
        ]
    }

    matches = set()

    # Check for faculty and degree keywords
    for faculty, keywords in faculty_keywords.items():

        for keyword in keywords:

            pattern = (
                r"\b"
                + re.escape(keyword)
                + r"\b"
            )

            if re.search(pattern, question):

                matches.add(faculty)

    # Return clearly identified faculty
    if len(matches) == 1:

        return next(iter(matches))

    # Multiple different faculties detected
    if len(matches) > 1:

        return None

    # Handle standalone faculty responses
    short_answers = {

        "engineering": "Engineering",

        "engineering faculty": "Engineering",

        "computing": "Computing",

        "computing faculty": "Computing",

        "medicine": "Medicine",

        "medicine faculty": "Medicine",

        "law": "Law",

        "law faculty": "Law",

        "technology": "Technology",

        "technology faculty": "Technology",

        "management": "Management",

        "management faculty": "Management",

        "foc": "Computing",

        "foe": "Engineering"
    }

    return short_answers.get(question)


# ==================================================
# 5. IDENTIFY STUDENT CATEGORY
# ==================================================

def identify_student_category(question):

    question = question.lower().strip()

    day_scholar = re.search(
        r"\bday[\s-]*scholars?\b",
        question
    )

    officer_cadet = re.search(
        r"\bofficer[\s-]*cadets?\b",
        question
    )

    if day_scholar and not officer_cadet:

        return "Day Scholar"

    if officer_cadet and not day_scholar:

        return "Officer Cadet"

    return None


# ==================================================
# 6. IDENTIFY INTAKE NUMBER
# ==================================================

def identify_intake(question):

    question = question.lower().strip()

    patterns = [

        r"\bintake\s*[-:]?\s*(\d{1,3})\b",

        r"\b(\d{1,3})(?:st|nd|rd|th)?"
        r"\s+intake\b",

        r"\bintake\s+number\s*"
        r"[:=]?\s*(\d{1,3})\b",

        r"\bintake\s+no\.?\s*"
        r"[:=]?\s*(\d{1,3})\b"
    ]

    for pattern in patterns:

        match = re.search(pattern, question)

        if match:

            return match.group(1)

    return None


# ==================================================
# 7. CHECK WHETHER CLARIFICATION IS REQUIRED
# ==================================================

def requires_academic_clarification(analysis):

    sensitive_concepts = {

        "RepeatExamination",

        "ExaminationFailure",

        "FirstClassEligibility",

        "DegreeClassification",

        "GradeRestriction"
    }

    detected = set(
        analysis.get("detected_concepts", [])
    )

    return bool(
        detected.intersection(sensitive_concepts)
    )


# ==================================================
# 8. GENERATE ACADEMIC CLARIFICATION RESPONSE
# ==================================================

def academic_clarification_response(
    faculty=None,
    intake=None,
    student_category=None
):

    missing_details = []

    if not faculty:

        missing_details.append(
            "- Faculty and degree programme"
        )

    if not intake:

        missing_details.append(
            "- Intake number"
        )

    if not student_category:

        missing_details.append(
            "- Student category "
            "(Day Scholar or Officer Cadet)"
        )

    details = "\n".join(missing_details)

    return f"""
Academic regulations may differ between faculties,
degree programmes and student intakes.

To provide more accurate guidance, please include
the following details in your question.

{details}

**Example**

I am a Computer Engineering Day Scholar,
Faculty of Computing, Intake 41.
What happens if I repeat an examination?

Please do not provide your registration number,
national ID or other personal identification details.
"""


# ==================================================
# 9. IDENTIFY KNOWN CONFLICTING REGULATIONS
# ==================================================

def detect_regulation_conflict(
    documents,
    faculty=None
):

    regulation_pages = set()

    for document in documents:

        source = document.get(
            "source", ""
        ).lower()

        page = document.get("page")

        if (
            "kdu_degree_regulations_2024" in source
            and page is not None
        ):

            try:

                regulation_pages.add(int(page))

            except (ValueError, TypeError):

                continue

    # Known conflict between different faculties
    if (
        59 in regulation_pages
        and 72 in regulation_pages
    ):

        return True

    # PDF page 59 contains Engineering regulations
    if (
        faculty is not None
        and faculty != "Engineering"
        and 59 in regulation_pages
    ):

        return True

    # PDF page 72 contains Built Environment rules
    if (
        faculty is not None
        and faculty != "Built Environment"
        and 72 in regulation_pages
    ):

        return True

    return False


# ==================================================
# 10. GENERATE REGULATION CONFLICT RESPONSE
# ==================================================

def regulation_conflict_response(
    faculty,
    intake=None,
    student_category=None
):

    return f"""
I could not verify the applicable examination
regulations for your academic programme.

**Identified student details**

- Faculty: {faculty}
- Intake: {intake}
- Student category: {student_category}

The retrieved passages include regulations
that may apply to other faculties.

To avoid providing incorrect information about
repeat examination attempts, maximum grades or
degree classification, please consult your
faculty examination division or the official
regulations applicable to your programme and intake.
"""


# ==================================================
# 11. EXTRACT STUDENT ACADEMIC CONTEXT
# ==================================================

def extract_academic_context(question):

    return {

        "faculty": identify_faculty(question),

        "intake": identify_intake(question),

        "student_category":
            identify_student_category(question)
    }


# ==================================================
# 12. MAIN ACADEMIC VALIDATION FUNCTION
# ==================================================


def policy_excerpt(documents, source, pattern, scope=None):
    """Only return a complete matching excerpt with its actual reference."""
    for n, doc in enumerate(documents, 1):
        if source not in doc["source"].lower() or (scope and doc.get("scope") != scope):
            continue
        text = " ".join(doc["text"].split())
        match = re.search(pattern, text, re.I)
        if match:
            return f"{match.group().strip()} [{n}]"
    return None


def academic_evidence(question, documents, analysis):
    profile = analysis.get("evidence_profile")
    q = question.lower()
    def rule(pattern, scope="general"):
        return policy_excerpt(documents, "degree_regulations", pattern, scope)

    if profile == "class" and re.search(r"\b(first|1st)[ -]class\b", q):
        items = [
            rule(r"For the award of a First Class,.{1,350}?entire Degree Programme\.(?: and iii\..{1,220}?Officer Cadets only\)\.)?"),
            rule(r"For the award of a Class \(.{1,520}?exceptional circumstances\."),
            rule(r"Notwithstanding such minimum prescribed period.{1,350}?award of a class\."),
        ]
        intro = ("I can’t confirm first-class eligibility after this repeat. "
                 "A rule about a final-semester supplementary exam alone cannot establish "
                 "how an ordinary repeat affects your class. Please confirm your exam type "
                 "and intake rules with your faculty.")
    elif profile == "repeat" and not re.search(
            r"\b(grades?|gpa|marks?|attempts?|times|fail\w*|maximum|limit|supplementary|eligible|eligibility)\b", q):
        faculty = rule(r"Repeat candidates.{1,430}?additional credit load.{1,100}?examination\.", "faculty")
        payment = rule(r"An Examination Fee as prescribed.{1,380}?last date of the current semester\.(?: Candidates who fail.{1,150}?repeat examination\.)?")
        if not faculty:
            return None
        items = ["**Faculty registration and credit load**\n\n" + faculty,
                 "**General payment rule**\n\n" + payment if payment else
                 "I couldn’t verify the fee or payment deadline from these passages."]
        intro = ("Check the registration date and payment deadline separately. "
                 "Confirm the dates for your intake with your faculty.")
    else:
        return None
    return "\n\n".join([intro] + [x for x in items if x])


def validate_academic_query(
    question,
    documents,
    analysis
):

    concepts = analysis.get(
        "detected_concepts", []
    )

    # ----------------------------------------------
    # GPA calculation validation
    # ----------------------------------------------

    if (
        "GPACalculation" in concepts
        and is_gpa_calculation_question(question)
        and not requires_academic_clarification(
            analysis
        )
    ):

        reference = find_gpa_evidence(documents)

        if reference is not None:

            return generate_gpa_explanation(
                reference
            )

        return (
            "I could not verify the GPA calculation "
            "formula from the retrieved regulations. "
            "Please consult your faculty handbook."
        )

    # ----------------------------------------------
    # Academic regulation validation
    # ----------------------------------------------

    if requires_academic_clarification(analysis):

        context = extract_academic_context(
            question
        )

        faculty = context["faculty"]

        intake = context["intake"]

        student_category = context[
            "student_category"
        ]

        # Request missing student context
        if (
            faculty is None
            or intake is None
            or student_category is None
        ):

            return academic_clarification_response(
                faculty=faculty,
                intake=intake,
                student_category=student_category
            )

        # Prevent known conflicting regulations
        if detect_regulation_conflict(
            documents,
            faculty
        ):

            return regulation_conflict_response(
                faculty=faculty,
                intake=intake,
                student_category=student_category
            )

        evidence = academic_evidence(question, documents, analysis)
        if evidence:
            analysis["answer_mode"] = "academic excerpts"
            return evidence

    # Continue normal RAG generation
    return None


# ==================================================
# 13. STANDALONE TESTING
# ==================================================

if __name__ == "__main__":

    print("\n====================================")

    print("    UniCare Academic Validator")

    print("====================================")

    print("\nType 'exit' to stop.\n")

    while True:

        question = input(
            "Enter student question: "
        ).strip()

        if question.lower() == "exit":

            print("Academic validator stopped.")

            break

        if not question:

            continue

        context = extract_academic_context(
            question
        )

        gpa_question = (
            is_gpa_calculation_question(question)
        )

        print("\n----- Analysis Results -----")

        print(
            "Faculty:",
            context["faculty"]
        )

        print(
            "Intake:",
            context["intake"]
        )

        print(
            "Student Category:",
            context["student_category"]
        )

        print(
            "GPA Calculation Question:",
            gpa_question
        )

        print("\n" + "=" * 50 + "\n")