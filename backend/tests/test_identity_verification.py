from backend.app.verification.engine import (
    IdentityEvidence,
    verify_identity,
)


def valid_evidence(**changes):
    data = {
        "subject_id": "synthetic-employee-001",
        "document_type": "epassport",
        "document_valid": True,
        "issuer_trusted": True,
        "signature_verified": True,
        "document_expired": False,
        "biometric_similarity": 0.98,
        "liveness_verified": True,
        "hardware_attestation_verified": True,
        "authoritative_source_verified": True,
        "duplicate_identity_detected": False,
    }

    data.update(changes)
    return IdentityEvidence(**data)


def test_valid_identity():
    result = verify_identity(valid_evidence())
    assert result["decision"] == "APPROVE"
    assert result["assurance_score"] == 100


def test_forged_document():
    result = verify_identity(
        valid_evidence(signature_verified=False)
    )
    assert result["decision"] == "REJECT"


def test_expired_document():
    result = verify_identity(
        valid_evidence(document_expired=True)
    )
    assert result["decision"] == "REJECT"


def test_biometric_mismatch():
    result = verify_identity(
        valid_evidence(biometric_similarity=0.45)
    )
    assert result["decision"] == "MANUAL_REVIEW"


def test_duplicate_identity():
    result = verify_identity(
        valid_evidence(duplicate_identity_detected=True)
    )
    assert result["decision"] == "REJECT"


def test_missing_hardware_attestation():
    result = verify_identity(
        valid_evidence(hardware_attestation_verified=False)
    )
    assert result["decision"] == "MANUAL_REVIEW"


def test_untrusted_issuer():
    result = verify_identity(
        valid_evidence(issuer_trusted=False)
    )
    assert result["decision"] == "REJECT"


def test_failed_liveness():
    result = verify_identity(
        valid_evidence(liveness_verified=False)
    )
    assert result["decision"] == "MANUAL_REVIEW"
