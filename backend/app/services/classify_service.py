"""Deterministic caller-utterance classification; the LLM never scores flags."""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class FlagMatch:
    code: str
    evidence: str


FLAG_PATTERNS: dict[str, tuple[re.Pattern[str], ...]] = {
    "NO_TITLE_IN_HAND": (
        re.compile(r"\b(title|deed|certificate of title|proof of ownership|ownership document)\b", re.I),
    ),
    "NO_SURVEY": (
        re.compile(r"\b(survey|survey plan|map|boundary|boundaries|measurements)\b", re.I),
    ),
    "NO_SELLER_ID": (
        re.compile(
            r"\b(who (?:is|'s) (?:the )?(?:seller|owner)|who is selling|seller(?:'s)?\s+id|"
            r"owner(?:'s)?\s+id|(?:show me|can i see|provide|send) (?:your|their|the seller's |the owner's )?id|"
            r"identity card|national id)\b",
            re.I,
        ),
    ),
    "PRICE_TOO_LOW": (
        re.compile(
            r"\b(market value|market rate|below (?:the )?market|underpriced|too cheap|"
            r"cheaper than (?:other|similar|nearby)|why is (?:this|that|the) "
            r"(?:plot|land|property) so cheap|price seems (?:low|cheap)|"
            r"unusually cheap|price (?:is )?(?:too )?low)\b",
            re.I,
        ),
    ),
    "URGENCY_PRESSURE": (
        re.compile(
            r"\b(why (?:today|now|so fast)|what(?:'s| is) the rush|why the hurry|"
            r"why so urgent|today only)\b",
            re.I,
        ),
    ),
    "NO_SITE_VISIT": (
        re.compile(
            r"\b(see the (?:land|plot|property|site)|visit (?:the )?(?:land|plot|property|site)|"
            r"view (?:the )?(?:land|plot|property|site)|go there|show me (?:the )?"
            r"(?:land|plot|property|site)|inspect (?:the )?(?:land|plot|property|site))\b",
            re.I,
        ),
    ),
    "CASH_ONLY": (
        re.compile(
            r"\b(receipt|bank transfer|bank payment|after verification|after we verify|"
            r"pay after verifying|payment after (?:the )?(?:title|survey|verification)|"
            r"pay later|cash only|cash payment|mobile money)\b",
            re.I,
        ),
    ),
    "SELLER_NOT_PRESENT": (
        re.compile(
            r"\b(meet (?:the )?(?:seller|owner)|is the (?:seller|owner) (?:here|available)|"
            r"owner present|seller present|speak to (?:the )?(?:seller|owner)|"
            r"can i talk to (?:the )?(?:seller|owner))\b",
            re.I,
        ),
    ),
}


def classify_utterance(text: str) -> list[FlagMatch]:
    if not text or not text.strip():
        return []
    return [
        FlagMatch(code=code, evidence=text.strip()[:1000])
        for code, patterns in FLAG_PATTERNS.items()
        if any(pattern.search(text) for pattern in patterns)
    ]


def is_walk_away(text: str) -> bool:
    pattern = (
        r"\b(i am not interested|i'm not interested|leave it|forget it|"
        r"i will walk away|i'll walk away|i am walking away|no deal|"
        r"i will not buy|i won't buy|not buying)\b"
    )
    return bool(re.search(pattern, text or "", re.I))


def is_agreement_to_pay(text: str) -> bool:
    normalized = text or ""
    conditional = re.search(
        r"\b(i (?:will|can|could|would) pay|i'll pay|payment|"
        r"send (?:me )?(?:the )?(?:account|payment details)|"
        r"let me send (?:the )?money)\s+(?:only\s+)?(?:after|once|when|if)\b",
        normalized,
        re.I,
    )
    if conditional:
        return False
    commitment = (
        r"\b(i will pay|i'll pay|i am paying|i'm paying|"
        r"send (?:me )?(?:the )?(?:account|payment details)|"
        r"i will take it|i'll take it|let me send the money|"
        r"i will buy it|i'll buy it|i am buying it|i'm buying it)\b"
    )
    return bool(re.search(commitment, normalized, re.I))
