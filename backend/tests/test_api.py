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
