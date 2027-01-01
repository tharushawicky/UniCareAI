# Error analysis (draft for report section 8)

The ontology-enhanced system fully passed 10 of 15 test questions, and basic RAG passed 3 of 15. An answer failed if it left out a key fact or made one claim that its passages did not support. This section explains the five enhanced failures.

| Test | Failure type | What went wrong | Cause |
|---|---|---|---|
| T03 Repeat examination | Incomplete | Omitted that a repeat grade is capped at C | Retrieval |
| T04 First class | Incorrect term | Expanded FGPA as "First" instead of "Final" Grade Point Average | Generation |
| T09 Exam stress | Unsupported claim | Advised "Get enough sleep", which the source does not say | Generation |
| T10 Career services | Incomplete | Listed two items and omitted others it had retrieved | Fixed answer rule |
| T11 University policies | Unsupported claim | Added two "implicit" policies | Ontology context and generation |

## Retrieval failure: T03

The rule is in the KDU Degree Regulations 2024 (PDF p. 15): "The highest grade obtainable at a repeat attempt [...] is the grade 'C'". The passage never entered the candidate list. The ontology searches for "maximum grade" and "maximum possible grade", but the regulation says "highest grade obtainable", so none of the 21 search terms matched. Embedding search did not rank the passage among its top 30 results either.

This shows that ontology expansion depends on the vocabulary in the ontology matching the wording of the documents.

## Generation failures: T04 and T09

In T04, passage 3 contained the correct phrase "Final Grade Point Average", but the model wrote "First", probably influenced by "First Class" in the question. It also expanded MGPA as "Military Grade Point Average", which no retrieved passage states. The 3.70 requirement was correct.

In T09, the source says that exercise "will help you sleep better". The model turned this into a separate instruction to get enough sleep. The advice is harmless but is not in the evidence.

In both cases retrieval succeeded and the 3B-parameter model did not follow the evidence exactly. Citations did not prevent this. They are partly assigned by word overlap, which shows that a passage is related but not that every claim is true.

## Fixed answer rule failure: T10

Career questions use a rule that looks for four service descriptions. Only two matched the retrieved passages. The passages also described career fairs, career information and awareness sessions, but the rule has no pattern for them. One listed item, industry workshops, is described in the policy as a way "to identify the industry needs", so it is not clearly a student service.

Fixed rules gave fast and repeatable answers, but they can only report what their author anticipated.

## Ontology-related failure: T11

The ontology links UniversityPolicies to AcademicMisconduct and UniversityExit, and these concept names are placed in the prompt. The two invented items, "Academic Misconduct Policy" and "University Exit Policy", match those names. No exit policy passage was retrieved, because the UniversityExit concept is not linked to a document. The likely explanation is that the model treated concept names as evidence, although the prompt says they are only search guidance.

This is a limitation of the integration: ontology context can improve retrieval and still introduce unsupported content. The same answer also contained a formatting error, where citation clean-up removed a closing bracket.

## Summary and proposed improvements

One failure came from retrieval, two from generation, one from a fixed rule and one from ontology context combined with generation. None gave unsafe advice.

The following are **proposed improvements and are not implemented**:

1. Add document wording such as "highest grade obtainable" to the ontology (T03).
2. Link UniversityExit to the exit policy documents, and send the model only concepts that have retrieved evidence (T11).
3. Check abbreviations against the retrieved passages (T04).
4. Extend the career rule, or let the model answer when few patterns match (T10).
5. Test a larger local model and compare its faithfulness (T04, T09, T11).

## Limits of this evaluation

- The test set has 15 questions and was run once. Some questions were also used while improving the system.
- The first scores were assigned by an AI assistant (Claude) that also helped to change the code. *[State here how you checked or changed the scores.]*
- The enhanced system also uses safety rules, fixed answers and a different prompt, so the difference from basic RAG is not caused by the ontology alone.
