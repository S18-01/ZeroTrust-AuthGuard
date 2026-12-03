import os
import httpx
from dotenv import load_dotenv

load_dotenv(".env", override=True)

BASE = "http://127.0.0.1:8090"
REALM = "authguard"

with httpx.Client(timeout=30) as client:
    response = client.post(
        f"{BASE}/realms/master/protocol/openid-connect/token",
        data={
            "grant_type": "password",
            "client_id": "admin-cli",
            "username": os.environ["KC_BOOTSTRAP_ADMIN_USERNAME"],
            "password": os.environ["KC_BOOTSTRAP_ADMIN_PASSWORD"],
        },
    )
    response.raise_for_status()

    client.headers.update({
        "Authorization": f"Bearer {response.json()['access_token']}"
    })

    admin = f"{BASE}/admin/realms"

    realm_config = {
        "realm": REALM,
        "displayName": "ZeroTrust-AuthGuard Enterprise",
        "enabled": True,
        "registrationAllowed": False,
        "resetPasswordAllowed": True,
        "rememberMe": False,
        "loginWithEmailAllowed": True,
        "duplicateEmailsAllowed": False,
        "bruteForceProtected": True,
        "permanentLockout": False,
        "failureFactor": 5,
        "waitIncrementSeconds": 60,
        "maxFailureWaitSeconds": 900,
        "accessTokenLifespan": 300,
        "ssoSessionIdleTimeout": 900,
        "ssoSessionMaxLifespan": 28800,
        "revokeRefreshToken": True,
        "refreshTokenMaxReuse": 0,
        "eventsEnabled": True,
        "eventsExpiration": 604800,
        "adminEventsEnabled": True,
        "adminEventsDetailsEnabled": False,
        "passwordPolicy": (
            "length(12) and upperCase(1) and "
            "lowerCase(1) and digits(1) and specialChars(1)"
        ),
        "otpPolicyType": "totp",
        "otpPolicyAlgorithm": "HmacSHA1",
        "otpPolicyLookAheadWindow": 1,
        "otpPolicyInitialCounter": 0,
        "otpPolicyDigits": 6,
        "otpPolicyPeriod": 30,
        "webAuthnPolicyRpEntityName": "ZeroTrust-AuthGuard",
        "webAuthnPolicyPasswordlessRpEntityName": "ZeroTrust-AuthGuard",
        "webAuthnPolicyPasswordlessUserVerificationRequirement": "required",
    }

    existing = client.get(f"{admin}/{REALM}")

    if existing.status_code == 404:
        client.post(admin, json=realm_config).raise_for_status()
        print("[OK] Enterprise realm created")
    else:
        existing.raise_for_status()
        client.put(
            f"{admin}/{REALM}", json=realm_config
        ).raise_for_status()
        print("[OK] Enterprise realm updated")

    realm_url = f"{admin}/{REALM}"

    roles = {
        "employee": "Standard enterprise employee",
        "security-analyst": "Identity fraud investigator",
        "identity-admin": "Identity lifecycle administrator",
        "risk-reviewer": "Risk adjudication reviewer",
        "auditor": "Read-only security audit access",
    }

    for name, description in roles.items():
        result = client.get(f"{realm_url}/roles/{name}")
        if result.status_code == 404:
            client.post(
                f"{realm_url}/roles",
                json={"name": name, "description": description},
            ).raise_for_status()
        else:
            result.raise_for_status()
        print(f"[OK] Role: {name}")

    clients = [
        {
            "clientId": "authguard-dashboard",
            "name": "AuthGuard Dashboard",
            "enabled": True,
            "protocol": "openid-connect",
            "publicClient": True,
            "standardFlowEnabled": True,
            "directAccessGrantsEnabled": False,
            "implicitFlowEnabled": False,
            "serviceAccountsEnabled": False,
            "redirectUris": [
                "http://localhost:3010/callback"
            ],
            "webOrigins": ["http://localhost:3010"],
            "attributes": {
                "pkce.code.challenge.method": "S256",
                "post.logout.redirect.uris": "http://localhost:3010/"
            },
            "protocolMappers": [
                {
                    "name": "authguard-api-audience",
                    "protocol": "openid-connect",
                    "protocolMapper": "oidc-audience-mapper",
                    "config": {
                        "included.custom.audience": "authguard-api",
                        "access.token.claim": "true",
                        "id.token.claim": "false"
                    }
                }
            ]
        },
        {
            "clientId": "authguard-saml",
            "name": "Enterprise SAML Application",
            "enabled": True,
            "protocol": "saml",
            "redirectUris": [
                "http://localhost:8025/saml/acs"
            ],
            "attributes": {
                "saml.assertion.signature": "true",
                "saml.server.signature": "true",
                "saml.client.signature": "true",
                "saml.signature.algorithm": "RSA_SHA256",
                "saml_assertion_consumer_url_post": (
                    "http://localhost:8025/saml/acs"
                )
            }
        }
    ]

    for config in clients:
        result = client.get(
            f"{realm_url}/clients",
            params={"clientId": config["clientId"]}
        )
        result.raise_for_status()

        matches = [
            item for item in result.json()
            if item["clientId"] == config["clientId"]
        ]

        if not matches:
            client.post(
                f"{realm_url}/clients", json=config
            ).raise_for_status()
        else:
            client.put(
                f"{realm_url}/clients/{matches[0]['id']}",
                json=config
            ).raise_for_status()

        print(f"[OK] Client: {config['clientId']}")

    print("\nEnterprise IAM configuration completed.")

