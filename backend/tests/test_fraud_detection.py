from backend.app.fraud.engine import FraudSignals, analyze_fraud


def signals(**changes):
    data = {
        "failed_logins": 0,
        "login_velocity": 2,
        "travel_speed_kmh": 20,
        "device_trusted": True,
        "suspicious_ip": False,
        "biometric_similarity": 0.98,
        "liveness_verified": True,
        "credential_age_days": 365,
    }
    data.update(changes)
    return FraudSignals(**data)


def test_normal_employee():
    assert analyze_fraud(signals())["recommended_action"] == "ALLOW"


def test_impossible_travel():
    result = analyze_fraud(signals(travel_speed_kmh=9000))
    assert result["risk_score"] >= 25


def test_credential_attack():
    result = analyze_fraud(signals(
        failed_logins=50,
        login_velocity=100,
        suspicious_ip=True,
        device_trusted=False,
    ))
    assert result["risk_score"] >= 70


def test_identity_spoofing():
    result = analyze_fraud(signals(
        biometric_similarity=0.20,
        liveness_verified=False,
        device_trusted=False,
        suspicious_ip=True,
    ))
    assert result["recommended_action"] == "DENY"


def test_untrusted_device():
    result = analyze_fraud(signals(device_trusted=False))
    assert "Untrusted device" in result["risk_indicators"]


def test_critical_fraud():
    result = analyze_fraud(signals(
        failed_logins=100,
        login_velocity=100,
        travel_speed_kmh=15000,
        device_trusted=False,
        suspicious_ip=True,
        biometric_similarity=0.10,
        liveness_verified=False,
        credential_age_days=0,
    ))
    assert result["risk_score"] == 100
    assert result["severity"] == "CRITICAL"
    assert result["recommended_action"] == "DENY"


def test_risk_score_boundaries():
    assert 0 <= analyze_fraud(signals())["risk_score"] <= 100


def test_model_metadata():
    result = analyze_fraud(signals())
    assert result["training_samples"] == 2000
    assert result["model_features"] == 8
    assert result["model"] == "IsolationForest"
