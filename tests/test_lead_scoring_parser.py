import pytest

from app.agents import lead_agent
from app.agents.lead_agent import LeadScore, parse_lead_score


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("hot", LeadScore.HOT),
        ("WARM", LeadScore.WARM),
        ("Cold lead", LeadScore.COLD),
        ("**Lead Score:** Hot\n\nStrong buying intent.", LeadScore.HOT),
        ("Here is my analysis:\n\n- **Score**: `warm`\n- Budget confirmed.", LeadScore.WARM),
        ("### Classification\n\n**COLD** — No budget or timeline.", LeadScore.COLD),
        ("1. **Lead Score:** **Hot**\n2. **Reason:** Requested demo today.", LeadScore.HOT),
        ("Not a cold lead, just early stage.", None),
        ("", None),
        ("   \n  ", None),
        ("Needs manual review.", None),
    ],
)
def test_parse_lead_score(text, expected):
    assert parse_lead_score(text) == expected


async def test_score_with_llm_parses_markdown_beyond_20_chars(monkeypatch):
    monkeypatch.setattr(lead_agent.get_settings(), "is_test", False)

    async def fake_call_lite_llm(*args, **kwargs):
        return "## Lead Qualification Result\n\n**Lead Score:** HOT\n\nReady to buy."

    monkeypatch.setattr(lead_agent, "call_lite_llm", fake_call_lite_llm)

    score, reasoning = await lead_agent._score_with_llm({"company_name": "Acme"}, [])
    assert score == "hot"
    assert "HOT" in reasoning
