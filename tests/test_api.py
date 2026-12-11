import pytest

from app.main import create_app


@pytest.fixture()
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_health(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json() == {"status": "ok"}


def test_index_page(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "Árajánlat-kalkulátor".encode() in r.data


def test_version_endpoint(client):
    assert "version" in client.get("/api/version").get_json()


def test_quote_ok(client):
    r = client.post("/api/quote", json={
        "items": [{"unit_price": 10000, "quantity": 2}]})
    assert r.status_code == 200
    assert r.get_json()["gross"] == 25400


def test_quote_validation_error(client):
    r = client.post("/api/quote", json={"items": []})
    assert r.status_code == 400
    assert "error" in r.get_json()


def test_quote_invalid_json(client):
    r = client.post("/api/quote", data="nem json",
                    content_type="application/json")
    assert r.status_code == 400
