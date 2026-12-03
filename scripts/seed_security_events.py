import random
from psycopg.types.json import Jsonb

from backend.app.verification.engine import IdentityEvidence
from backend.app.fraud.engine import FraudSignals
from backend.app.risk.engine import adjudicate
from backend.app.agents.investigator import investigate
from backend.app.analytics.storage import connect

random.seed(42)

created = 0
skipped = 0

print("[START] Connecting to PostgreSQL...", flush=True)

with connect() as conn:

    print("[OK] PostgreSQL connected", flush=True)

    rows = conn.execute(
        "SELECT DISTINCT subject_id FROM identity_assessments"
    ).fetchall()

    existing = {row["subject_id"] for row in rows}

    for i in range(250):

        subject = f"synthetic-user-{i:04d}"

        scenario = random.choices(
            ["normal", "suspicious", "attack", "step_up"],
            weights=[65, 20, 10, 5]
        )[0]

        if subject in existing:
            skipped += 1
            continue

        attack = scenario == "attack"
        suspicious = scenario == "suspicious"
        step_up = scenario == "step_up"

        evidence = IdentityEvidence(
            subject_id=subject,
            document_type="epassport",
            document_valid=True,
            issuer_trusted=True,
            signature_verified=not attack,
            biometric_similarity=0.25 if attack else 0.98,
            liveness_verified=not attack,
            hardware_attestation_verified=not suspicious,
            authoritative_source_verified=True
        )

        signals = FraudSignals(
            failed_logins=50 if attack else 6 if suspicious else 0,
            login_velocity=100 if attack else 12 if suspicious else 2,
            travel_speed_kmh=12000 if attack else 20,
            device_trusted=not (attack or suspicious or step_up),
            suspicious_ip=attack,
            biometric_similarity=0.25 if attack else 0.98,
            liveness_verified=not attack,
            credential_age_days=0 if attack else 365
        )

        if step_up:
            signals.failed_logins = 5

        result = adjudicate(evidence, signals)
        result["investigation"] = investigate(result)

        conn.execute(
            """
            INSERT INTO identity_assessments
            (subject_id, actor_id, risk_score, severity, decision, result)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (
                subject,
                "synthetic-seed-script",
                result["fraud"]["risk_score"],
                result["fraud"]["severity"],
                result["decision"],
                Jsonb(result)
            )
        )

        existing.add(subject)
        created += 1

        if created % 25 == 0:
            conn.commit()
            print(f"[OK] {created} assessments committed", flush=True)

    conn.commit()

print(f"[COMPLETE] Created: {created}, Skipped: {skipped}")
