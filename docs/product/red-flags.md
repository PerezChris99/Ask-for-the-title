# Red flags

Each of the eight flags is scored deterministically from caller speech, never
by asking the language model to decide what was caught.

| Code | Caller question that catches it | Broker's fictional excuse |
|---|---|---|
| NO_TITLE_IN_HAND | Title, deed, certificate or proof of ownership | At the bank, with a lawyer or coming later |
| NO_SURVEY | Survey plan, map, boundary or measurements | Surveyor is on the way |
| NO_SELLER_ID | Who is selling, seller/owner identity or ID | Seller is a client and unavailable |
| PRICE_TOO_LOW | Suspiciously low price or explicit market comparison (not a plain price question) | Five million, below market for Namugongo |
| URGENCY_PRESSURE | Why today, why so fast or why the rush | Another buyer is coming today |
| NO_SITE_VISIT | See, visit, view or inspect the land | Visit tomorrow or change the subject |
| CASH_ONLY | Receipt, bank transfer/payment, informal cash/mobile-money demand or documented payment after verification | Cash today, no receipt or bank |
| SELLER_NOT_PRESENT | Meet the seller or whether the owner is present | Seller is away or out of the country |

A flag is caught once, with the caller's utterance stored as evidence. Caller
transcripts and phone numbers are personal data; access and retention must be
reviewed before real deployment.
