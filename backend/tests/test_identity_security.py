from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.core.security import get_current_user

client = TestClient(app)

ROLES = {
    "employee": "employee",
    "security": "security-analyst",
    "admin": "identity-admin",
    "risk": "risk-reviewer",
    "audit": "auditor",
}


def test_missing_token():
    response = client.get("/api/v1/identity/me")
    assert response.status_code == 401


def test_invalid_token():
    response = client.get(
        "/api/v1/identity/me",
        headers={"Authorization": "Bearer invalid-token"},
    )
    assert response.status_code == 401


def test_protected_endpoints_without_authentication():
    for endpoint in ROLES:
        response = client.get(
            f"/api/v1/identity/{endpoint}"
        )
        assert response.status_code == 401


def test_role_authorization_matrix():

    for current_role in ROLES.values():

        app.dependency_overrides[get_current_user] = (
            lambda role=current_role: {
                "id": "test-user",
                "username": "test-user",
                "roles": [role],
            }
        )

        try:
            for endpoint, required_role in ROLES.items():

                response = client.get(
                    f"/api/v1/identity/{endpoint}"
                )

                expected = (
                    200 if current_role == required_role
                    else 403
                )

                assert response.status_code == expected, (
                    f"{current_role} -> {endpoint}: "
                    f"Expected {expected}, "
                    f"received {response.status_code}"
                )

        finally:
            app.dependency_overrides.clear()
