from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.core.security import get_current_user
from backend.app.agents.investigator import investigate
from backend.app.risk.engine import adjudicate
from backend.app.verification.engine import IdentityEvidence
from backend.app.fraud.engine import FraudSignals

client = TestClient(app)


def test_fraud_api_requires_authentication():
    response = client.post(
        "/api/v1/intelligence/assess",
        json={},
    )
    assert response.status_code == 401


def test_analytics_requires_authentication():
    response = client.get(
        "/api/v1/intelligence/analytics"
    )
    assert response.status_code == 401


def test_employee_cannot_read_security_analytics():
    app.dependency_overrides[get_current_user] = lambda: {
        "id": "test-employee",
        "roles": ["employee"],
    }

    try:
        response = client.get(
            "/api/v1/intelligence/analytics"
        )
        assert response.status_code == 403
    finally:
        app.dependency_overrides.clear()


def test_forged_identity_overrides_low_fraud_risk():
    evidence = IdentityEvidence(
        subject_id="synthetic-test",
        document_type="epassport",
        document_valid=True,
        issuer_trusted=True,
        signature_verified=False,
        biometric_similarity=0.99,
        liveness_verified=True,
        hardware_attestation_verified=True,
        authoritative_source_verified=True,
    )

    signals = FraudSignals(
        failed_logins=0,
        login_velocity=2,
        travel_speed_kmh=20,
        device_trusted=True,
        suspicious_ip=False,
        biometric_similarity=0.99,
        liveness_verified=True,
        credential_age_days=365,
    )

    result = adjudicate(evidence, signals)
    assert result["decision"] == "DENY"


def test_agent_requires_human_approval():
    result = {
        "decision": "DENY",
        "fraud": {
            "severity": "CRITICAL",
            "risk_indicators": ["Suspicious IP"],
        },
        "identity": {
            "failed_checks": ["valid_signature"],
        },
    }

    report = investigate(result)
    assert report["human_approval_required"] is True
    assert report["execution_mode"] == "ADVISORY_ONLY"
