from fastapi.testclient import TestClient
from backend.app.main import app
client=TestClient(app)
def test_health():
 r=client.get("/api/health"); assert r.status_code==200 and r.json()["status"]=="ok"
def test_critical_incident():
 r=client.post("/api/analyze",json={"description":"Several people are trapped after a building collapse and one person is unconscious","location":"Central market, block A","incident_type":"Building collapse"})
 assert r.status_code==200; data=r.json(); assert data["triage"]["severity"]=="critical"; assert data["human_review_required"] is True; assert len(data["recommended_resources"])>=2
def test_validation():
 assert client.post("/api/analyze",json={"description":"short","location":"x"}).status_code==422

def test_incident_registry_create_list_and_update():
    analysis = client.post("/api/analyze", json={
        "description": "A fire is spreading near a small shop",
        "location": "Test registry location",
        "incident_type": "Fire",
    })
    assert analysis.status_code == 200
    created = client.post("/api/incidents", json={"result": analysis.json()})
    assert created.status_code == 201
    item = created.json()
    assert item["status"] == "Reported"
    assert item["result"]["incident"]["location"] == "Test registry location"

    listed = client.get("/api/incidents")
    assert listed.status_code == 200
    assert any(row["id"] == item["id"] for row in listed.json()["items"])

    updated = client.patch(f"/api/incidents/{item['id']}", json={"status": "Under review"})
    assert updated.status_code == 200
    assert updated.json()["status"] == "Under review"


def test_incident_registry_rejects_unknown_status():
    response = client.post("/api/incidents", json={
        "result": {"incident": {"location": "Test"}, "triage": {}},
        "status": "Dispatched",
    })
    assert response.status_code == 422


def test_incident_registry_returns_404_for_unknown_id():
    response = client.patch("/api/incidents/00000000-0000-0000-0000-000000000000", json={"status": "Resolved"})
    assert response.status_code == 404
