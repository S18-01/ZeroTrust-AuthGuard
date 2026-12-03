import httpx
from dotenv import dotenv_values

env = dotenv_values(".env")
base = "http://localhost:8090"

with httpx.Client(timeout=30) as client:
    response = client.post(
        f"{base}/realms/master/protocol/openid-connect/token",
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

    url = f"{base}/admin/realms/authguard"

    for action in [
        "webauthn-register",
        "webauthn-register-passwordless"
    ]:
        response = client.get(
            f"{url}/authentication/required-actions/{action}"
        )
        response.raise_for_status()

        config = response.json()
        config["enabled"] = True
        config["defaultAction"] = False

        client.put(
            f"{url}/authentication/required-actions/{action}",
            json=config,
        ).raise_for_status()

        print(f"[OK] Enabled: {action}")

    print("[OK] WebAuthn registration enabled")
