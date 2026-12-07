# ZeroTrust-AuthGuard

**A zero-trust identity security lab: Keycloak SSO with phishing-resistant MFA, a FastAPI gateway that validates every JWT and enforces role-based access, and an ML risk engine that decides whether to allow, step up, review or deny each request.**

[![AuthGuard Security CI](https://github.com/S18-01/ZeroTrust-AuthGuard/actions/workflows/security-ci.yml/badge.svg)](https://github.com/S18-01/ZeroTrust-AuthGuard/actions/workflows/security-ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Next.js](https://img.shields.io/badge/Next.js-15-black?logo=next.js)
![Keycloak](https://img.shields.io/badge/IAM-Keycloak-4D4D4D)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-4169E1?logo=postgresql&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green)

### ▶ [Live interactive demo](https://zerotrust-authguard.vercel.app)
Explore synthetic identity assessments, fraud simulations and risk analytics without signing in.

<!-- Add a dashboard screenshot here once captured:
![ZeroTrust-AuthGuard dashboard](docs/dashboard.png)
-->

---

## What it does

| Layer | Highlights |
|---|---|
| **Authentication** | Keycloak SSO via OAuth 2.0 Authorization Code + PKCE and OpenID Connect; TOTP and **FIDO2/WebAuthn** (Windows Hello) MFA; brute-force protection |
| **Authorization** | FastAPI validates every JWT (RS256 signature via JWKS, issuer, audience, expiry) and enforces RBAC across 5 roles, with all 25 role-to-endpoint combinations tested |
| **Fraud detection** | Isolation Forest over 8 signals (failed logins, login velocity, travel speed, device trust, suspicious IP, biometric match, liveness, credential age), plus explicit rules such as impossible travel above 900 km/h |
| **Risk adjudication** | Combines identity-assurance evidence and fraud signals into one decision: `ALLOW`, `STEP_UP_MFA`, `MANUAL_REVIEW` or `DENY` |
| **Investigation** | A deterministic advisory agent explains each decision and recommends whether a human should approve it |

## Architecture

```mermaid
flowchart TD
    U[User] --> F[Next.js dashboard]
    F --> K[Keycloak IdP]
    K -->|OIDC + PKCE| F
    F -->|JWT access token| A[FastAPI gateway]
    A --> R[JWT validation + RBAC]
    R --> V[Identity verification]
    R --> M[ML fraud detection]
    V --> P[Risk adjudication]
    M --> P
    P --> I[Advisory investigation agent]
    I --> D[(PostgreSQL)]
```

## Roles and decisions

| Role | Access |
|---|---|
| Employee | Standard access |
| Security Analyst | Investigations |
| Identity Administrator | Identity operations |
| Risk Reviewer | Risk review |
| Auditor | Analytics and oversight |

| Decision | Meaning |
|---|---|
| `ALLOW` | Low risk |
| `STEP_UP_MFA` | Re-authenticate with stronger MFA |
| `MANUAL_REVIEW` | Human investigation required |
| `DENY` | Reject the request |

## Validation

| Check | Result |
|---|---|
| Automated tests (pytest) | 25 passing in CI |
| Live authentication checks against Keycloak | 7/7 passed |
| RBAC role × endpoint combinations | 25 tested |
| Bandit static analysis | 0 findings |
| pip-audit / npm audit | 0 known vulnerabilities |
| Docker image | Builds and runs as non-root |
| Kubernetes manifests / Terraform (AWS S3) | Dry-run and `validate` pass |

CI runs tests, Bandit, pip-audit, a production frontend build and npm audit on every push.

## Run locally

**Prerequisites:** Python 3.12, Node.js, Docker. Copy `.env.example` to `.env` and set your own credentials (never commit them).

```bash
docker compose up -d                          # Keycloak + PostgreSQL
python -m venv .venv
source .venv/bin/activate                     # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# First run only: configure Keycloak realm, users and WebAuthn, then initialise the DB
python scripts/setup_identity.py
python scripts/setup_users.py
python scripts/setup_webauthn.py
python -m backend.app.analytics.storage

uvicorn backend.app.main:app --host 127.0.0.1 --port 8025
```

In a second terminal:

```bash
cd frontend && npm ci && npm run dev
```

| Service | Address |
|---|---|
| Dashboard | http://localhost:3010 |
| API docs | http://127.0.0.1:8025/docs |
| Keycloak | http://localhost:8090 |

**Security checks:**

```bash
python -m pytest backend/tests -v
python -m bandit -r backend/app -ll
python -m pip_audit
```

## Tech stack

**Backend:** Python, FastAPI, PyJWT, scikit-learn · **Identity:** Keycloak, OAuth 2.0, OIDC, WebAuthn · **Frontend:** Next.js, React, Recharts · **Data:** PostgreSQL · **Infra:** Docker Compose, Kubernetes, Terraform (AWS) · **CI:** GitHub Actions, pytest, Bandit, pip-audit, npm audit

Design follows [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final) (Zero Trust Architecture) and [NIST SP 800-63](https://pages.nist.gov/800-63-3/) (Digital Identity Guidelines).

## Scope and limitations

- This is a security engineering lab. Identity documents, biometrics, hardware attestation and ML training data (2,000 samples) are **synthetic**.
- The investigation agent is deterministic and advisory. Risk decisions are not wired into production enforcement.
- SAML metadata is configured, but end-to-end SAML login hasn't been validated.
- Cloud provisioning and running on a live Kubernetes cluster are future work. The manifests and Terraform are validated only.

## Author

**Siddharth Muragundla**, M.Eng. Cybersecurity, University of Maryland, College Park
[Portfolio](https://siddharth-muragundla.vercel.app) · [LinkedIn](https://www.linkedin.com/in/siddhum) · [GitHub](https://github.com/S18-01)

## License

[MIT](LICENSE)
