from fastapi.testclient import TestClient
from main import app

api= TestClient(app)

def test_home():
    r= api.get("/")
    assert r.status_code== 200
    assert r.json()["message"] == "Hello! The review API is running."

def test_history_is_a_list():
    r= api.get("/history")
    assert r.status_code==200
    assert isinstance(r.json(), list)

def test_analyze_rejects_bad_body():
    r= api.post("/analyze", json={"review": "wrong field"})
    assert r.status_code == 422