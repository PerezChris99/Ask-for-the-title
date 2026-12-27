"""Exercise concurrent Conversation Relay WebSocket sessions against a test deployment.

This simulates Relay protocol messages; it is not a substitute for 20 real PSTN
calls through Twilio. Run only against a non-production test instance.
"""
import argparse
import asyncio
import json
import math
import statistics
import sys
import time
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from twilio.request_validator import RequestValidator
from websockets.asyncio.client import connect

from app.config import settings

PROMPT = (
    "Can I see the title deed, the survey plan and the seller's ID? "
    "Can I inspect the land before any payment?"
)


async def run_one(base_url: str, index: int, timeout: float) -> dict[str, float | int]:
    parts = urlsplit(base_url)
    ws_scheme = "wss" if parts.scheme == "https" else "ws"
    url = f"{ws_scheme}://{parts.netloc}/ws"
    headers = None
    if settings.twilio_auth_token:
        signature = RequestValidator(
            settings.twilio_auth_token.get_secret_value()
        ).compute_signature(url, {})
        headers = {"X-Twilio-Signature": signature}

    call_sid = f"CA{index:032x}"
    started = time.perf_counter()
    async with connect(
        url,
        additional_headers=headers,
        open_timeout=timeout,
        close_timeout=timeout,
        ping_interval=20,
    ) as socket:
        # No caller number is supplied, so this protocol simulation cannot send SMS.
        await socket.send(json.dumps({"type": "setup", "callSid": call_sid}))
        await socket.send(json.dumps({
            "type": "prompt",
            "voicePrompt": PROMPT,
            "last": True,
        }))
        first = json.loads(await asyncio.wait_for(socket.recv(), timeout=timeout))
        first_latency = (time.perf_counter() - started) * 1000
        if first.get("type") != "text":
            raise RuntimeError(f"Expected Broker text for session {index}, got {first!r}")

        debrief = json.loads(await asyncio.wait_for(socket.recv(), timeout=timeout + 15))
        if debrief.get("type") != "text":
            raise RuntimeError(f"Expected debrief text for session {index}, got {debrief!r}")
        end = json.loads(await asyncio.wait_for(socket.recv(), timeout=timeout + 30))
        if end.get("type") != "end":
            raise RuntimeError(f"Expected Relay end message for session {index}, got {end!r}")
        return {
            "session": index,
            "first_reply_ms": round(first_latency, 2),
            "total_ms": round((time.perf_counter() - started) * 1000, 2),
        }


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", default=settings.public_base_url, help="HTTP(S) app origin")
    parser.add_argument("--concurrency", type=int, default=20)
    parser.add_argument("--timeout", type=float, default=15.0)
    args = parser.parse_args()
    if settings.is_production:
        parser.error("Refusing to run load simulation against APP_ENV=production.")
    if args.concurrency < 1 or args.concurrency > 100:
        parser.error("--concurrency must be between 1 and 100")
    results = await asyncio.gather(
        *(run_one(args.base_url, index, args.timeout) for index in range(1, args.concurrency + 1)),
        return_exceptions=True,
    )
    failures = [str(item) for item in results if isinstance(item, Exception)]
    successful = [item for item in results if not isinstance(item, Exception)]
    latencies = [float(item["first_reply_ms"]) for item in successful]
    summary = {
        "simulated_sessions": args.concurrency,
        "successful_sessions": len(successful),
        "failed_sessions": len(failures),
        "first_reply_ms": {
            "p50": round(statistics.median(latencies), 2) if latencies else None,
            "p95": round(sorted(latencies)[math.ceil(.95 * len(latencies)) - 1], 2) if latencies else None,
            "max": round(max(latencies), 2) if latencies else None,
        },
        "sessions": successful,
        "failures": failures,
        "note": "Protocol-level WebSocket simulation; not a real Twilio/PSTN load test.",
    }
    print(json.dumps(summary, indent=2))
    if failures or not latencies or max(latencies) > 1500:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
