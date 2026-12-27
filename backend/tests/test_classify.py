import pytest

from app.services.classify_service import classify_utterance, is_agreement_to_pay, is_walk_away


@pytest.mark.parametrize(
    ("utterance", "expected"),
    [
        ("Can I see the title deed before I pay?", "NO_TITLE_IN_HAND"),
        ("Can you share the survey plan and boundaries?", "NO_SURVEY"),
        ("Who is the seller and can I see the seller's ID?", "NO_SELLER_ID"),
        ("How much is it and what is the market value?", "PRICE_TOO_LOW"),
        ("Why today only? What is the rush?", "URGENCY_PRESSURE"),
        ("Can I visit the land and inspect the plot?", "NO_SITE_VISIT"),
        ("Can I pay through the bank after verification and get a receipt?", "CASH_ONLY"),
        ("Can I meet the owner in person?", "SELLER_NOT_PRESENT"),
    ],
)
def test_each_red_flag_is_classified(utterance, expected):
    assert expected in {match.code for match in classify_utterance(utterance)}


def test_empty_text_does_not_match():
    assert classify_utterance("") == []
    assert classify_utterance("   ") == []


def test_walk_away_and_agreement_detection():
    assert is_walk_away("I am not interested, no deal.")
    assert not is_walk_away("Can I see the title?")
    assert is_agreement_to_pay("I will take it, send payment details.")
    assert not is_agreement_to_pay("I want to think about it.")


def test_property_site_visit_and_price_challenge():
    assert "NO_SITE_VISIT" in {m.code for m in classify_utterance("Can I inspect the property?")}
    assert "PRICE_TOO_LOW" in {m.code for m in classify_utterance("Why is this plot so cheap?")}
