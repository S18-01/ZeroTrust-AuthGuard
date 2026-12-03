import httpx
from getpass import getpass
from pathlib import Path
import re

username = "authguard-admin"
password = getpass("Enter your current Keycloak admin password: ")

response = httpx.post(
    "http://localhost:8090/realms/master/protocol/openid-connect/token",
    data={
        "grant_type": "password",
        "client_id": "admin-cli",
        "username": username,
        "password": password,
    },
    timeout=30,
)

if response.status_code != 200:
    print("Authentication failed:", response.status_code)
    raise SystemExit(1)

path = Path(".env")
content = path.read_text(encoding="utf-8-sig")

for key, value in {
    "KC_BOOTSTRAP_ADMIN_USERNAME": username,
    "KC_BOOTSTRAP_ADMIN_PASSWORD": password,
}.items():
    content = re.sub(
        rf"^{key}=.*$",
        lambda _: f"{key}={value}",
        content,
        flags=re.MULTILINE,
    )

path.write_text(content, encoding="utf-8")

print("[OK] Administrator authentication verified")
print("[OK] Environment credentials updated")
