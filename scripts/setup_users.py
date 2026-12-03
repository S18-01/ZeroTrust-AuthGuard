import secrets
import httpx
from dotenv import dotenv_values
from pathlib import Path

env = dotenv_values(".env")
BASE = "http://localhost:8090"
REALM = "authguard"

users = [
    ("employee01", "Enterprise", "Employee", "employee"),
    ("analyst01", "Security", "Analyst", "security-analyst"),
    ("identityadmin01", "Identity", "Administrator", "identity-admin"),
    ("reviewer01", "Risk", "Reviewer", "risk-reviewer"),
    ("auditor01", "Security", "Auditor", "auditor"),
]

with httpx.Client(timeout=30) as client:
    response = client.post(
        f"{BASE}/realms/master/protocol/openid-connect/token",
        data={
            "grant_type": "password",
            "client_id": "admin-cli",
            "username": env["KC_BOOTSTRAP_ADMIN_USERNAME"],
            "password": env["KC_BOOTSTRAP_ADMIN_PASSWORD"],
        },
    )
    response.raise_for_status()

    client.headers.update({
        "Authorization": f"Bearer {response.json()['access_token']}"
    })

    url = f"{BASE}/admin/realms/{REALM}"
    credentials = {}

    for username, first, last, role in users:

        response = client.get(
            f"{url}/users",
            params={"username": username, "exact": "true"},
        )
        response.raise_for_status()
        matches = response.json()

        if not matches:
            password = "Aa1!" + secrets.token_hex(16)

            response = client.post(
                f"{url}/users",
                json={
                    "username": username,
                    "firstName": first,
                    "lastName": last,
                    "email": f"{username}@authguard.example",
                    "emailVerified": True,
                    "enabled": True,
                    "requiredActions": ["CONFIGURE_TOTP"],
                    "credentials": [{
                        "type": "password",
                        "value": password,
                        "temporary": False,
                    }],
                },
            )
            response.raise_for_status()
            credentials[username] = password

            response = client.get(
                f"{url}/users",
                params={"username": username, "exact": "true"},
            )
            response.raise_for_status()
            matches = response.json()

        user_id = matches[0]["id"]

        response = client.get(f"{url}/roles/{role}")
        response.raise_for_status()

        client.post(
            f"{url}/users/{user_id}/role-mappings/realm",
            json=[response.json()],
        ).raise_for_status()

        print(f"[OK] {username} -> {role}")

    if credentials:
        with Path(".env.test-users").open("a", encoding="utf-8") as file:
            for username, password in credentials.items():
                file.write(f"{username}={password}\n")

    print("[OK] Enterprise test identities configured")
    print("[OK] TOTP enrollment required for newly created users")
