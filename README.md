## Live Interactive Demo

[Launch ZeroTrust-AuthGuard](https://zerotrust-authguard.vercel.app)

Explore synthetic identity assessments, fraud simulations and risk analytics without signing in.

# ZeroTrust-AuthGuard

### Enterprise Identity Intelligence & Zero Trust Security Platform

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Next.js](https://img.shields.io/badge/Next.js-15-black)
![Keycloak](https://img.shields.io/badge/Identity-Keycloak-purple)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-blue)
![Tests](https://img.shields.io/badge/Tests-25%20Passed-green)
![Security](https://img.shields.io/badge/Security-Lab-orange)

## Overview

ZeroTrust-AuthGuard is an enterprise identity security
laboratory integrating phishing-resistant authentication,
identity assurance, behavioral fraud detection, risk
adjudication, and interactive security intelligence.

The platform explores modern enterprise identity security
through a unified, policy-driven architecture.

## Engineering Results

| Metric | Validated Result |
|---|---|
| Automated tests | 25 passed |
| Live authentication checks | 7/7 passed |
| RBAC authorization combinations | 25 tested |
| Security assessments | 257 |
| Synthetic ML training samples | 2,000 |
| Behavioral detection features | 8 |
| Bandit security findings | 0 |
| Python dependency vulnerabilities | 0 known |
| Frontend dependency vulnerabilities | 0 known |
| Python lines security-scanned | 558 |

Results reflect local validation during development.

## Core Capabilities

### Enterprise Identity and Access Management

- Keycloak enterprise IAM
- Single Sign-On (SSO)
- TOTP multi-factor authentication
- FIDO2/WebAuthn with Windows Hello
- OAuth 2.0 Authorization Code Flow with PKCE
- OpenID Connect (OIDC)
- SAML metadata configuration
- JWT signature and claims validation
- Role-based access control
- Brute-force protection
- Session security policies

### Identity Assurance

- Synthetic passport and ePassport verification
- Mobile driving license evidence simulation
- Biometric similarity assessment
- Liveness verification simulation
- Hardware attestation simulation
- Trusted issuer validation
- Duplicate identity detection
- Policy-driven assurance scoring

### Fraud Detection and Risk Intelligence

- Isolation Forest anomaly detection
- Behavioral authentication analytics
- Impossible travel detection
- Suspicious network identification
- Credential attack detection
- Device trust evaluation
- Automated risk scoring
- Policy-based risk adjudication
- Advisory investigation agent
- Human approval recommendations

### Interactive Security Dashboard

- Interactive identity trust graph
- Identity verification pipeline
- Risk assessment visualization
- Security event analytics
- Investigation recommendations
- Searchable security assessment history
- Enterprise role-based access

## Architecture

```mermaid
flowchart TD
    U[Enterprise Users] --> F[Next.js Dashboard]
    F --> K[Keycloak Identity Provider]
    K -->|OIDC and PKCE| F
    F -->|JWT Access Token| A[FastAPI Gateway]
    A --> R[RBAC Authorization]
    R --> V[Identity Verification]
    R --> M[ML Fraud Detection]
    V --> P[Risk Adjudication]
    M --> P
    P --> I[Advisory Investigation Agent]
    I --> D[(PostgreSQL)]
    D --> A
    A --> F
```

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | Next.js, React, Recharts |
| Backend | Python, FastAPI |
| Identity | Keycloak, OAuth 2.0, OIDC, WebAuthn |
| Database | PostgreSQL |
| Machine Learning | Scikit-learn, Isolation Forest |
| Containerization | Docker, Docker Compose |
| Orchestration | Kubernetes |
| Infrastructure as Code | Terraform, AWS |
| Security Testing | Pytest, Bandit, pip-audit, npm audit |
| Automation | GitHub Actions |

## Enterprise Security Roles

| Role | Responsibility |
|---|---|
| Employee | Standard authenticated access |
| Security Analyst | Security investigations |
| Identity Administrator | Identity security operations |
| Risk Reviewer | Risk assessment and review |
| Auditor | Security analytics and oversight |

## Risk Adjudication

| Decision | Meaning |
|---|---|
| ALLOW | Low-risk transaction |
| STEP_UP_MFA | Additional authentication recommended |
| MANUAL_REVIEW | Human investigation required |
| DENY | Transaction rejection recommended |

## Local Development

Prerequisites:

- Python 3.12
- Node.js and npm
- Docker Desktop
- Git

Create a local .env file using .env.example as a reference.
Generate unique credentials and never commit secrets.

Start infrastructure:

```powershell
docker compose up -d
```

Create the Python environment:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

For a fresh installation only, configure identity services
after Keycloak becomes available:

```powershell
.\.venv\Scripts\python.exe scripts/setup_identity.py
.\.venv\Scripts\python.exe scripts/setup_users.py
.\.venv\Scripts\python.exe scripts/setup_webauthn.py
.\.venv\Scripts\python.exe -m backend.app.analytics.storage
```

Configure and bind the WebAuthn-enabled browser flow in
the Keycloak administration console.

Start the backend:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8025
```

Start the frontend in a separate terminal:

```powershell
cd frontend
npm.cmd ci
npm.cmd run dev
```

## Local Services

| Service | Address |
|---|---|
| Security Dashboard | http://localhost:3010 |
| FastAPI Documentation | http://127.0.0.1:8025/docs |
| API Health | http://127.0.0.1:8025/health |
| Keycloak | http://localhost:8090 |
| PostgreSQL | localhost:5435 |

## Security Validation

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests -v
.\.venv\Scripts\python.exe -m bandit -r backend/app -ll
.\.venv\Scripts\python.exe -m pip_audit
```

Frontend validation:

```powershell
cd frontend
npm.cmd audit
npm.cmd run build
```

## Infrastructure Validation

- Docker API image successfully built
- Non-root container execution configured
- Kubernetes Deployment and Service dry runs passed
- Terraform AWS configuration validated
- S3 encryption, versioning and public access restrictions
- Automated security CI workflow configured

## Standards and Research Alignment

- NIST SP 800-63 Digital Identity Guidelines
- NIST SP 800-207 Zero Trust Architecture
- OAuth 2.0 and OpenID Connect
- FIDO2 and WebAuthn
- Least privilege and role-based access control

## Scope and Limitations

This project is an educational security engineering laboratory.

Identity documents, biometric evidence, hardware attestation
and machine learning training data are synthetic.

The investigation agent is deterministic and advisory.
Risk decisions do not enforce production identity controls.

SAML metadata is configured, but end-to-end SAML authentication
has not been validated.

Docker image creation, Terraform validation and Kubernetes
client dry runs are complete. Full cloud provisioning and
Kubernetes runtime integration remain future work.

The project does not claim formal NIST certification or
production identity verification capabilities.

## Author

**Siddharth Muragundla**

Master of Engineering in Cybersecurity  
University of Maryland, College Park

GitHub: https://github.com/S18-01

