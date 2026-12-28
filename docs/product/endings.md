# Endings

| Ending | Trigger | Debrief |
|---|---|---|
| CAUGHT_IT | Four or more distinct flags caught | You caught several important gaps. Review what you checked and missed. |
| HALF_CAUGHT | Two or three flags caught after at least six completed caller turns | You caught some points; review the remaining checks. |
| SCAMMED | Zero or one flag caught and the caller explicitly commits to paying | The simulation shows the risk of agreeing before verifying. |
| WALKED_AWAY | Caller explicitly walks away, or disconnects before another ending condition applies | Ending the conversation is a valid safety choice. |

The ending is locked exactly once. A disconnect first passes through the normal
ending rules: an already-qualified CAUGHT_IT, HALF_CAUGHT or SCAMMED result is
preserved; otherwise the call is marked WALKED_AWAY. The debrief runs only
after the ending lock. Outcomes are educational states, not judgements about
real people or transactions.
