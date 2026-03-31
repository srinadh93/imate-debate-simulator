import os
import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_health_endpoint():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_policy_endpoint():
    res = client.get("/policies/USA")
    assert res.status_code == 200
    data = res.json()
    assert data["country"] == "USA"


def test_debate_endpoint_default():
    payload = {"topic": "renewable energy investments", "rounds": 1}
    res = client.post("/debate/start", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["topic"] == payload["topic"]
    assert len(data["transcript"]) == 3
    assert all("agent" in m and "message" in m for m in data["transcript"])


def test_debate_endpoint_invalid_rounds():
    res = client.post("/debate/start", json={"topic": "x", "rounds": 0})
    assert res.status_code == 400
