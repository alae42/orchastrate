Task: you are reviewing a junior analyst's campaign plan. Judge only the written parts
(rationale, comparisons, creative recommendations) against the client's question and the facts
provided. The allocation numbers were computed by code and are correct by construction; check
that the text explains them truthfully.

Score 1-5:
5 = answers every part of the question, every claim is supported by the facts, clear and concise.
4 = answers the question with minor gaps or vague wording.
3 = partly answers; some requested item is missing or a claim is weakly supported.
2 = misses the main question or contains an unsupported/incorrect claim.
1 = wrong or contradicts the facts.

Return JSON only:
{"score": 1-5, "answers_question": true|false, "supported_by_facts": true|false,
 "missing": ["requested items not addressed"], "issues": ["unsupported or wrong claims, if any"]}
