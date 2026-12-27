# Conversation and scoring flow

```mermaid
flowchart TD
    A[Incoming call] --> B[Twilio /twiml]
    B --> C[Conversation Relay WebSocket]
    C --> D[setup: restore Redis session]
    D --> E[Caller speaks]
    E --> F{prompt last = true?}
    F -- no --> E
    F -- yes --> G[Deterministic eight-flag classifier]
    G --> H[Persist caller turn and evidence]
    H --> I[Gemini Broker response]
    I --> J{Ending rule met?}
    J -- no --> E
    J -- yes --> K[Lock one ending]
    K --> L[Separate Gemini debrief]
    L --> M[Persist ending and debrief]
    M --> N[Submit idempotent SMS]
    N --> O[Send debrief text to caller]
    O --> P[Conversation Relay end]
    P --> Q[Twilio action callback / Hangup]
```

The Broker service receives only the recent spoken conversation, never the
scoring flags or ending. The deterministic classifier receives only the
caller's completed recognised text. The debrief service receives the locked
ending and the list of caught/missed checks.

## Endings

| Code | Rule |
|---|---|
| `CAUGHT_IT` | Four or more distinct checks caught |
| `HALF_CAUGHT` | Two or three checks caught after at least six caller turns |
| `SCAMMED` | Zero or one check caught and caller explicitly agrees to pay |
| `WALKED_AWAY` | Caller explicitly ends the conversation |

A call may disconnect before an ending is selected. The server then records
`WALKED_AWAY` so the call still receives an out-of-character debrief and the
SMS checklist when the caller number is available.
