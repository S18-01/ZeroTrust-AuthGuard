from backend.app.verification.engine import verify_identity
from backend.app.fraud.engine import analyze_fraud


def adjudicate(evidence, signals):
    identity = verify_identity(evidence)
    fraud = analyze_fraud(signals)

    if identity["decision"] == "REJECT":
        decision = "DENY"
    elif fraud["recommended_action"] == "DENY":
        decision = "DENY"
    elif (
        identity["decision"] == "MANUAL_REVIEW"
        or fraud["recommended_action"] == "MANUAL_REVIEW"
    ):
        decision = "MANUAL_REVIEW"
    else:
        decision = fraud["recommended_action"]

    return {
        "identity": identity,
        "fraud": fraud,
        "decision": decision,
        "policy_version": "1.0",
        "mode": "SYNTHETIC_LAB",
    }
