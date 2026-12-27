import json
import pytest

from pathlib import Path
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from app.main import app
from app.database import Base, get_db
from app.auth import ADMIN_USERNAME, ADMIN_PASSWORD


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )
    Base.metadata.create_all(engine)

    def get_test_db():
        with Session(engine) as db:
            yield db

    app.dependency_overrides[get_db] = get_test_db
    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        engine.dispose()
        
        
        
def authorize(client):
    response = client.post(
        "/token",
        json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD
        }
    )
    assert response.status_code == 200
    
    token = response.json()["access_token"]
    client.headers["Authorization"] = f"Bearer {token}"
    
    
def test_info(client):
    response = client.get("/info")
    assert response.status_code == 200

    data = response.json()
    assert data["name"] == "Network Anomaly Detection"
    assert data["model"] == "KNN"
    assert data["description"] != ""
    
    
def test_invalid_input(client):
    response = client.post("/forward", json={})
    assert response.status_code == 422
    
    
def test_unauthorized(client):
    response = client.get("/history")
    assert response.status_code == 401
    
    response = client.delete(
        "/history",
        params={"prediction_id": 1}
    )
    assert response.status_code == 401
    

def test_normal_prediction(client):
    with open(ROOT / "example_request.json") as file:
        data = json.load(file)

    response = client.post("/forward", json=data)
    assert response.status_code == 200
    
    result = response.json()
    assert result["prediction"] == 0
    assert result["traffic_type"] == "normal"
    assert result["attack_probability"] < result["threshold"]
    

def test_attack_prediction(client):
    with open(ROOT / "example_attack.json") as file:
        data = json.load(file)

    response = client.post("/forward", json=data)
    assert response.status_code == 200
    
    result = response.json()
    assert result["prediction"] == 1
    assert result["traffic_type"] == "attack"
    assert result["attack_probability"] >= result["threshold"]
    
    


def test_invalid_login(client):
    response = client.post(
        "/token",
        json={
            "username": ADMIN_USERNAME,
            "password": ADMIN_PASSWORD + "_wrong"
        }
    )
    assert response.status_code == 401
    
    
def test_history(client):
    with open(ROOT / "example_request.json") as file:
        data = json.load(file)

    response = client.post("/forward", json=data)
    assert response.status_code == 200
    
    authorize(client)
    response = client.get("/history")
    assert response.status_code == 200
    
    history = response.json()
    assert len(history) == 1
    assert history[0]["prediction"] == 0
    assert history[0]["model_version"] == "knn-v1"
    

def test_filter_pagination(client):
    for filename in ["example_request.json", "example_attack.json"]:
        with open(ROOT / filename) as file:
            data = json.load(file)

        response = client.post("/forward", json=data)
        assert response.status_code == 200

    authorize(client)
    response = client.get(
        "/history",
        params={"prediction": 1}
    )
    assert response.status_code == 200
    history = response.json()
    assert len(history) == 1
    assert history[0]["prediction"] == 1

    response = client.get(
        "/history",
        params={"limit": 1, "offset": 1}
    )
    assert response.status_code == 200
    history = response.json()
    assert len(history) == 1
    assert history[0]["prediction"] == 0
    
    
def test_delete_history(client):
    with open(ROOT / "example_request.json") as file:
        data = json.load(file)

    response = client.post("/forward", json=data)
    assert response.status_code == 200

    authorize(client)
    response = client.get("/history")
    assert response.status_code == 200
    
    prediction_id = response.json()[0]["id"]
    response = client.delete(
        "/history",
        params={"prediction_id": prediction_id}
    )
    assert response.status_code == 200
    assert response.json()["deleted_id"] == prediction_id

    response = client.get("/history")
    assert response.json() == []

    response = client.delete(
        "/history",
        params={"prediction_id": prediction_id}
    )
    assert response.status_code == 404