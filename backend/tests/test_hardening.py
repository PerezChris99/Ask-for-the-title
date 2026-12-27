from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint_sets_baseline_security_headers():
    with TestClient(app) as client:
        response = client.get("/healthz")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"
    assert response.headers["referrer-policy"] == "strict-origin-when-cross-origin"
    assert "frame-ancestors 'none'" in response.headers["content-security-policy"]


def test_twiml_returns_conversation_relay_xml_in_local_development():
    with TestClient(app) as client:
        response = client.post(
            "/twiml",
            data={
                "CallSid": "CA-local-simulation",
                "From": "+256700000001",
                "To": "+10000000000",
            },
        )
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("application/xml")
    assert "<ConversationRelay" in response.text
    assert "applicationReconnect=&quot;true&quot;" not in response.text
    assert 'applicationReconnect="true"' in response.text
    assert 'turnDetection="true"' in response.text
