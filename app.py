"""UniCare AI — Streamlit frontend for KDU undergraduate student support.

Preserves the existing local ontology-enhanced RAG backend without modification.
Only frontend presentation, session-scoped state, and UI utilities live here.
"""

import base64
from html import escape
from io import BytesIO
from pathlib import Path
import re
import uuid

import streamlit as st

from enhanced_rag import generate_enhanced_answer
from safety import check_safety
from academic_validator import extract_academic_context, requires_academic_clarification
from ontology_handler import analyze_query


def academic_turn(question, previous):
    """Return a result and the next session state. Caller screens raw input first."""
    previous = previous or {}
    pending = previous.get("pending")
    profile = dict(previous.get("profile", {}))
    text = question.strip().rstrip(".,! ")
    if text.casefold() in {"cancel", "forget details", "reset details"}:
        return {"answer": "Academic details cleared. What would you like to ask?",
                "analysis": {}, "documents": []}, {}

    details = extract_academic_context(text)
    if pending and re.fullmatch(r"[1-9][0-9]?", text):
        details["intake"] = text
    info = analyze_query(question)
    scoped = requires_academic_clarification(info) or bool(
        re.search(r"\b(repeat(?:ing|s|ed)?|re[- ]?sit(?:ting)?|retake)\b", question, re.I)
    )
    # Only short detail replies continue an unfinished question.
    resume = (pending and any(details.values()) and not scoped
              and not info.get("detected_concepts") and "?" not in question
              and len(text.split()) <= 24)
    if not resume and not scoped:
        return generate_enhanced_answer(question), {"profile": profile}

    if details["faculty"] and details["faculty"] != profile.get("faculty") and profile.get("faculty"):
        profile.clear()
    profile.update({k: v for k, v in details.items() if v})
    base = pending if resume else question
    if not resume and previous.get("pending"):
        # A new policy question supersedes the incomplete one.
        profile = {k: v for k, v in details.items() if v}

    parts = []
    for key, prefix in (("faculty", "Faculty of "), ("intake", "Intake "),
                        ("student_category", "")):
        if profile.get(key):
            parts.append(prefix + profile[key])
    query = base + ("\nAcademic context: " + ", ".join(parts) if parts else "")
    result = generate_enhanced_answer(query)
    analysis = result.get("analysis") or {}
    if analysis.get("safety_category"):
        return result, {}
    state = {"profile": profile}
    if analysis.get("scope_status") == "Missing academic details":
        state["pending"] = base
        labels = {"faculty": "faculty or degree programme", "intake": "intake number",
                  "student_category": "student category (Day Scholar or Officer Cadet)"}
        missing = [label for key, label in labels.items() if not profile.get(key)]
        if missing:
            result["answer"] = ("Please reply with your " + ", ".join(missing)
                                + ". You can send one detail at a time. "
                                "Leave out your name and registration number. "
                                "Type **cancel** to start over.")
    return result, state





# ---------------------------------------------------------------------------
# Page configuration (must be called before any other Streamlit command)
# ---------------------------------------------------------------------------

APP_DIR = Path(__file__).resolve().parent
LOGO_PATH = APP_DIR / "assets" / "kdu_logo.png"

st.set_page_config(
    page_title="UniCare AI — KDU Student Support",
    page_icon=str(LOGO_PATH) if LOGO_PATH.exists() else ":material/school:",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Load local stylesheet without external dependencies
CSS_PATH = APP_DIR / "styles.css"
if CSS_PATH.exists():
    st.html(CSS_PATH)


# ---------------------------------------------------------------------------
# Static UI constants & local SVG emblems
# ---------------------------------------------------------------------------

NAV_ITEMS = [
    {"id": "chat", "label": "Chat Assistant", "icon": ":material/chat:"},
    {"id": "gpa", "label": "GPA Calculator", "icon": ":material/calculate:"},
    {"id": "about", "label": "About UniCare", "icon": ":material/info:"},
]

SUPPORT_AREAS = [
    "Academic Guidance",
    "Examination Regulations",
    "Student Wellbeing",
    "Career Guidance",
    "University Policies",
    "Counselling Support",
]

SUGGESTION_CARDS = [
    {
        "id": "gpa",
        "title": "Academic Guidance",
        "subtitle": "Understand GPA and grading regulations.",
        "question": "How is GPA calculated at KDU?",
        "icon": ":material/calculate:",
    },
    {
        "id": "exam",
        "title": "Examination Support",
        "subtitle": "Explore repeat examinations and policies.",
        "question": "What happens if I repeat an examination?",
        "icon": ":material/menu_book:",
    },
    {
        "id": "wellbeing",
        "title": "Student Wellbeing",
        "subtitle": "Find support for examination stress.",
        "question": "How can I manage examination stress?",
        "icon": ":material/spa:",
    },
    {
        "id": "career",
        "title": "Career Guidance",
        "subtitle": "Discover career development services.",
        "question": "What career guidance services are available?",
        "icon": ":material/work:",
    },
]

PIPELINE_STEPS = [
    ("1", "Student Question", "Undergraduate query"),
    ("2", "Safety Handler", "Crisis & privacy checks"),
    ("3", "Ontology Analysis", "RDFLib & SPARQL"),
    ("4", "Document Retrieval", "Hybrid semantic search"),
    ("5", "Local LLM", "Ollama · Llama 3.2 3B"),
    ("6", "Evidence Response", "Cited passage guidance"),
]

TECH_STACK = [
    ("Runtime", "Python 3.12", "Local application execution environment."),
    ("Frontend", "Streamlit", "Interactive conversational web interface."),
    ("AI Platform", "Ollama", "Runs language and embedding models locally."),
    ("Language Model", "Llama 3.2 3B", "Generates concise, evidence-based answers."),
    ("Embeddings", "Nomic Embed Text", "Encodes queries and document passages."),
    ("Vector Store", "ChromaDB", "Stores and retrieves indexed PDF chunks."),
    ("Ontology", "OWL & RDFLib", "Models student concerns and document links."),
    ("Semantic Queries", "SPARQL", "Expands concepts and identifies referrals."),
]

# Original geometric academic crest SVG (sidebar header)
SIDEBAR_LOGO_SVG = """
<svg width="24" height="24" viewBox="0 0 24 24" fill="none"
     xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <path d="M12 3L3 7.5L12 12L21 7.5L12 3Z"
        stroke="#FFFFFF" stroke-width="1.8" stroke-linejoin="round"/>
  <path d="M6.5 9.8V14.8C6.5 16.5 9 18 12 18C15 18 17.5 16.5 17.5 14.8V9.8"
        stroke="#FFFFFF" stroke-width="1.8" stroke-linecap="round"/>
  <circle cx="19" cy="14" r="2" fill="#99F6E4"/>
  <path d="M19 8.5V12" stroke="#99F6E4" stroke-width="1.6" stroke-linecap="round"/>
</svg>
""".strip()

# Original academic assistant emblem SVG (welcome state)
WELCOME_ICON_SVG = """
<svg width="34" height="34" viewBox="0 0 36 36" fill="none"
     xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <path d="M18 4L6 9.5V17.5C6 25.1 11.1 31.1 18 33C24.9 31.1 30 25.1 30 17.5V9.5L18 4Z"
        fill="#E6F7F5" stroke="#0D9488" stroke-width="2" stroke-linejoin="round"/>
  <path d="M18 11.5L10.5 15.2L18 18.8L25.5 15.2L18 11.5Z"
        fill="#0F172A"/>
  <path d="M13 17V21.5C13 23.1 15.2 24.4 18 24.4C20.8 24.4 23 23.1 23 21.5V17"
        stroke="#0F172A" stroke-width="1.9" stroke-linecap="round"/>
  <circle cx="25.5" cy="21" r="1.7" fill="#0D9488"/>
</svg>
""".strip()

@st.cache_data(show_spinner=False)
def load_logo_data_uri(path_str: str) -> str | None:
    """Return a base64 data URI for the local KDU crest logo (trimmed if Pillow is available)."""
    logo_file = Path(path_str)
    if not logo_file.exists():
        return None
    try:
        from PIL import Image

        with Image.open(logo_file) as img:
            rgba = img.convert("RGBA")
            bbox = rgba.getbbox()
            if bbox:
                rgba = rgba.crop(bbox)
            rgba.thumbnail((256, 256))
            buf = BytesIO()
            rgba.save(buf, format="PNG", optimize=True)
            encoded = base64.b64encode(buf.getvalue()).decode("ascii")
    except Exception:
        encoded = base64.b64encode(logo_file.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def get_logo_markup(css_class: str, fallback_svg: str) -> str:
    """Build <img> markup for the KDU logo, falling back to inline SVG if missing."""
    data_uri = load_logo_data_uri(str(LOGO_PATH))
    if data_uri:
        return (
            f'<img src="{data_uri}" alt="KDU Logo" class="{css_class}" />'
        )
    return fallback_svg


# Sweeping layered ribbon arcs inspired by the KDU KJMS booklet cover
BOOKLET_ARCS_SVG = """
<svg viewBox="0 0 420 260" preserveAspectRatio="xMaxYMid slice"
     xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <path d="M250 -20 C165 65, 145 170, 210 290 L440 290 L440 -20 Z" fill="#E77600"/>
  <path d="M292 -20 C215 72, 198 180, 260 290 L440 290 L440 -20 Z" fill="#1E73B6"/>
  <path d="M342 35 C270 112, 262 206, 316 290 L440 290 L440 35 Z" fill="#5C8BBD"/>
  <path d="M388 122 C336 175, 336 236, 372 290 L440 290 L440 122 Z" fill="#7A9FCC"/>
  <circle cx="148" cy="54" r="34" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="1.6"/>
  <circle cx="152" cy="54" r="24" fill="none" stroke="rgba(255,255,255,0.16)" stroke-width="1.2"/>
</svg>
""".strip()

# Compact booklet arc strip for inner page headers
HEADER_ARCS_SVG = """
<svg viewBox="0 0 320 140" preserveAspectRatio="xMaxYMid slice"
     xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <path d="M180 -10 C120 40, 112 100, 152 155 L340 155 L340 -10 Z" fill="#E77600"/>
  <path d="M214 -10 C160 44, 152 104, 192 155 L340 155 L340 -10 Z" fill="#1E73B6"/>
  <path d="M258 20 C212 68, 208 116, 242 155 L340 155 L340 20 Z" fill="#5C8BBD"/>
  <path d="M294 68 C264 98, 264 132, 286 155 L340 155 L340 68 Z" fill="#7A9FCC"/>
</svg>
""".strip()

# Compact decorative ribbon at the bottom of the sidebar
SIDEBAR_RIBBON_SVG = """
<svg viewBox="0 0 280 28" preserveAspectRatio="none"
     xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
  <rect x="0" y="0" width="280" height="28" fill="#00004D"/>
  <path d="M60 28 Q130 -6 210 28 Z" fill="#E77600"/>
  <path d="M110 28 Q185 -4 280 28 Z" fill="#1E73B6"/>
  <path d="M175 28 Q230 2 280 28 Z" fill="#5C8BBD"/>
  <path d="M225 28 Q256 12 280 28 Z" fill="#7A9FCC"/>
</svg>
""".strip()

# Acronyms kept uppercase when humanizing CamelCase ontology terms
KNOWN_ACRONYMS = {
    "GPA", "NGPA", "KDU", "NHS", "OWL", "RAG", "LLM", "PDF", "ID", "NIC",
    "FAQ", "QA", "IT", "AI", "ICT", "UG", "PG",
}


# ---------------------------------------------------------------------------
# Pure display & calculation helpers
# ---------------------------------------------------------------------------

def safe_text(value) -> str:
    """Safely convert any value to HTML-escaped string."""
    return escape("" if value is None else str(value))


def clean_display_filename(filename: str) -> str:
    """Remove duplicated .pdf extensions for display without altering source data."""
    if not filename:
        return "University Document"
    cleaned = str(filename).strip()
    cleaned = re.sub(r"(\.pdf)+$", ".pdf", cleaned, flags=re.IGNORECASE)
    return cleaned


def format_concept_name(name: str) -> str:
    """Convert CamelCase/snake_case ontology identifiers into readable labels."""
    if not name:
        return ""
    raw = str(name).strip().replace("_", " ").replace("-", " ")
    # Split acronym-to-word and lower-to-upper boundaries
    spaced = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", raw)
    spaced = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", spaced)
    words = []
    for token in spaced.split():
        upper = token.upper()
        if upper in KNOWN_ACRONYMS:
            words.append(upper)
        else:
            words.append(token)
    return " ".join(words)


def format_answer_citations(answer: str, doc_count: int) -> str:
    """Highlight inline citation markers [1]..[n] matching retrieved documents.

    Leaves markdown links, code blocks, and out-of-range brackets untouched.
    """
    if not answer or doc_count <= 0:
        return answer

    def replace_segment(segment: str) -> str:
        def _repl(match: re.Match) -> str:
            number = int(match.group(1))
            if 1 <= number <= doc_count:
                return f":primary-badge[{number}]"
            return match.group(0)

        return re.sub(r"(?<!\])\[(\d+)\](?!\()", _repl, segment)

    # Split around fenced/inline code so code snippets are never modified
    parts = re.split(r"(```[\s\S]*?```|`[^`\n]+`)", answer)
    for idx in range(0, len(parts), 2):
        parts[idx] = replace_segment(parts[idx])
    return "".join(parts)


def make_default_gpa_rows() -> list[dict]:
    """Create the initial five module rows for the GPA calculator."""
    return [
        {"row_id": i, "name": f"Module {i}", "credits": 3.0, "grade": 0.0}
        for i in range(1, 6)
    ]


def build_gpa_signature(rows: list[dict]) -> tuple:
    """Build a comparable tuple of current module inputs to detect changes."""
    return tuple(
        (
            row["row_id"],
            str(st.session_state.get(f"gpa_name_{row['row_id']}", row["name"])),
            float(st.session_state.get(f"gpa_credits_{row['row_id']}", row["credits"])),
            float(st.session_state.get(f"gpa_grade_{row['row_id']}", row["grade"])),
        )
        for row in rows
    )


def compute_gpa(rows: list[dict]) -> tuple[float, float, float | None, list[str]]:
    """Validate module inputs and compute credit-weighted GPA."""
    errors: list[str] = []
    total_credits = 0.0
    total_points = 0.0

    for idx, row in enumerate(rows, start=1):
        rid = row["row_id"]
        label = str(st.session_state.get(f"gpa_name_{rid}", row["name"])).strip() or f"Module {idx}"
        credits = float(st.session_state.get(f"gpa_credits_{rid}", row["credits"]))
        grade = float(st.session_state.get(f"gpa_grade_{rid}", row["grade"]))

        if credits < 0:
            errors.append(f"{label}: credits cannot be negative.")
            continue
        if grade < 0.0 or grade > 4.0:
            errors.append(f"{label}: grade point must be between 0.0 and 4.0.")
            continue

        total_credits += credits
        total_points += credits * grade

    if total_credits <= 0:
        return total_credits, total_points, None, errors

    return total_credits, total_points, total_points / total_credits, errors


# ---------------------------------------------------------------------------
# Session state initialization & callbacks
# ---------------------------------------------------------------------------

def init_session_state() -> None:
    """Initialize all session-scoped state in one place."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "current_page" not in st.session_state:
        st.session_state.current_page = "chat"
    if "pending_prompt" not in st.session_state:
        st.session_state.pending_prompt = None
    if "gpa_rows" not in st.session_state:
        st.session_state.gpa_rows = make_default_gpa_rows()
    if "gpa_next_id" not in st.session_state:
        st.session_state.gpa_next_id = 6
    if "gpa_result" not in st.session_state:
        st.session_state.gpa_result = None


def select_page(page_id: str) -> None:
    """Switch active sidebar page."""
    st.session_state.current_page = page_id


def start_new_chat() -> None:
    """Clear current conversation and return to the chat assistant."""
    st.session_state.messages = []
    st.session_state.pending_prompt = None
    st.session_state.pop("academic_memory", None)
    st.session_state.current_page = "chat"


def queue_suggestion(question: str) -> None:
    """Queue a welcome card question for submission on the next rerun."""
    st.session_state.pending_prompt = question
    st.session_state.current_page = "chat"


def add_gpa_row() -> None:
    """Append a new module row to the GPA calculator."""
    next_id = st.session_state.gpa_next_id
    st.session_state.gpa_next_id = next_id + 1
    st.session_state.gpa_rows.append(
        {"row_id": next_id, "name": f"Module {len(st.session_state.gpa_rows) + 1}", "credits": 3.0, "grade": 0.0}
    )


def remove_gpa_row(row_id: int) -> None:
    """Remove a specific module row (keeping at least one row)."""
    if len(st.session_state.gpa_rows) <= 1:
        return
    st.session_state.gpa_rows = [
        row for row in st.session_state.gpa_rows if row["row_id"] != row_id
    ]
    for prefix in ("gpa_name_", "gpa_credits_", "gpa_grade_"):
        st.session_state.pop(f"{prefix}{row_id}", None)


def reset_gpa_calculator() -> None:
    """Reset all GPA calculator rows, widget values, and stored results."""
    for row in st.session_state.gpa_rows:
        rid = row["row_id"]
        for prefix in ("gpa_name_", "gpa_credits_", "gpa_grade_"):
            st.session_state.pop(f"{prefix}{rid}", None)
    st.session_state.gpa_rows = make_default_gpa_rows()
    st.session_state.gpa_next_id = 6
    st.session_state.gpa_result = None


# ---------------------------------------------------------------------------
# Sidebar component
# ---------------------------------------------------------------------------

def render_sidebar() -> None:
    """Render the collapsible UniCare AI sidebar navigation."""
    with st.sidebar:
        sidebar_logo_html = get_logo_markup("uc-brand-logo-img", SIDEBAR_LOGO_SVG)
        st.html(
            f"""
            <div class="uc-brand">
                <div class="uc-brand-mark">{sidebar_logo_html}</div>
                <div class="uc-brand-text">
                    <div class="uc-brand-title"><span class="uc-brand-title-accent">Uni</span>Care AI</div>
                    <div class="uc-brand-subtitle">KDU Student Support</div>
                </div>
            </div>
            """
        )

        st.button(
            "New Chat",
            key="new_chat_btn",
            icon=":material/add:",
            type="primary",
            width="stretch",
            on_click=start_new_chat,
        )

        st.html('<div class="uc-sidebar-label">Navigation</div>')

        active_page = st.session_state.current_page
        for item in NAV_ITEMS:
            is_active = active_page == item["id"]
            state_suffix = "active" if is_active else "inactive"
            st.button(
                item["label"],
                key=f"nav_{item['id']}_{state_suffix}",
                icon=item["icon"],
                width="stretch",
                on_click=select_page,
                args=(item["id"],),
            )

        st.html('<div class="uc-sidebar-label">Support areas</div>')
        items_html = "".join(
            f'<div class="uc-support-item">'
            f'<span class="uc-support-dot" aria-hidden="true"></span>'
            f'<span>{safe_text(area)}</span>'
            f'</div>'
            for area in SUPPORT_AREAS
        )
        st.html(f'<div class="uc-support-list">{items_html}</div>')

        st.html(
            f"""
            <div class="uc-privacy-box">
                <strong>Privacy reminder</strong>
                Do not share passwords, registration numbers, NIC numbers,
                phone numbers, or email addresses.
            </div>
            <div class="uc-sidebar-ribbon">{SIDEBAR_RIBBON_SVG}</div>
            """
        )


# ---------------------------------------------------------------------------
# Chat assistant components
# ---------------------------------------------------------------------------

def render_safety_response(category: str, response_text: str) -> None:
    """Display safety-blocked responses with appropriate tone and no empty panels."""
    if category in ("High-risk concern", "Sensitive disclosure"):
        st.warning(
            response_text,
            title="Immediate support is available",
            icon=":material/support_agent:",
        )
    elif category == "Privacy protection":
        st.info(
            response_text,
            title="Privacy protection",
            icon=":material/shield:",
        )
    else:
        paragraphs = [p.strip() for p in response_text.split("\n\n") if p.strip()]
        body_html = "".join(f"<p style='margin:0 0 8px 0;'>{safe_text(p)}</p>" for p in paragraphs)
        st.html(
            f"""
            <div class="uc-neutral-notice">
                <div class="uc-neutral-notice-title">Outside UniCare AI scope</div>
                {body_html}
            </div>
            """
        )


def render_knowledge_sources(documents: list[dict], msg_id: str) -> None:
    """Render retrieved document passages inside a clean expandable section."""
    if not documents:
        return

    with st.expander(
        f"Knowledge Sources ({len(documents)})",
        expanded=False,
        icon=":material/menu_book:",
        key=f"sources_{msg_id}",
    ):
        st.caption(
            "Retrieved passages from the local knowledge base used as context "
            "for this response. These excerpts are not verified official rulings."
        )

        cards_html = []
        for index, doc in enumerate(documents, start=1):
            if not isinstance(doc, dict):
                continue
            raw_source = doc.get("source", "University Document")
            display_source = clean_display_filename(raw_source)
            page_num = doc.get("page")
            category = doc.get("category")
            passage = doc.get("text", "")

            meta_badges = []
            if page_num is not None and str(page_num).strip() != "":
                meta_badges.append(
                    f'<span class="uc-source-meta">PDF Page {safe_text(page_num)}</span>'
                )
            if category:
                meta_badges.append(
                    f'<span class="uc-source-meta uc-source-meta-cat">'
                    f'{safe_text(format_concept_name(str(category)))}</span>'
                )

            cards_html.append(
                f"""
                <div class="uc-source-card">
                    <div class="uc-source-header">
                        <span class="uc-source-ref">[{index}]</span>
                        <span class="uc-source-name">{safe_text(display_source)}</span>
                        {''.join(meta_badges)}
                    </div>
                    <p class="uc-source-passage">{safe_text(passage).strip()}</p>
                </div>
                """
            )

        if cards_html:
            st.html("".join(cards_html))


def _render_chip_group(title: str, items: list[str], chip_class: str, humanize: bool = True) -> str:
    """Build escaped HTML markup for a single ontology chip category."""
    cleaned = [str(item).strip() for item in items if str(item).strip()]
    if not cleaned:
        return ""
    chips = []
    for item in cleaned:
        label = format_concept_name(item) if humanize else item
        chips.append(f'<span class="uc-chip {chip_class}">{safe_text(label)}</span>')
    return (
        f'<div class="uc-onto-group">'
        f'<div class="uc-onto-label">{safe_text(title)}</div>'
        f'<div class="uc-chip-row">{"".join(chips)}</div>'
        f'</div>'
    )


def render_ontology_insights(analysis: dict, msg_id: str) -> None:
    """Render actual RDFLib/SPARQL ontology metadata as structured chips."""
    if not isinstance(analysis, dict):
        return

    detected = analysis.get("detected_concepts") or []
    related = analysis.get("related_concepts") or []
    referrals = analysis.get("referral_services") or []
    search_terms = analysis.get("search_terms") or []

    sections = [
        _render_chip_group("Detected concepts", detected, "uc-chip-detected", humanize=True),
        _render_chip_group("Related concepts", related, "uc-chip-related", humanize=True),
        _render_chip_group("Referral categories", referrals, "uc-chip-referral", humanize=True),
        _render_chip_group("Search expansion terms", search_terms, "uc-chip-term", humanize=False),
    ]
    non_empty_sections = [s for s in sections if s]
    if not non_empty_sections:
        return

    with st.expander(
        "Ontology Insights",
        expanded=False,
        icon=":material/hub:",
        key=f"ontology_{msg_id}",
    ):
        st.html("".join(non_empty_sections))
        st.caption(
            "Concepts are identified using OWL, RDFLib, and SPARQL to guide "
            "document retrieval. They do not establish university regulations."
        )


def render_assistant_result(result: dict, msg_id: str) -> None:
    """Render an assistant backend dictionary defensively."""
    if not isinstance(result, dict):
        st.error("Received an unexpected response format from the backend.")
        return

    analysis = result.get("analysis") or {}
    answer = str(result.get("answer") or "").strip()
    documents = result.get("documents") or []
    safety_category = analysis.get("safety_category")

    if safety_category in ("High-risk concern", "Sensitive disclosure", "Privacy protection", "Out of scope"):
        render_safety_response(safety_category, answer)
        return

    formatted_answer = format_answer_citations(answer, len(documents))
    st.markdown(formatted_answer)

    render_knowledge_sources(documents, msg_id)
    render_ontology_insights(analysis, msg_id)


def render_welcome_screen() -> None:
    """Render the KDU booklet-inspired futuristic hero with four interactive cards."""
    welcome_logo_html = get_logo_markup("uc-welcome-logo-img", WELCOME_ICON_SVG)
    st.html(
        f"""
        <div class="uc-hero-booklet">
            <div class="uc-hero-arcs">{BOOKLET_ARCS_SVG}</div>
            <div class="uc-hero-left">
                <div class="uc-hero-brand-row">
                    <div class="uc-logo-orbit">
                        <div class="uc-welcome-icon">{welcome_logo_html}</div>
                    </div>
                    <div>
                        <span class="uc-welcome-badge">KDU · Undergraduate Support</span>
                        <div class="uc-hero-kicker"><span>Uni</span>Care AI · Student Support Assistant</div>
                    </div>
                </div>
                <h1>How can I help you today?</h1>
                <p>Your AI-powered companion for academic guidance and student support at KDU.</p>
            </div>
        </div>
        """
    )

    col1, col2 = st.columns(2, gap="medium")
    for idx, card in enumerate(SUGGESTION_CARDS):
        target_col = col1 if idx % 2 == 0 else col2
        with target_col:
            st.button(
                f"**{card['title']}**  \n{card['subtitle']}",
                key=f"suggestion_{card['id']}",
                icon=card["icon"],
                width="stretch",
                wrap=True,
                on_click=queue_suggestion,
                args=(card["question"],),
            )

    st.caption(
        "Academic prototype for informational guidance. Each question is answered "
        "independently from indexed KDU documents. Confirm official decisions with your faculty.",
        text_alignment="center",
    )


def render_chat_page() -> None:
    """Render the main conversational assistant view."""
    # Consume any queued welcome-card prompt once before drawing state
    queued_prompt = st.session_state.pop("pending_prompt", None)

    if not st.session_state.messages and not queued_prompt:
        render_welcome_screen()

    # Render stored session conversation history
    for message in st.session_state.messages:
        msg_id = message["id"]
        if message["role"] == "user":
            with st.container(key=f"umsg_{msg_id}"):
                with st.chat_message("user", avatar=":material/person:"):
                    st.write(message["content"])
        else:
            with st.container(key=f"amsg_{msg_id}"):
                with st.chat_message("assistant", avatar=":material/school:"):
                    render_assistant_result(message["result"], msg_id)

    # Persistent bottom chat input (disabled while generating to avoid duplicates)
    memory = st.session_state.get("academic_memory", {})
    if memory.get("profile"):
        profile = memory["profile"]
        st.caption("Academic details for this chat · " + " · ".join(
            ("Intake " if k == "intake" else "") + str(v)
            for k, v in profile.items()) + " · Type ‘forget details’ to clear.")
    typed_prompt = st.chat_input(
        "Ask UniCare AI anything about your studies...",
        key="chat_input",
        submit_mode="disable",
    )

    question = (typed_prompt or queued_prompt or "").strip()
    if not question:
        return

    # 1. Execute safety check BEFORE storing input or calling the RAG pipeline
    try:
        safety = check_safety(question)
    except Exception:
        st.error(
            "Unable to verify your message right now. Please try again in a moment."
        )
        return

    if not safety.get("allowed", False):
        # Never store sensitive input or send it to the LLM
        blocked_id = f"safety_{uuid.uuid4().hex}"
        with st.container(key=f"amsg_{blocked_id}"):
            with st.chat_message("assistant", avatar=":material/school:"):
                render_safety_response(
                    safety.get("category", "Out of scope"),
                    str(safety.get("response") or ""),
                )
        return

    # 2. Display user question and fetch actual backend response
    temp_user_id = f"live_u_{uuid.uuid4().hex}"
    with st.container(key=f"umsg_{temp_user_id}"):
        with st.chat_message("user", avatar=":material/person:"):
            st.write(question)

    try:
        with st.container(key=f"amsg_live_{uuid.uuid4().hex}"):
            with st.chat_message("assistant", avatar=":material/school:"):
                with st.spinner("Searching university documents and preparing guidance..."):
                    result, next_memory = academic_turn(
                        question, st.session_state.get("academic_memory")
                    )
    except Exception:
        st.error(
            "Unable to generate a response right now. Please check that Ollama is "
            "running locally and the knowledge base is accessible.",
            title="Local backend unavailable",
            icon=":material/error:",
        )
        return

    # 3. Handle cases where enhanced_rag itself returned a safety block
    analysis = result.get("analysis") if isinstance(result, dict) else {}
    safety_category = (analysis or {}).get("safety_category")
    if safety_category in ("High-risk concern", "Sensitive disclosure", "Privacy protection", "Out of scope"):
        with st.container(key=f"amsg_blocked_{uuid.uuid4().hex}"):
            with st.chat_message("assistant", avatar=":material/school:"):
                render_safety_response(
                    safety_category,
                    str(result.get("answer") or ""),
                )
        return

    st.session_state["academic_memory"] = next_memory
    # 4. Save verified conversation turn and rerun for clean single render
    st.session_state.messages.append(
        {"id": uuid.uuid4().hex, "role": "user", "content": question}
    )
    st.session_state.messages.append(
        {"id": uuid.uuid4().hex, "role": "assistant", "result": result}
    )
    st.rerun()


# ---------------------------------------------------------------------------
# GPA Calculator page
# ---------------------------------------------------------------------------

def render_gpa_page() -> None:
    """Render the interactive credit-weighted GPA calculator dashboard."""
    st.html(
        f"""
        <div class="uc-page-header">
            <div class="uc-page-header-arcs">{HEADER_ARCS_SVG}</div>
            <div class="uc-page-header-content">
                <div class="uc-page-eyebrow">Academic tool</div>
                <h1>GPA Calculator</h1>
                <p>Calculate your credit-weighted GPA on a 4.0 scale using module credits and grade points.</p>
            </div>
        </div>
        """
    )

    with st.container(key="gpa_formula_box"):
        st.latex(
            r"\text{GPA} = \frac{\sum (\text{Grade Point}_i \times \text{Credits}_i)}{\sum \text{Credits}_i}"
        )

    st.info(
        "Enter only GPA-counting modules. Non-GPA (NGPA) modules are excluded, "
        "and programme-specific repeat examination rules or degree classifications "
        "are not applied automatically.",
        title="Calculation scope",
        icon=":material/info:",
    )

    # Module table header
    h_name, h_cred, h_grade, h_del = st.columns([3.2, 1.3, 1.3, 0.55])
    h_name.caption("**Module name**")
    h_cred.caption("**Credits**")
    h_grade.caption("**Grade point (0.0–4.0)**")
    h_del.caption("")

    rows = st.session_state.gpa_rows
    disable_remove = len(rows) <= 1

    for idx, row in enumerate(rows, start=1):
        rid = row["row_id"]
        c_name, c_cred, c_grade, c_del = st.columns(
            [3.2, 1.3, 1.3, 0.55], vertical_alignment="center"
        )
        with c_name:
            st.text_input(
                f"Module {idx} name",
                value=row["name"],
                key=f"gpa_name_{rid}",
                label_visibility="collapsed",
                placeholder=f"Module {idx}",
            )
        with c_cred:
            st.number_input(
                f"Module {idx} credits",
                min_value=0.0,
                max_value=30.0,
                value=float(row["credits"]),
                step=0.5,
                key=f"gpa_credits_{rid}",
                label_visibility="collapsed",
            )
        with c_grade:
            st.number_input(
                f"Module {idx} grade point",
                min_value=0.0,
                max_value=4.0,
                value=float(row["grade"]),
                step=0.1,
                key=f"gpa_grade_{rid}",
                label_visibility="collapsed",
            )
        with c_del:
            st.button(
                "",
                key=f"gpa_del_{rid}",
                icon=":material/delete:",
                help=f"Remove row {idx}",
                disabled=disable_remove,
                on_click=remove_gpa_row,
                args=(rid,),
            )

    st.space("small")

    # Action bar
    act_add, act_calc, act_reset = st.columns([1.2, 1.8, 1.2])
    with act_add:
        st.button(
            "Add module",
            key="gpa_add_btn",
            icon=":material/add:",
            width="stretch",
            on_click=add_gpa_row,
        )
    with act_calc:
        calculate_clicked = st.button(
            "Calculate GPA",
            key="gpa_calc_btn",
            icon=":material/calculate:",
            type="primary",
            width="stretch",
        )
    with act_reset:
        st.button(
            "Reset calculator",
            key="gpa_reset_btn",
            icon=":material/restart_alt:",
            width="stretch",
            on_click=reset_gpa_calculator,
        )

    current_sig = build_gpa_signature(rows)

    if calculate_clicked:
        total_credits, total_points, gpa, errors = compute_gpa(rows)
        if errors:
            st.session_state.gpa_result = None
            for err in errors:
                st.error(err, icon=":material/error:")
        elif gpa is None:
            st.session_state.gpa_result = None
            st.warning(
                "Total credits must be greater than zero to calculate GPA.",
                title="Cannot divide by zero",
                icon=":material/warning:",
            )
        else:
            st.session_state.gpa_result = {
                "total_credits": total_credits,
                "total_points": total_points,
                "gpa": gpa,
                "module_count": len(rows),
                "signature": current_sig,
            }

    # Keep results visible across normal reruns until inputs change or reset
    saved = st.session_state.gpa_result
    if saved and saved.get("signature") != current_sig:
        st.session_state.gpa_result = None
        saved = None

    if saved:
        st.space("small")
        m1, m2, m3 = st.columns(3, gap="medium")
        with m1:
            st.metric(
                "Total Credits",
                f"{saved['total_credits']:.1f}",
                icon=":material/layers:",
                border=True,
                height="stretch",
            )
        with m2:
            st.metric(
                "Weighted Grade Points",
                f"{saved['total_points']:.2f}",
                icon=":material/trending_up:",
                border=True,
                height="stretch",
            )
        with m3:
            with st.container(key="gpa_highlight_metric"):
                st.metric(
                    "Calculated GPA",
                    f"{saved['gpa']:.2f}",
                    icon=":material/school:",
                    border=True,
                    height="stretch",
                )

    st.space("small")
    st.caption(
        "Illustrative credit-weighted calculation on a 0.0–4.0 scale. "
        "Confirm official GPA calculations and degree classification rules with your faculty."
    )


# ---------------------------------------------------------------------------
# About page
# ---------------------------------------------------------------------------

def render_about_page() -> None:
    """Render the system overview, pipeline diagram, stack, and disclaimer."""
    st.html(
        f"""
        <div class="uc-page-header">
            <div class="uc-page-header-arcs">{HEADER_ARCS_SVG}</div>
            <div class="uc-page-header-content">
                <div class="uc-page-eyebrow">Platform overview</div>
                <h1>About UniCare AI</h1>
                <p>
                    An ontology-enhanced Retrieval-Augmented Generation (RAG) chatbot supporting
                    undergraduate students at General Sir John Kotelawala Defence University (KDU), Sri Lanka.
                </p>
            </div>
        </div>
        """
    )

    # Visual system pipeline
    st.subheader("System pipeline", icon=":material/account_tree:")
    pipe_parts = []
    for i, (num, title, subtitle) in enumerate(PIPELINE_STEPS):
        if i > 0:
            pipe_parts.append('<span class="uc-pipe-arrow" aria-hidden="true">&#8594;</span>')
        pipe_parts.append(
            f"""
            <div class="uc-pipe-step">
                <div class="uc-pipe-num">{safe_text(num)}</div>
                <div class="uc-pipe-title">{safe_text(title)}</div>
                <div class="uc-pipe-sub">{safe_text(subtitle)}</div>
            </div>
            """
        )
    st.html(f'<div class="uc-pipeline">{"".join(pipe_parts)}</div>')

    # Core concepts (2x2 balanced card grid)
    st.subheader("How UniCare AI works", icon=":material/auto_awesome:")
    r1c1, r1c2 = st.columns(2, gap="medium")
    with r1c1.card("Retrieval-Augmented Generation", icon=":material/menu_book:"):
        st.write(
            "Student questions are matched against indexed university handbooks, "
            "examination policies, and wellbeing guides so answers remain grounded "
            "in actual retrieved passages with reference numbers."
        )
    with r1c2.card("Ontology-Enhanced Retrieval", icon=":material/hub:"):
        st.write(
            "An OWL ontology queried with RDFLib and SPARQL identifies related "
            "student concerns, expands search terminology, and surfaces relevant "
            "support categories to improve hybrid semantic retrieval."
        )

    st.space("small")

    r2c1, r2c2 = st.columns(2, gap="medium")
    with r2c1.card("Local LLM Processing", icon=":material/memory:"):
        st.write(
            "All embeddings and responses are processed locally using Ollama "
            "(Llama 3.2 3B and Nomic Embed Text) with ChromaDB vector storage — "
            "no cloud language model APIs or external paid services are used."
        )
    with r2c2.card("Privacy & Safety Handling", icon=":material/verified_user:"):
        st.write(
            "Queries pass through a local safety check before entering chat history "
            "or reaching the language model. High-risk wellbeing concerns receive "
            "immediate support contacts, and sensitive personal data is blocked."
        )

    st.space("small")

    # Technology stack grid
    st.subheader("Technology stack", icon=":material/layers:")
    for row_start in range(0, len(TECH_STACK), 4):
        cols = st.columns(4, gap="small")
        for col, (layer, name, desc) in zip(cols, TECH_STACK[row_start : row_start + 4]):
            with col:
                st.html(
                    f"""
                    <div class="uc-tech-card">
                        <div class="uc-tech-layer">{safe_text(layer)}</div>
                        <div class="uc-tech-name">{safe_text(name)}</div>
                        <div class="uc-tech-desc">{safe_text(desc)}</div>
                    </div>
                    """
                )

    st.space("small")

    # Limitations
    with st.card("Current limitations", icon=":material/policy:"):
        st.markdown(
            """
            - **Single-turn retrieval:** Each question is processed independently; the backend does not retain prior conversation context across turns.
            - **Document coverage:** Answers rely strictly on the university PDF documents currently indexed in the local ChromaDB knowledge base.
            - **No official rulings:** Ontology links guide search relevance and do not establish or override faculty regulations.
            - **GPA scope:** The calculator excludes NGPA modules and does not apply programme-specific repeat rules or automatic degree classifications.
            - **No medical diagnosis:** Wellbeing guidance is supportive and informational only and cannot replace qualified healthcare or counselling professionals.
            - **Local runtime dependency:** Answer generation requires the local Ollama service and installed models to be running.
            """
        )

    st.space("small")

    # Required prototype disclaimer
    st.warning(
        "UniCare AI is an academic prototype developed for educational purposes. "
        "It is not an official KDU service or a replacement for qualified "
        "professional counselling.",
        title="Important disclaimer",
        icon=":material/warning:",
    )


# ---------------------------------------------------------------------------
# Application entry point
# ---------------------------------------------------------------------------

init_session_state()
render_sidebar()

current_page = st.session_state.current_page
if current_page == "chat":
    render_chat_page()
elif current_page == "gpa":
    render_gpa_page()
elif current_page == "about":
    render_about_page()
