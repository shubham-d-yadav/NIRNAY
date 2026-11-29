from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.rate_limit import rate_limiter
from app.main import app


def test_two_browser_sessions_cannot_access_or_delete_each_other(monkeypatch):
    rate_limiter.reset()
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")

    session_a = {"X-Nirnay-Session": "browser-session-alpha-1234567890"}
    session_b = {"X-Nirnay-Session": "browser-session-beta-0987654321"}

    with TestClient(app) as client:
        # Session A creates an incident
        r_a = client.post(
            "/api/v1/incidents/start",
            headers=session_a,
            json={"text": "Mere account se 5000 UPI fraud ho gaya", "preferred_language": "hinglish"},
        )
        assert r_a.status_code == 200
        id_a = r_a.json()["incident_id"]

        # Session B creates a separate incident
        r_b = client.post(
            "/api/v1/incidents/start",
            headers=session_b,
            json={"text": "Mera phone bus me chori ho gaya", "preferred_language": "hinglish"},
        )
        assert r_b.status_code == 200
        id_b = r_b.json()["incident_id"]
        assert id_a != id_b

        # Session B MUST NOT see Session A in /history/all (nor without session header)
        hist_none = client.get("/api/v1/incidents/history/all")
        assert hist_none.status_code == 403

        hist_b = client.get("/api/v1/incidents/history/all", headers=session_b)
        assert hist_b.status_code == 200
        ids_b = [item["incident_id"] for item in hist_b.json()]
        assert id_b in ids_b
        assert id_a not in ids_b

        # Session B MUST NOT read, mutate, draft, briefing, or delete Session A by direct ID
        assert client.get(f"/api/v1/incidents/{id_a}", headers=session_b).status_code == 403
        assert client.get(f"/api/v1/incidents/{id_a}").status_code == 403
        assert client.get(f"/api/v1/incidents/{id_a}/briefing", headers=session_b).status_code == 403
        assert client.get(f"/api/v1/incidents/{id_a}/draft/bank_dispute", headers=session_b).status_code == 403
        assert client.post(f"/api/v1/incidents/{id_a}/next", headers=session_b).status_code == 403
        assert client.post(
            f"/api/v1/incidents/{id_a}/clarify",
            headers=session_b,
            json={"answer": "No"},
        ).status_code == 403
        assert client.post(
            f"/api/v1/incidents/{id_a}/detail",
            headers=session_b,
            json={"detail": "tamper"},
        ).status_code == 403
        assert client.post(
            f"/api/v1/incidents/{id_a}/correct",
            headers=session_b,
            json={"corrected_text": "tamper"},
        ).status_code == 403
        assert client.patch(
            f"/api/v1/incidents/{id_a}/facts",
            headers=session_b,
            json={"facts": {"tamper": "x"}},
        ).status_code == 403
        assert client.delete(f"/api/v1/incidents/{id_a}", headers=session_b).status_code == 403

        # Session B clearing history only removes Session B, leaving Session A untouched
        clr_b = client.delete("/api/v1/incidents/history/clear", headers=session_b)
        assert clr_b.status_code == 200
        assert client.get(f"/api/v1/incidents/{id_b}", headers=session_b).status_code == 404

        # Session A can still access its incident & draft normally
        get_a = client.get(f"/api/v1/incidents/{id_a}", headers=session_a)
        assert get_a.status_code == 200
        draft_a = client.get(f"/api/v1/incidents/{id_a}/draft/bank_dispute", headers=session_a)
        assert draft_a.status_code == 200
        assert "bank dispute" in draft_a.json()["title"].lower()

        # Session A deleting its own incident works cleanly
        del_a = client.delete(f"/api/v1/incidents/{id_a}", headers=session_a)
        assert del_a.status_code == 200
        assert client.get(f"/api/v1/incidents/{id_a}", headers=session_a).status_code == 404


def test_two_separate_testclient_browsers_with_auto_cookies_are_isolated(monkeypatch):
    rate_limiter.reset()
    monkeypatch.setattr(settings, "GEMINI_API_KEY", "")

    with TestClient(app) as browser_a, TestClient(app) as browser_b:
        r_a = browser_a.post("/api/v1/incidents/start", json={"text": "Bike accident hua hai"})
        assert r_a.status_code == 200
        id_a = r_a.json()["incident_id"]

        r_b = browser_b.post("/api/v1/incidents/start", json={"text": "Mera phone chori ho gaya"})
        assert r_b.status_code == 200
        id_b = r_b.json()["incident_id"]

        # Browser A can read its own incident via its cookie
        assert browser_a.get(f"/api/v1/incidents/{id_a}").status_code == 200
        # Browser B cannot see Browser A in history, read by ID, get draft, or delete
        b_hist_ids = [item["incident_id"] for item in browser_b.get("/api/v1/incidents/history/all").json()]
        assert id_b in b_hist_ids
        assert id_a not in b_hist_ids
        assert browser_b.get(f"/api/v1/incidents/{id_a}").status_code == 403
        assert browser_b.get(f"/api/v1/incidents/{id_a}/draft/police_report").status_code == 403
        assert browser_b.delete(f"/api/v1/incidents/{id_a}").status_code == 403

        # Cleanup
        assert browser_a.delete(f"/api/v1/incidents/{id_a}").status_code == 200
        assert browser_b.delete(f"/api/v1/incidents/{id_b}").status_code == 200

