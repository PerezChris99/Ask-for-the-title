# Twilio Voice AI Hackathon — Track 2 requirements

**Official event:** https://twilio.devpost.com/
**Track:** Track 2 — The Voice-First NPC
**Official rules:** https://twilio.devpost.com/rules
**Schedule:** https://twilio.devpost.com/details/dates

This is a working checklist for this project. The official rules and
submission form take precedence if Devpost updates them.

## What Track 2 requires

Build a real-time, interactive voice experience in which a distinct persona,
character or fictional entity comes to life over a phone call and reacts to
what the caller says. It must use a supported Twilio voice stack and an AI
backend. The listed platform choices are:

- Twilio Conversation Relay.
- Twilio Agent Connect (recommended by the event).
- Twilio Media Streams.
- Elastic SIP Trunking.

Ask for the Title uses Programmable Voice and Conversation Relay, with a
FastAPI backend and Google Gemini.

Entrants must meet the event's eligibility terms (including being at least the
age of majority where they live) and have an eligible Twilio account. A project
must be newly created during the event submission period or be significantly
modified after the period begins on December 1, 2026. If it existed earlier,
the Devpost description must explain the substantial changes made during the
hackathon. Use third-party SDKs, APIs, assets and media only with the rights and
permissions required by their licences and terms.

## Submission checklist

| Requirement | What the entrant must provide | Project status |
|---|---|---|
| Working project | A functioning voice agent that behaves as described and shown in the demo. | Application code and automated tests exist; real PSTN deployment and acceptance call are still outstanding. |
| Text description | Explain what it does, who it is for and how Twilio is used. | Covered by the root README; use it as the factual source for the Devpost description. |
| Public source repository | Public Git repository with necessary code, assets, instructions and an open-source license visible on the repository page. | Repository is public; MIT LICENSE is at root. |
| Demo video | Less than three minutes; show the project running on the intended device; public on YouTube; link included in Devpost. | Not recorded or uploaded yet. |
| Phone access | Provide the project phone number, or an outbound-call trigger/link to let judges test it. | No live number or hosted call trigger is configured yet. |
| Testing access | Give judges working access free of charge and without restrictions through the judging period. Include login credentials if a web app is private. | Requires the live deployment, phone access and any judge credentials before submission. |
| Architecture diagram | Optional. | README includes a Mermaid architecture diagram. |
| Language | All submission materials must be in English, or be accompanied by English translations. | README, documentation and UI are in English. |

The submitted project must run consistently on its intended platform and
function as described in the text and video. A local WebSocket simulation or
green CI workflow does not replace the live phone number / outbound call
trigger required for judging.

## Demo video requirements

The video must be publicly accessible on YouTube and remain under three
minutes. Show a live call working in the first 10–15 seconds. The video should
show the real project on its intended device, not a slide-only walkthrough.
Avoid copyrighted music or third-party material without permission.

Suggested sequence:

1. **Live call (first 10–15 seconds):** The Broker gives the Namugongo pitch.
2. **Caller interaction:** Ask a meaningful question and interrupt naturally.
3. **Outcome:** Show one complete ending and the separate spoken debrief.
4. **SMS:** Show an actual message arriving on a handset.
5. **System picture:** Briefly explain Conversation Relay, FastAPI, deterministic
   scoring, Gemini, Redis, PostgreSQL and Twilio Messaging.
6. **Close:** State the audience and the safety lesson.

Do not display fabricated calls, phone numbers, deliveries, performance
numbers, land-fraud statistics or user-impact figures.

## Judging process and criteria

The official rules describe a two-stage process:

1. **Stage One — pass/fail:** The project must fit the theme and reasonably use
   the required Twilio API/SDK.
2. **Stage Two — five equally weighted criteria:**

| Criterion | What the judges assess | Evidence this project should show |
|---|---|---|
| Technological Implementation | Supported Twilio stack, real-time speech, interruptions, latency, non-trivial working code and AI integration. | Live Conversation Relay call, caller barge-in, resilient backend, Gemini-powered character. |
| Design | Natural call, coherent turn-taking, suitable voice and graceful error handling. | A believable Broker, clear scenario, helpful debrief, robust fallback. |
| Potential Impact | A real problem and a specific audience; an experience worth calling back to. | Practice for first-time land buyers in Uganda; a checklist the caller can reuse. |
| Innovation / Idea | Originality beyond a standard support bot or phone chatbot. | A role-play where the caller has to question a persistent fictional broker and learn by doing. |
| Presentation | Clear working end-to-end demo and explanation of who it serves and how Twilio powers it. | A concise live call, ending, real SMS and architecture explanation. |

## Official schedule

The published Devpost schedule currently lists:

- **Submission period:** December 1, 2026, 9:00 AM Pacific Time to January 25,
  2027, 5:00 PM Pacific Time.
- **Judging period:** February 4–16, 2027.
- **Winner announcement:** February 19, 2027, 2:00 PM Pacific Time.

Always re-check the official dates page before submitting, because the
organiser's page is authoritative.

## Final pre-submit checklist

- [ ] Deploy the application and verify /readyz is healthy.
- [ ] Complete a real inbound call from a phone outside the development machine.
- [ ] Confirm the Broker reacts to the caller, interruptions and completed turns.
- [ ] Exercise all four endings with their real decision conditions.
- [ ] Hear the spoken debrief after each ending.
- [ ] Verify real SMS handset delivery and signed status callback.
- [ ] Provide the live phone number or an outbound-call trigger.
- [ ] Make testing available to judges without charge or access restrictions
      through the end of the judging period.
- [ ] Record and publish a public YouTube demo under three minutes.
- [ ] Update the Devpost project description and attach the video and phone
      number / trigger.
- [ ] Check the repository is public and the MIT licence is visible.
- [ ] Remove sample credentials, fake metrics and placeholder values from
      submission materials.
