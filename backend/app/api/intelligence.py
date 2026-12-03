from fastapi import APIRouter, Depends
from pydantic import BaseModel

from backend.app.core.security import require_roles
from backend.app.verification.engine import IdentityEvidence
from backend.app.fraud.engine import FraudSignals
from backend.app.risk.engine import adjudicate
from backend.app.agents.investigator import investigate
from backend.app.analytics.storage import (
    save_assessment,
    analytics,
)

router = APIRouter(
    prefix="/api/v1/intelligence",
    tags=["Identity Intelligence"],
)


class AssessmentRequest(BaseModel):
    evidence: IdentityEvidence
    signals: FraudSignals


@router.post("/assess")
def assess(
    request: AssessmentRequest,
    user=Depends(require_roles(
        "security-analyst",
        "risk-reviewer",
        "identity-admin",
    )),
):
    result = adjudicate(
        request.evidence,
        request.signals,
    )

    result["investigation"] = investigate(result)

    result["assessment_id"] = save_assessment(
        request.evidence.subject_id,
        user["id"],
        result,
    )

    return result


@router.get("/analytics")
def security_analytics(
    user=Depends(require_roles(
        "security-analyst",
        "risk-reviewer",
        "identity-admin",
        "auditor",
    )),
):
    return analytics()
