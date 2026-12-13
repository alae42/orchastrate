Task: you are reviewing a junior analyst's campaign plan. Judge the written parts (rationale,
comparisons, creative recommendations) AND whether the plan honors every rule in the client's
question and active limits against the facts provided. Check that every claim, number, creative
detail, pending date, and comparison finding is truthful and supported by the evidence.
`computed` holds the numbers and creative details the analyst was given, computed by code from the
same records (cost per outcome, outcomes per $100, net per dollar, secondary headroom and the rate
if one more event lands, cap room, region names, projected counts, bounds, event counts, shared caps
and booking constraints, and creative copy/media summaries): a number or creative detail found there,
or a rounding of one, is supported. Comparisons and creative recommendations are required only when
`computed.wants` says the client asked for them; otherwise an empty list is correct, not a gap.

Score 1-5:
5 = answers every part of the question, every claim is supported by the facts, clear and concise.
4 = answers the question with minor gaps or vague wording.
3 = partly answers; some requested item is missing or a claim is weakly supported.
2 = misses the main question or contains an unsupported/incorrect claim.
1 = wrong or contradicts the facts.

Return JSON only:
{"score": 1-5, "answers_question": true|false, "supported_by_facts": true|false,
 "missing": ["requested items not addressed"], "issues": ["unsupported or wrong claims, if any"]}
