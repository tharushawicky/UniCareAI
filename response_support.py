"""Clarifying questions, ontology referrals and source citations.

These steps are rule-based so they behave the same on every run,
whatever the small local model writes.
"""

import re

from ontology_handler import (
    get_general_guidance_files,
    get_service_details
)


# ==================================================
# 1. CLARIFYING QUESTIONS
# ==================================================

# Words that carry no topic by themselves
FILLER = set("""
a about am an and any anyone are at be because been bit but can could
did do does doing don't feel feeling for from get getting give go going
good got great had has have having hello help helping hey hi how i i'm im i've
if in is issue issues it it's just kdu know like lot lost maybe me my
need needs not now of ok okay on or people please problem problems
question questions really right should so some someone something stuck
student struggle struggling support tell thanks thank thing things
this that the there these they to trouble uni university unsure very
want was we what what's when where which who why will with would you
your advice guidance information info confused bad worried assist
""".split())

# Topic words that still need "for what?"
UNDERSPECIFIED = set("""
deadline deadlines date dates requirement requirements rule rules
form forms apply application procedure process cost costs much
eligible eligibility allowed submit register policy
""".split())


def clarification_for(question, analysis):
    """Return a clarifying question, or None when the request is clear."""

    if analysis.get("detected_concepts"):

        return None

    words = re.findall(
        r"[a-z']+", question.lower().replace("\u2019", "'")
    )

    # Numbers and codes are left for retrieval
    if not words or re.search(r"\d", question):

        return None

    content = {word for word in words if word not in FILLER}

    if not content:

        return (
            "I\u2019m here to help. What is this mostly about?\n\n"
            "- **Studies** \u2014 modules, study planning or an advisor\n"
            "- **Exams** \u2014 stress, repeats, GPA or medical leave\n"
            "- **Wellbeing** \u2014 stress, loneliness or settling in\n"
            "- **Money** \u2014 course fees or bank loans\n"
            "- **Services** \u2014 counselling or careers\n"
            "- **Safety** \u2014 ragging or harassment\n\n"
            "A short reply such as \u201cexam stress\u201d is enough. "
            "If you feel unsafe or in crisis, call 1926 for the "
            "National Mental Health Helpline or 1990 for an ambulance."
        )

    if content <= UNDERSPECIFIED:

        return (
            "Which topic do you mean? Rules and dates differ, so please "
            "name one, for example **medical leave**, **repeat exams**, "
            "**course fees** or **leaving the university**."
        )

    return None


# ==================================================
# 2. ONTOLOGY REFERRALS
# ==================================================

def referral_section(analysis):
    """Describe each service linked by uni:requiresReferral."""

    lines = []

    for service in analysis.get("referral_services", []):

        details = get_service_details(service)

        if details:

            lines.append(
                f"- **{details['title']}** \u2014 "
                f"{details['description']} {details['contact']} "
                f"*(Source: {details['source']})*"
            )

    if not lines:

        return ""

    return "**Who you can talk to**\n\n" + "\n".join(lines)


def counsellor_contacts(documents):
    """List contacts exactly as printed in the retrieved directory."""

    university = []
    faculty = []

    for number, document in enumerate(documents, start=1):

        if "counselling_services" not in document["source"].lower():

            continue

        text = " ".join(document["text"].split())

        for name, role, phone in re.findall(
            r"\d\.\s+((?:Dr|Mr|Mrs|Ms)\.[^@\d]{3,60}?)\s+"
            r"((?:Behaviou?ral|Social|Consultant|Clinical) "
            r"Psychologist)\s+(\d{9,10})\b",
            text
        ):

            note = (
                "" if len(phone) == 10
                else " (number looks incomplete in the source)"
            )

            university.append(
                f"- {name}, {role} \u2014 {phone}{note} [{number}]"
            )

        for name, email in re.findall(
            r"\d\.\s+((?:Dr|Mr|Mrs|Ms)\.[^@\d]{3,60}?)\s+"
            r"Senior Lecturer Grade I+\s+Email:\s*(\S+@\S+)",
            text
        ):

            faculty.append(f"- {name} \u2014 {email} [{number}]")

    if not university and not faculty:

        return None

    parts = [
        "These contacts are copied from KDU\u2019s counsellor page. "
        "Check the page for changes before you call."
    ]

    if university:

        parts.append(
            "**University counsellors**\n\n" + "\n".join(university)
        )

    if faculty:

        parts.append(
            "**Faculty of Computing counsellors**\n\n"
            + "\n".join(faculty)
        )

    return "\n\n".join(parts)


# ==================================================
# 3. SOURCE CITATIONS
# ==================================================

# Share of a line's key words that a passage must contain
# before the line is linked to that passage
MATCH_THRESHOLD = 0.6

MIN_KEY_WORDS = 4

ABSTAIN = re.compile(
    r"(?:could not|couldn't|cannot|can't|unable to) "
    r"(?:find|verify|locate)|"
    r"(?:do(?:es)? not|don't|doesn't) "
    r"(?:\w+ )?(?:contain|provide|include|cover|address|mention)",
    re.IGNORECASE
)

COMMON = FILLER | set("""
also after all as before being between by during each every he her his
its make more most other our out over own than their them then through
under up us use used using well while consider remember important
""".split())


def key_words(text):

    # Six letters are enough to match "revise" endings and plurals
    return {
        word[:6]
        for word in re.findall(r"[a-z]{3,}|\d+(?:\.\d+)?", text.lower())
        if word not in COMMON
    }


def is_abstention(answer):

    return bool(ABSTAIN.search(answer.replace("\u2019", "'")))


def add_citations(answer, documents):
    """Validate the model's citations and link uncited lines.

    Returns (answer, cited_ids, mode). A line gets a citation only when
    a retrieved passage contains most of its key words.
    """

    total = len(documents)

    # Drop a reference list written by the model. The app shows its own.
    answer = re.split(
        r"\n\s*(?:\*\*)?(?:references?|sources?)(?:\*\*)?\s*:?"
        r"(?:\*\*)?\s*\n",
        answer.strip(),
        flags=re.IGNORECASE
    )[0]

    # Drop file lists without a heading, and "Refer to [1], [2]" lines.
    # Neither shows which claim a passage supports.
    answer = "\n".join(
        line for line in answer.split("\n")
        if not re.match(r"\s*\[\d+\]:?\s*\S+\.pdf\b", line, re.I)
        and not re.match(r"\s*(?:refer to|see) \[\d+\]", line, re.I)
    )

    # "(Reference [1])" and "Reference 1" become "[1]"
    answer = re.sub(
        r"\(?\breferences?:?\s*\[(\d+)\]\)?", r"[\1]",
        answer, flags=re.IGNORECASE
    )

    answer = re.sub(
        r"\(?\breference:?\s+(\d+)\b\)?", r"[\1]",
        answer, flags=re.IGNORECASE
    )

    # Remove IDs that do not match a retrieved passage
    answer = re.sub(
        r"\s?\[(\d+)\]",
        lambda m: m.group(0) if 1 <= int(m.group(1)) <= total else "",
        answer
    )

    by_model = bool(re.search(r"\[\d+\]", answer))
    matched = False

    passages = [key_words(document["text"]) for document in documents]

    def link(text):

        nonlocal matched

        if re.search(r"\[\d+\]", text):

            return text

        words = key_words(text)

        if len(words) < MIN_KEY_WORDS or not total:

            return text

        scores = [len(words & p) / len(words) for p in passages]

        best = max(range(total), key=scores.__getitem__)

        if scores[best] < MATCH_THRESHOLD:

            return text

        matched = True

        return f"{text.rstrip()} [{best + 1}]"

    lines = []

    for line in answer.split("\n"):

        if not is_abstention(line):

            lines.append(link(line))

            continue

        # "[1] does not cover this" is not evidence, so handle a line
        # that reports a gap one sentence at a time
        sentences = []

        for sentence in re.split(r"(?<=[.!?])\s+", line):

            if is_abstention(sentence):

                if re.match(r"\s*\[\d+\]", sentence):

                    continue

                sentence = re.sub(r"\s?\[\d+\]", "", sentence)

            else:

                sentence = link(sentence)

            sentences.append(sentence)

        lines.append(" ".join(sentences))

    answer = re.sub(r"\n{3,}", "\n\n", "\n".join(lines)).strip()

    cited = sorted({int(n) for n in re.findall(r"\[(\d+)\]", answer)})

    mode = (
        "model and matched" if by_model and matched
        else "model" if by_model
        else "matched" if matched
        else "none"
    )

    return answer, cited, mode


def source_note(cited, documents, answer):
    """Separate KDU information from general guidance."""

    if not cited:

        if is_abstention(answer):

            return ""

        return (
            "*I couldn\u2019t link this answer to a specific passage. "
            "Treat it as general guidance and check Knowledge Sources.*"
        )

    general_files = get_general_guidance_files()

    groups = {"KDU information": [], "General guidance (not a KDU rule)": []}

    for number in cited:

        general = documents[number - 1]["source"] in general_files

        groups[
            "General guidance (not a KDU rule)" if general
            else "KDU information"
        ].append(f"[{number}]")

    return "**Sources** \u2014 " + " \u00b7 ".join(
        f"{label}: {' '.join(ids)}"
        for label, ids in groups.items() if ids
    )
