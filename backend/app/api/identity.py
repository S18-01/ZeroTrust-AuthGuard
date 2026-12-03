from fastapi import APIRouter, Depends
from backend.app.core.security import (
    get_current_user,
    require_roles,
)

router = APIRouter(
    prefix="/api/v1/identity",
    tags=["Enterprise Identity"],
)


@router.get("/me")
def current_identity(user=Depends(get_current_user)):
    return user


@router.get("/employee")
def employee_access(
    user=Depends(require_roles("employee")),
):
    return {
        "status": "authorized",
        "resource": "employee-portal",
        "user": user["username"],
    }


@router.get("/security")
def security_access(
    user=Depends(require_roles("security-analyst")),
):
    return {
        "status": "authorized",
        "resource": "security-operations",
        "user": user["username"],
    }


@router.get("/admin")
def administrator_access(
    user=Depends(require_roles("identity-admin")),
):
    return {
        "status": "authorized",
        "resource": "identity-administration",
        "user": user["username"],
    }


@router.get("/risk")
def risk_access(
    user=Depends(require_roles("risk-reviewer")),
):
    return {
        "status": "authorized",
        "resource": "risk-adjudication",
        "user": user["username"],
    }


@router.get("/audit")
def audit_access(
    user=Depends(require_roles("auditor")),
):
    return {
        "status": "authorized",
        "resource": "audit-records",
        "user": user["username"],
    }
