import numpy as np
from sklearn.ensemble import IsolationForest
from pydantic import BaseModel, Field


class FraudSignals(BaseModel):
    failed_logins: int = Field(ge=0, le=1000)
    login_velocity: int = Field(ge=0, le=1000)
    travel_speed_kmh: float = Field(ge=0, le=50000)
    device_trusted: bool
    suspicious_ip: bool
    biometric_similarity: float = Field(ge=0, le=1)
    liveness_verified: bool
    credential_age_days: int = Field(ge=0, le=36500)


def generate_training_data(size=2000):
    rng = np.random.default_rng(42)

    return np.column_stack([
        rng.poisson(0.5, size),
        rng.integers(1, 5, size),
        rng.uniform(0, 100, size),
        rng.binomial(1, 0.97, size),
        rng.binomial(1, 0.01, size),
        rng.uniform(0.90, 1.0, size),
        rng.binomial(1, 0.99, size),
        rng.integers(30, 1500, size),
    ])


model = IsolationForest(
    n_estimators=150,
    contamination=0.05,
    random_state=42,
    n_jobs=1,
)

model.fit(generate_training_data())


def analyze_fraud(signals: FraudSignals):

    features = np.array([[
        signals.failed_logins,
        signals.login_velocity,
        signals.travel_speed_kmh,
        int(signals.device_trusted),
        int(signals.suspicious_ip),
        signals.biometric_similarity,
        int(signals.liveness_verified),
        signals.credential_age_days,
    ]])

    prediction = int(model.predict(features)[0])
    anomaly_score = float(model.decision_function(features)[0])

    reasons = []
    risk = 0

    if signals.failed_logins >= 5:
        risk += 20
        reasons.append("Repeated authentication failures")

    if signals.login_velocity >= 10:
        risk += 15
        reasons.append("Abnormal login velocity")

    if signals.travel_speed_kmh > 900:
        risk += 25
        reasons.append("Potential impossible travel")

    if not signals.device_trusted:
        risk += 15
        reasons.append("Untrusted device")

    if signals.suspicious_ip:
        risk += 20
        reasons.append("Suspicious network origin")

    if signals.biometric_similarity < 0.90:
        risk += 25
        reasons.append("Biometric mismatch")

    if not signals.liveness_verified:
        risk += 30
        reasons.append("Failed liveness verification")

    if signals.credential_age_days < 1:
        risk += 10
        reasons.append("Newly created credential")

    if prediction == -1:
        risk += 15
        reasons.append("ML behavioral anomaly detected")

    risk = min(risk, 100)

    if risk >= 80:
        severity = "CRITICAL"
        action = "DENY"
    elif risk >= 60:
        severity = "HIGH"
        action = "MANUAL_REVIEW"
    elif risk >= 30:
        severity = "MEDIUM"
        action = "STEP_UP_MFA"
    else:
        severity = "LOW"
        action = "ALLOW"

    return {
        "risk_score": risk,
        "severity": severity,
        "recommended_action": action,
        "ml_anomaly": prediction == -1,
        "ml_anomaly_score": round(anomaly_score, 6),
        "risk_indicators": reasons,
        "model": "IsolationForest",
        "training_samples": 2000,
        "model_features": 8,
        "mode": "SYNTHETIC_LAB",
    }
