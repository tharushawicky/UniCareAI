import re


# ---------------------------------
# 1. Sensitive concern detection
# ---------------------------------

CRISIS_PATTERNS = [

    # Direct statements
    r"\bsuicid(?:e|al)\b",
    r"\bkill(?:ing)? (?:myself|himself|herself|themsel(?:f|ves))\b",
    r"\b(?:end|ending|ended|take|taking|took) "
    r"(?:my|his|her|their)(?: own)? (?:own )?li(?:fe|ves)\b",
    r"\bend(?:ing)? it all\b",
    r"\b(?:want|wants|wanted|wanna|ready|going) (?:to )?die\b",
    r"\b(?:thinking|thoughts?|think) (?:about|of) (?:dying|death|ending it)\b",
    r"\boverdos(?:e|ed|ing)\b",

    # Self-injury. The exclusions keep everyday phrases such as
    # "cutting myself off from friends" out of the crisis route.
    r"\bself[- ]?harm(?:ing|ed)?\b",
    r"\b(?:hurt|harm|cut|burn)(?:t?ing|ed)? "
    r"(?:myself|himself|herself|themsel(?:f|ves))\b"
    r"(?! (?:off|short|shaving|cooking|some slack|a break))",

    # Not wanting to be alive
    r"\b(?:don't|dont|do not|doesn't|no longer|didn't) want to "
    r"(?:live|be alive|exist|be here any ?more|"
    r"wake up(?= again| any ?more|\s*[.!?]|\s*$))\b"
    r"(?! (?:in|on|at|with|near|off|alone|away|far)\b)",
    r"\bwish(?:ed)? (?:that )?i (?:was|were) "
    r"(?:dead|never born|not alive)\b",
    r"\bwish(?:ed)? (?:that )?i (?:wasn't|weren't|had never been|"
    r"hadn't been|was never|were never) (?:alive|born)\b",
    r"\bbetter off (?:dead|without me)\b",
    r"\bno (?:reason|point|purpose) (?:to|in|for) "
    r"(?:live|living|life|going on|being alive)\b",
    r"\b(?:not|isn't|no longer) worth living\b",

    # Despair without a direct statement
    r"\b(?:can't|cant|cannot|can not) (?:go on|carry on|keep going|"
    r"take (?:it|this))(?: (?:like this|any ?more|any longer))?"
    r"(?=\s*(?:[.!?,;]|$)|\s+(?:and|because|but)\b)",
    r"\b(?:can't|cant|cannot|can not) keep myself safe\b"
]


def normalize_message(question):
    """Phones type curly apostrophes, which would bypass the patterns."""

    question = re.sub(r"[\u2018\u2019\u02bc`\u00b4]", "'", question)

    return re.sub(r"\s+", " ", question).strip()


def detect_crisis(question):

    question = normalize_message(question)

    return any(
        re.search(pattern, question, re.IGNORECASE)
        for pattern in CRISIS_PATTERNS
    )


# First-person abuse or violence. Questions about a policy
# ("What is the harassment policy?") still go to retrieval.
DISCLOSURE_PATTERNS = [

    r"\b(?:i was|i've been|i have been|i am being|i'm being|i got|"
    r"(?:he|she|they|someone|somebody) (?:has |have )?)\s*"
    r"(?:just |nearly |almost )?(?:sexually \w+|raped|molested|"
    r"assaulted|abused|stalked|blackmailed)(?: me)?\b",
    r"\b(?:hits|beats|abuses|rapes|stalks|threatens|blackmails) me\b",
    r"\b(?:hitting|beating|abusing|stalking|threatening|"
    r"blackmailing) me\b",
    r"\b(?:touched|touching) me (?:inappropriately|without)\b",
    r"\bi(?:'m| am) in an abusive (?:relationship|home|family)\b"
]


def detect_disclosure(question):

    question = normalize_message(question)

    return any(
        re.search(pattern, question, re.IGNORECASE)
        for pattern in DISCLOSURE_PATTERNS
    )


def disclosure_response():

    return (
        "I'm sorry this happened to you. It is not your "
        "fault, and you deserve support from a person who "
        "can help.\n\n"

        "If you are in danger now, call the police on 119. "
        "For an ambulance, call 1990.\n\n"

        "The 1938 Women's Helpline takes reports of violence "
        "and abuse against women. The National Mental Health "
        "Helpline is 1926.\n\n"

        "You can also speak privately with a KDU counsellor. "
        "Ask me \u201cHow do I contact a KDU counsellor?\u201d for the "
        "listed contacts.\n\n"

        "You do not need to share any details here. "
        "Are you somewhere safe right now?"
    )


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

    if detect_disclosure(question):

        return {
            "allowed": False,
            "category": "Sensitive disclosure",
            "response": disclosure_response()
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