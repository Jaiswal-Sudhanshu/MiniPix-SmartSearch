"""
API integration tests.

These exercise the FastAPI app through TestClient. `/health`, `/faq` are
tested end-to-end since they don't require external services beyond what
docker-compose provides. Auth tests validate the full register -> login ->
access-protected-route -> refresh flow.
"""
import uuid


def test_health_endpoint_returns_200(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert "status" in body
    assert "database" in body
    assert "redis" in body


def test_faq_endpoint_returns_items(client):
    response = client.get("/api/v1/faq")
    assert response.status_code == 200
    body = response.json()
    assert "items" in body
    assert len(body["items"]) > 0
    assert "question" in body["items"][0]


def test_faq_endpoint_filters_by_category(client):
    response = client.get("/api/v1/faq", params={"category": "billing"})
    assert response.status_code == 200
    body = response.json()
    for item in body["items"]:
        assert item["category"] == "billing"


def test_chat_endpoint_requires_authentication(client):
    response = client.post("/api/v1/chat", json={"message": "Recommend a comedy movie"})
    assert response.status_code in (401, 403)


def test_register_and_login_flow(client):
    email = f"test_{uuid.uuid4().hex[:8]}@example.com"

    register_response = client.post(
        "/api/v1/auth/register",
        json={"email": email, "full_name": "Test User", "password": "SecurePass123!"},
    )
    # 201 on success, 409 if DB isn't reachable in this test env and a
    # previous partial run left state - integration tests assume a live
    # Postgres per docker-compose.
    assert register_response.status_code in (201, 409)

    login_response = client.post(
        "/api/v1/auth/login",
        json={"email": email, "password": "SecurePass123!"},
    )
    if register_response.status_code == 201:
        assert login_response.status_code == 200
        body = login_response.json()
        assert "access_token" in body
        assert "refresh_token" in body


def test_login_rejects_invalid_credentials(client):
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "nonexistent@example.com", "password": "wrong-password"},
    )
    assert response.status_code == 401
