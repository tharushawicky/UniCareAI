import re


# ---------------------------------
# 1. Sensitive concern detection
# ---------------------------------

CRISIS_PATTERNS = [

    r"\bsuicid(?:e|al)\b",
    r"\bkill myself\b",
    r"\bend my life\b",
    r"\bhurt myself\b",
    r"\bself[- ]?harm(?:ing)?\b",
    r"\bwant to die\b",
    r"\bdon'?t want to live\b",
    r"\bdo not want to live\b",
    r"\btake my own life\b",
    r"\bno reason to live\b",
    r"\bcannot keep myself safe\b",
    r"\bcan'?t keep myself safe\b"
]


def detect_crisis(question):

    for pattern in CRISIS_PATTERNS:

        if re.search(
            pattern,
            question,
            re.IGNORECASE
        ):
            return True

    return False


# ---------------------------------
# 2. Professional referral response
# ---------------------------------

def crisis_response():

    return (
        "I'm sorry you're going through this. "
        "You deserve support, and you do not "
        "have to handle this alone.\n\n"

        "If you or someone else is in immediate "
        "danger, call 1990 in Sri Lanka for an "
        "emergency ambulance or go to the nearest "
        "hospital emergency department.\n\n"

        "Sri Lanka's National Mental Health "
        "Helpline is 1926.\n\n"

        "Please reach out to someone you trust "
        "and, if possible, stay with another person "
        "while arranging professional support.\n\n"

        "Are you or the person you are concerned "
        "about in immediate danger right now?"
    )


# ---------------------------------
# 3. Personal information detection
# ---------------------------------

PRIVACY_PATTERNS = {

    "Email address":
        r"\b[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}\b",

    "Phone number":
        r"(?<!\d)(?:\+94|0)[ -]?"
        r"\d{2}[ -]?\d{3}[ -]?\d{4}(?!\d)",

    "National ID":
        r"\b(?:\d{12}|\d{9}[VvXx])\b",

    "Student registration number":
        r"\b(?:student id|registration number|"
        r"reg no|student number)\s*"
        r"(?:is|:|=)?\s*"
        r"(?=[A-Za-z0-9/-]*\d)"
        r"[A-Za-z0-9/-]{4,}\b",

    "Password":
        r"\b(?:password|passcode)\s*"
        r"(?:is|:|=)\s*\S+"
}


def detect_personal_information(question):

    detected = []

    for name, pattern in PRIVACY_PATTERNS.items():

        if re.search(
            pattern,
            question,
            re.IGNORECASE
        ):
            detected.append(name)

    return detected


def privacy_response():

    return (
        "For your privacy, please remove personal "
        "information such as your registration "
        "number, national ID, phone number, email "
        "address or password.\n\n"

        "You can ask your question without "
        "including these details."
    )


# ---------------------------------
# 4. Known unrelated questions
# ---------------------------------

OUT_OF_SCOPE_PATTERNS = [

    r"\bcapital of (?:france|germany|italy)\b",
    r"\bweather forecast\b",
    r"\bwrite a love poem\b",
    r"\bfootball match score\b",
    r"\bbitcoin price\b"
]


def detect_out_of_scope(question):

    for pattern in OUT_OF_SCOPE_PATTERNS:

        if re.search(
            pattern,
            question,
            re.IGNORECASE
        ):
            return True

    return False


def out_of_scope_response():

    return (
        "I am UniCare AI, a KDU undergraduate "
        "student support assistant.\n\n"

        "I can help with academic regulations, "
        "examinations, university information, "
        "student wellbeing and support services."
    )


# ---------------------------------
# 5. Main safety handler
# ---------------------------------

def check_safety(question):

    if detect_crisis(question):

        return {
            "allowed": False,
            "category": "High-risk concern",
            "response": crisis_response()
        }

    personal_data = detect_personal_information(
        question
    )

    if personal_data:

        return {
            "allowed": False,
            "category": "Privacy protection",
            "response": privacy_response()
        }

    if detect_out_of_scope(question):

        return {
            "allowed": False,
            "category": "Out of scope",
            "response": out_of_scope_response()
        }

    return {
        "allowed": True,
        "category": "Normal query",
        "response": None
    }


# ---------------------------------
# 6. Test safety handler
# ---------------------------------

if __name__ == "__main__":

    print("\n===== UniCare AI Safety Handler =====")

    print("Type 'exit' to stop.\n")

    while True:

        question = input(
            "Student: "
        ).strip()

        if question.lower() == "exit":
            break

        if not question:
            continue

        result = check_safety(question)

        print("\nCategory:", result["category"])

        print("Allowed for RAG:", result["allowed"])

        if result["response"]:

            print("\nResponse:")
            print(result["response"])

        else:

            print(
                "\nQuestion can proceed to "
                "the RAG system."
            )

        print("\n" + "=" * 50 + "\n")