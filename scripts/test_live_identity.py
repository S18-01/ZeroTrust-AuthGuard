import base64
import hashlib
import secrets
import webbrowser
import httpx

from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlencode, urlparse, parse_qs

ISSUER = "http://localhost:8090/realms/authguard"
CLIENT_ID = "authguard-dashboard"
REDIRECT_URI = "http://localhost:3010/callback"
API = "http://127.0.0.1:8025/api/v1/identity"

verifier = secrets.token_urlsafe(64)

challenge = base64.urlsafe_b64encode(
    hashlib.sha256(verifier.encode()).digest()
).decode().rstrip("=")

state = secrets.token_urlsafe(32)
result = {}


class CallbackHandler(BaseHTTPRequestHandler):

    def log_message(self, *args):
        pass

    def do_GET(self):
        parsed = urlparse(self.path)

        if parsed.path != "/callback":
            self.send_response(404)
            self.end_headers()
            return

        params = parse_qs(parsed.query)

        if params.get("state", [""])[0] != state:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b"Invalid OAuth state")
            return

        result["code"] = params.get("code", [None])[0]
        result["error"] = params.get("error", [None])[0]

        self.send_response(200)
        self.end_headers()
        self.wfile.write(
            b"AuthGuard callback received. Return to PowerShell."
        )


params = {
    "client_id": CLIENT_ID,
    "response_type": "code",
    "redirect_uri": REDIRECT_URI,
    "scope": "openid profile email",
    "code_challenge": challenge,
    "code_challenge_method": "S256",
    "state": state,
    "prompt": "login",
}

url = (
    f"{ISSUER}/protocol/openid-connect/auth?"
    + urlencode(params)
)

with HTTPServer(("127.0.0.1", 3010), CallbackHandler) as server:
    server.timeout = 1

    print("[INFO] Opening secure enterprise login")
    webbrowser.open(url)

    import time
    deadline = time.monotonic() + 900

    while not result and time.monotonic() < deadline:
        server.handle_request()

if not result.get("code"):
    raise SystemExit("Authorization failed or timed out")

response = httpx.post(
    f"{ISSUER}/protocol/openid-connect/token",
    data={
        "grant_type": "authorization_code",
        "client_id": CLIENT_ID,
        "redirect_uri": REDIRECT_URI,
        "code": result["code"],
        "code_verifier": verifier,
    },
    timeout=15,
)

response.raise_for_status()

token = response.json()["access_token"]

print("[OK] OAuth authorization code exchange")
print("[OK] PKCE authentication completed")

headers = {"Authorization": f"Bearer {token}"}

tests = [
    ("Current identity", "me", 200),
    ("Employee resource", "employee", 200),
    ("Security resource", "security", 403),
    ("Admin resource", "admin", 403),
    ("Risk resource", "risk", 403),
    ("Audit resource", "audit", 403),
]

passed = 0

for name, endpoint, expected in tests:
    response = httpx.get(
        f"{API}/{endpoint}",
        headers=headers,
        timeout=10,
    )

    success = response.status_code == expected
    passed += int(success)

    print(
        f"[{'PASS' if success else 'FAIL'}] "
        f"{name}: {response.status_code}"
    )

parts = token.split(".")
parts[2] = ("A" if parts[2][0] != "A" else "B") + parts[2][1:]
tampered = ".".join(parts)

response = httpx.get(
    f"{API}/me",
    headers={"Authorization": f"Bearer {tampered}"},
    timeout=10,
)

success = response.status_code == 401
passed += int(success)

print(
    f"[{'PASS' if success else 'FAIL'}] "
    f"Tampered JWT: {response.status_code}"
)

print(f"\nLive security checks: {passed}/7 passed")

if passed != 7:
    raise SystemExit(1)

