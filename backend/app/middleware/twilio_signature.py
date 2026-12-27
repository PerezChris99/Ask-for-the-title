"""Twilio signature verification for HTTP webhooks and WebSocket handshakes."""
from collections.abc import Mapping
from urllib.parse import urlencode

from twilio.request_validator import RequestValidator
from starlette.requests import Request
from starlette.websockets import WebSocket

from app.config import settings


def _external_url(path: str, query: str = "", websocket: bool = False) -> str:
    base = settings.public_base_url
    if websocket:
        base = base.replace("https://", "wss://", 1).replace("http://", "ws://", 1)
    url = f"{base}{path}"
    return f"{url}?{query}" if query else url


def validate_twilio_signature(url: str, params: Mapping[str, object], signature: str | None) -> bool:
    if not settings.twilio_auth_token:
        return not settings.is_production
    if not signature:
        return False
    validator = RequestValidator(settings.twilio_auth_token.get_secret_value())
    return validator.validate(url, dict(params), signature)


async def validate_http_request(request: Request, params: Mapping[str, object]) -> bool:
    signature = request.headers.get("X-Twilio-Signature")
    url = _external_url(request.url.path, request.url.query)
    return validate_twilio_signature(url, params, signature)


def validate_websocket_handshake(websocket: WebSocket) -> bool:
    signature = websocket.headers.get("x-twilio-signature")
    url = _external_url("/ws", websocket.url.query, websocket=True)
    return validate_twilio_signature(url, {}, signature)
