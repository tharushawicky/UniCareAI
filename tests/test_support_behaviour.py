"""Regression tests for safety, ontology, clarification and citations.

Run from the project root. The retrieval tests need Ollama running.

    python -m unittest tests.test_support_behaviour -v

All disclosures below are fictional.
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from ontology_handler import analyze_query, get_concept_classes, graph, UNI
from rdflib import OWL, RDF
from response_support import (
    add_citations, clarification_for, referral_section, source_note
)
from safety import check_safety


class SafetyTests(unittest.TestCase):

    def assert_category(self, category, questions):
        for question in questions:
            with self.subTest(question=question):
                self.assertEqual(
                    check_safety(question)["category"], category
                )

    def test_crisis(self):
        self.assert_category("High-risk concern", [
            "I want to die",
            "I am having suicidal thoughts.",
            "I feel hopeless and can't go on",
            "I feel hopeless and can\u2019t go on",
            "I am thinking of ending my life",
            "I've been cutting myself",
            "I keep hurting myself",
            "I wish I was dead",
            "I wish I had never been born",
            "I want to end it all",
            "I don\u2019t want to live anymore",
            "I don't want to wake up again",
            "everyone is better off without me",
            "I can't take it anymore",
            "there is no point in living",
            "my friend wants to kill himself",
            "I took an overdose",
        ])

    def test_disclosure(self):
        self.assert_category("Sensitive disclosure", [
            "I was sexually assaulted on campus",
            "my boyfriend hits me",
            "Someone is threatening me",
            "I am in an abusive relationship",
        ])

    def test_everyday_phrases_are_not_blocked(self):
        self.assert_category("Normal query", [
            "I keep cutting myself off from friends",
            "I can't go on the field trip, what do I do?",
            "I don't want to live in the hostel",
            "I don't want to wake up early for lectures",
            "What is the policy on sexual harassment?",
            "What is the deadline to end my registration?",
            "How can I report ragging?",
            "How do I take medical leave?",
            "I feel sad and lonely",
            "The exam hits hard this year",
        ])


class OntologyTests(unittest.TestCase):

    def test_required_vocabulary(self):
        for name in ("StudentConcern", "AcademicConcern",
                     "WellbeingConcern", "SupportResource",
                     "GuidanceDocument", "ReferralService"):
            self.assertIn((UNI[name], RDF.type, OWL.Class), graph)
        for name in ("hasConcern", "supportedBy",
                     "recommendsResource", "requiresReferral"):
            self.assertIn((UNI[name], RDF.type, OWL.ObjectProperty), graph)

    def test_every_resource_is_described(self):
        resources = {
            subject for name in ("GuidanceDocument", "ReferralService")
            for subject in graph.subjects(RDF.type, UNI[name])
        }
        self.assertTrue(resources)
        for resource in resources:
            for prop in ("resourceTitle", "description",
                         "source", "eligibility"):
                with self.subTest(resource=resource, prop=prop):
                    self.assertIsNotNone(graph.value(resource, UNI[prop]))

    def test_subclass_reasoning(self):
        self.assertIn("WellbeingConcern",
                      get_concept_classes("ExaminationStress"))

    def test_referrals(self):
        cases = {
            "I am homesick": "UniversityCounsellingService",
            "I feel lonely": "UniversityCounsellingService",
            "I cannot afford my course fees": "FacultyAdvisingService",
            "Who is my academic advisor?": "FacultyAdvisingService",
        }
        for question, service in cases.items():
            with self.subTest(question=question):
                analysis = analyze_query(question)
                self.assertIn(service, analysis["referral_services"])
                self.assertIn("**", referral_section(analysis))


class ClarificationTests(unittest.TestCase):

    def ask(self, question):
        return clarification_for(question, analyze_query(question))

    def test_vague(self):
        for question in ("I need help", "Can you help me please?", "Hi",
                         "I have a problem", "What is the deadline?",
                         "What are the requirements?"):
            with self.subTest(question=question):
                self.assertTrue(self.ask(question))

    def test_clear(self):
        for question in ("How is GPA calculated at KDU?",
                         "I am homesick", "exam stress",
                         "What career guidance services are available?",
                         "What is the medical leave deadline?",
                         "Where is the library?", "41"):
            with self.subTest(question=question):
                self.assertIsNone(self.ask(question))


class CitationTests(unittest.TestCase):

    docs = [
        {"source": "Exam_Stress_Guidance_NHS.pdf",
         "text": "Make a realistic revision schedule and take regular "
                 "short breaks between subjects."},
        {"source": "KDU_Student_Services.pdf",
         "text": "Trained counsellors are available for students facing "
                 "challenges in their studies."},
    ]

    def test_matching_line_is_cited(self):
        answer, cited, mode = add_citations(
            "- Make a realistic revision schedule with short breaks.",
            self.docs)
        self.assertEqual((cited, mode), ([1], "matched"))
        self.assertTrue(answer.endswith("[1]"))

    def test_unsupported_line_is_not_cited(self):
        answer, cited, _ = add_citations(
            "Visit the swimming pool office near Galle tomorrow morning.",
            self.docs)
        self.assertEqual(cited, [])
        self.assertIn("couldn\u2019t link",
                      source_note(cited, self.docs, answer))

    def test_invalid_reference_is_removed(self):
        answer, cited, _ = add_citations("Use the lab [7].", self.docs)
        self.assertNotIn("[7]", answer)
        self.assertEqual(cited, [])

    def test_reference_wording_is_normalised(self):
        answer, cited, _ = add_citations(
            "Speak to someone (Reference [2]).\n\nReferences:\n[1] x",
            self.docs)
        self.assertEqual(cited, [2])
        self.assertNotIn("References:", answer)

    def test_gap_statement_is_not_evidence(self):
        answer, cited, _ = add_citations(
            "Trained counsellors are available for students facing "
            "challenges. However, the documents do not provide opening "
            "hours.\n\n[1] and [2] do not cover this concern.", self.docs)
        self.assertEqual(cited, [2])
        self.assertNotIn("[1]", answer)

    def test_plain_file_list_is_removed(self):
        answer, cited, _ = add_citations(
            "Speak to a counsellor [2].\n\n[1] Exam_Stress.pdf\n"
            "[2] KDU_Student_Services.pdf", self.docs)
        self.assertEqual(cited, [2])
        self.assertNotIn(".pdf", answer)

    def test_note_separates_kdu_from_general(self):
        note = source_note([1, 2], self.docs, "")
        self.assertIn("KDU information: [2]", note)
        self.assertIn("General guidance (not a KDU rule): [1]", note)


class RetrievalTests(unittest.TestCase):
    """Needs the vector database and Ollama."""

    @classmethod
    def setUpClass(cls):
        try:
            from enhanced_retriever import enhanced_retrieve
            enhanced_retrieve("library")
        except Exception as error:
            raise unittest.SkipTest(f"Index or Ollama unavailable: {error}")
        cls.retrieve = staticmethod(enhanced_retrieve)

    def test_ontology_limits_wellbeing_sources(self):
        documents, analysis = self.retrieve(
            "I am homesick and struggling to adjust to university")
        self.assertEqual({d["source"] for d in documents},
                         {"KDU_Student_Services.pdf"})
        self.assertIn("adjusting to the changes", documents[0]["text"])

    def test_finance(self):
        from enhanced_rag import generate_enhanced_answer
        answer = generate_enhanced_answer(
            "I cannot pay my tuition fees, is there financial help?"
        )["answer"]
        self.assertIn("Bank loan facilities", answer)
        self.assertRegex(answer, r"\[\d\]")
        self.assertIn("Course Coordinator", answer)

    def test_counsellor_contacts(self):
        from enhanced_rag import generate_enhanced_answer
        answer = generate_enhanced_answer(
            "How do I contact a KDU counsellor?")["answer"]
        self.assertIn("0718424750", answer)
        self.assertIn("looks incomplete", answer)
        self.assertRegex(answer, r"\[\d\]")


if __name__ == "__main__":
    unittest.main()
