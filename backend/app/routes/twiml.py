"""Twilio voice webhook and Conversation Relay TwiML."""
from html import escape

from fastapi import APIRouter, Request
from fastapi.responses import Response

from app.config import settings
from app.middleware.twilio_signature import validate_http_request
from app.rate_limiter import limiter

router = APIRouter(tags=["twilio"])


@router.post("/twiml")
@limiter.limit("60/minute")
async def incoming_call(request: Request) -> Response:
    form = await request.form()
    if not await validate_http_request(request, form):
        return Response("Invalid Twilio signature", status_code=403, media_type="text/plain")

    base = settings.public_base_url
    ws_scheme = "wss" if base.startswith("https://") else "ws"
    ws_host = base.split("://", 1)[1]
    ws_url = f"{ws_scheme}://{ws_host}/ws"
    action_url = f"{base}/voice/action"
    greeting = escape(
        "Hello, my friend. I have a plot in Namugongo. Fifty by a hundred. Five million. Today only."
    )
    xml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        "<Response>"
        f'<Connect action="{escape(action_url, quote=True)}">'
        f'<ConversationRelay url="{escape(ws_url, quote=True)}" '
        f'welcomeGreeting="{greeting}" interruptible="speech" '
        'applicationReconnect="true" turnDetection="true">'
        '<Parameter name="scenario" value="namugongo-land-broker"/>'
        "</ConversationRelay>"
        "</Connect>"
        "</Response>"
    )
    return Response(content=xml, media_type="application/xml")


@router.post("/voice/action")
@limiter.limit("60/minute")
async def conversation_ended(request: Request) -> Response:
    form = await request.form()
    if not await validate_http_request(request, form):
        return Response("Invalid Twilio signature", status_code=403, media_type="text/plain")
    return Response(
        '<?xml version="1.0" encoding="UTF-8"?><Response><Hangup/></Response>',
        media_type="application/xml",
    )
