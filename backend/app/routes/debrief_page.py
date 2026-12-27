"""Public debrief SPA entrypoint; no private call records are exposed."""

from pathlib import Path

from fastapi import APIRouter
from fastapi.responses import FileResponse, HTMLResponse

from app.schemas.session import EndingCode

router = APIRouter(tags=["debrief"])
STATIC_DIR = Path(__file__).resolve().parents[1] / "static"
INDEX_FILE = STATIC_DIR / "index.html"


@router.get("/debrief")
async def debrief_page(ending: EndingCode = EndingCode.WALKED_AWAY):
    if INDEX_FILE.is_file():
        return FileResponse(INDEX_FILE)
    return HTMLResponse(
        "<!doctype html><html lang='en'><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>Ask for the Title</title><body><main>"
        f"<h1>Ask for the Title</h1><p>Your call ended: {ending.value}.</p>"
        "<p>Ask for the title first. Then the survey. Then the seller's ID.</p>"
        "</main></body></html>"
    )
