"""Prompt-example bleed: the writer prompt's example place names are flagged only when the case's
own evidence never mentions them."""
from __future__ import annotations

from agent.narrative import PROMPT_EXAMPLE_NAMES, _example_bleed
from agent.schemas import NarrativeOut
from llm.prompts import load_prompt


def _out(rationale: str) -> NarrativeOut:
    return NarrativeOut.model_validate({"rationale": rationale, "comparisons": [], "creative_recommendations": [],
                                        "extra_evidence": []})


def test_example_names_are_in_the_writer_prompt():
    prompt = load_prompt("write_plan")
    assert all(name in prompt for name in PROMPT_EXAMPLE_NAMES)


def test_copied_example_name_is_flagged():
    evidence = '{"scopes": [{"region": "Greater London"}], "question": "Which Kangoo ad should run?"}'
    assert _example_bleed(_out("Fund the Boston-style Kangoo ad in Greater London."), evidence) == ["Boston"]


def test_real_place_name_is_not_flagged():
    evidence = '{"scopes": [{"region": "Seattle"}, {"region": "Boston"}]}'
    assert _example_bleed(_out("Fund the Seattle video and the Boston text ad."), evidence) == []


def test_clean_answer_is_not_flagged():
    assert _example_bleed(_out("Fund the Greater London ad."), '{"region": "Greater London"}') == []
