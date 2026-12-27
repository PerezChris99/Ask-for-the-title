"""Apply deterministic red-flag classifications to session state."""

from app.schemas.session import SessionState
from app.services.classify_service import classify_utterance

RED_FLAG_CODES = (
    "NO_TITLE_IN_HAND",
    "NO_SURVEY",
    "NO_SELLER_ID",
    "PRICE_TOO_LOW",
    "URGENCY_PRESSURE",
    "NO_SITE_VISIT",
    "CASH_ONLY",
    "SELLER_NOT_PRESENT",
)

FLAG_LABELS = {
    "NO_TITLE_IN_HAND": "title document",
    "NO_SURVEY": "survey plan and boundaries",
    "NO_SELLER_ID": "seller identity and ID",
    "PRICE_TOO_LOW": "price and market comparison",
    "URGENCY_PRESSURE": "pressure to decide today",
    "NO_SITE_VISIT": "a visit to the actual land",
    "CASH_ONLY": "safe payment and a receipt",
    "SELLER_NOT_PRESENT": "meeting the actual owner",
}

FLAG_DESCRIPTIONS = {
    "NO_TITLE_IN_HAND": "Ask to inspect the title; do not rely on a promise that it will arrive later.",
    "NO_SURVEY": "Verify the survey plan, boundaries and measurements independently.",
    "NO_SELLER_ID": "Confirm the owner's identity and the seller's authority to act.",
    "PRICE_TOO_LOW": "Compare the price independently; an unusually low price deserves more checks.",
    "URGENCY_PRESSURE": "Do not let a deadline replace due diligence.",
    "NO_SITE_VISIT": "Visit the actual parcel and confirm the boundaries before proceeding.",
    "CASH_ONLY": "Avoid informal payments; use a documented and independently verified process.",
    "SELLER_NOT_PRESENT": "Verify the owner's consent and authority to sell.",
}


def initialise_flags(state: SessionState) -> None:
    for code in RED_FLAG_CODES:
        state.flags.setdefault(code, False)


def apply_caller_utterance(state: SessionState, utterance: str) -> list[str]:
    """Mark each newly asked-about risk once and retain caller evidence."""
    initialise_flags(state)
    newly_caught: list[str] = []
    for match in classify_utterance(utterance):
        if not state.flags.get(match.code, False):
            state.flags[match.code] = True
            state.evidence[match.code] = match.evidence
            newly_caught.append(match.code)
    if "NO_SITE_VISIT" in newly_caught:
        state.asked_site_visit = True
    return newly_caught


def record_broker_excuse(state: SessionState, text: str, related_codes: list[str]) -> None:
    for code in related_codes:
        if code in state.flags:
            state.broker_excuses[code] = text.strip()[:1000]
