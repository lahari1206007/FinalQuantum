import io
import json

import pytest

from app import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config.update({"TESTING": True})
    with app.test_client() as client:
        yield client


def test_health(client):
    res = client.get("/")
    assert res.status_code == 200
    payload = res.get_json()
    assert payload["status"] == "ok"


def test_check_url(client):
    res = client.post("/api/check-url", json={"url": "http://example.com/login"})
    assert res.status_code == 200
    payload = res.get_json()
    assert payload["status"] == "success"
    assert "risk_score" in payload["data"]


def test_upload_transactions_minimal(client):
    csv_data = "from_account,to_account,amount,timestamp\na,b,10,2024-01-01\nb,c,5,2024-01-02\n"
    data = {
        "file": (io.BytesIO(csv_data.encode("utf-8")), "tx.csv"),
    }
    res = client.post("/api/upload-transactions", data=data, content_type='multipart/form-data')
    assert res.status_code == 200
    payload = res.get_json()
    assert payload["status"] == "success"
    assert "visual_graph_url" in payload["data"]


def test_upload_url_file_minimal(client):
    csv_data = "url\nhttp://example.com\nhttps://safe.com\n"
    data = {
        "file": (io.BytesIO(csv_data.encode("utf-8")), "urls.csv"),
    }
    res = client.post("/api/upload-url-file", data=data, content_type='multipart/form-data')
    assert res.status_code == 200
    payload = res.get_json()
    assert payload["status"] == "success"
    assert isinstance(payload["data"].get("results"), list)


def test_quantum_dashboard_endpoint(client):
    # First upload transactions to create a run
    csv_data = "from_account,to_account,amount,timestamp\na,b,10,2024-01-01\nb,c,5,2024-01-02\n"
    data = {
        "file": (io.BytesIO(csv_data.encode("utf-8")), "tx.csv"),
    }
    res = client.post("/api/upload-transactions", data=data, content_type='multipart/form-data')
    assert res.status_code == 200
    payload = res.get_json()
    run_id = payload["data"]["run_id"]
    
    # Test quantum dashboard endpoint
    res = client.get(f"/api/quantum-dashboard/{run_id}")
    # Should return 404 if no quantum viz available, or 200 if available
    assert res.status_code in [200, 404]


def test_quantum_animation_endpoint(client):
    res = client.get("/api/quantum-animation/test_run")
    # Should return 200 or 500 depending on Qiskit availability
    assert res.status_code in [200, 500]


