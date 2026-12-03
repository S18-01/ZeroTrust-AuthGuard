from enum import Enum
from pydantic import BaseModel, Field


class DocumentType(str, Enum):
    PASSPORT = "passport"
    EPASSPORT = "epassport"
    MDL = "mobile_driving_license"
    EMPLOYEE_ID = "employee_id"


class IdentityEvidence(BaseModel):
    subject_id: str = Field(min_length=1, max_length=100)
    document_type: DocumentType
    document_valid: bool
    issuer_trusted: bool
    signature_verified: bool
    document_expired: bool = False
    biometric_similarity: float = Field(ge=0, le=1)
    liveness_verified: bool
    hardware_attestation_verified: bool
    authoritative_source_verified: bool
    duplicate_identity_detected: bool = False


def verify_identity(evidence: IdentityEvidence):

    checks = {
        "document_valid": evidence.document_valid,
        "trusted_issuer": evidence.issuer_trusted,
        "valid_signature": evidence.signature_verified,
        "document_not_expired": not evidence.document_expired,
        "biometric_match": evidence.biometric_similarity >= 0.90,
        "liveness": evidence.liveness_verified,
        "hardware_attestation": evidence.hardware_attestation_verified,
        "authoritative_source": evidence.authoritative_source_verified,
        "unique_identity": not evidence.duplicate_identity_detected,
    }

    weights = {
        "document_valid": 15,
        "trusted_issuer": 10,
        "valid_signature": 15,
        "document_not_expired": 10,
        "biometric_match": 15,
        "liveness": 10,
        "hardware_attestation": 10,
        "authoritative_source": 10,
        "unique_identity": 5,
    }

    score = sum(
        weights[name]
        for name, passed in checks.items()
        if passed
    )

    failed_checks = [
        name for name, passed in checks.items()
        if not passed
    ]

    critical_failure = (
        not evidence.document_valid
        or not evidence.signature_verified
        or evidence.document_expired
        or evidence.duplicate_identity_detected
        or not evidence.issuer_trusted
    )

    if critical_failure:
        decision = "REJECT"
        assurance = "INSUFFICIENT"

    elif score >= 90 and all(checks.values()):
        decision = "APPROVE"
        assurance = "HIGH_LAB_ASSURANCE"

    elif score >= 70:
        decision = "MANUAL_REVIEW"
        assurance = "MODERATE_LAB_ASSURANCE"

    else:
        decision = "REJECT"
        assurance = "LOW_LAB_ASSURANCE"

    return {
        "subject_id": evidence.subject_id,
        "document_type": evidence.document_type.value,
        "assurance_score": score,
        "assurance_level": assurance,
        "decision": decision,
        "checks": checks,
        "failed_checks": failed_checks,
        "mode": "SYNTHETIC_LAB",
        "nist_certified": False,
    }
