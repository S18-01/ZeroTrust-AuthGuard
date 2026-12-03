def investigate(result):
    decision = result["decision"]
    fraud = result["fraud"]
    identity = result["identity"]

    actions = {
        "DENY": [
            "Recommend blocking the verification transaction",
            "Investigate identity compromise",
            "Notify the security operations team",
        ],
        "MANUAL_REVIEW": [
            "Create an analyst review recommendation",
            "Request independent identity evidence",
        ],
        "STEP_UP_MFA": [
            "Request phishing-resistant authentication",
            "Reevaluate device trust",
        ],
        "ALLOW": [
            "Record the assessment",
            "Continue routine monitoring",
        ],
    }

    return {
        "agent": "AuthGuard Investigation Agent",
        "decision": decision,
        "severity": fraud["severity"],
        "observations": (
            fraud["risk_indicators"]
            + identity["failed_checks"]
        ),
        "recommended_actions": actions[decision],
        "human_approval_required": decision != "ALLOW",
        "execution_mode": "ADVISORY_ONLY",
    }
