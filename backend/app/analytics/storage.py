import os
import psycopg

from dotenv import load_dotenv
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb

load_dotenv(".env", override=True)


def connect():
    return psycopg.connect(
        host="127.0.0.1",
        port=5435,
        dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"],
        password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=5,
        row_factory=dict_row,
    )


def initialize():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS identity_assessments (
                id BIGSERIAL PRIMARY KEY,
                subject_id VARCHAR(100) NOT NULL,
                actor_id TEXT NOT NULL,
                risk_score INTEGER NOT NULL
                    CHECK (risk_score BETWEEN 0 AND 100),
                severity VARCHAR(20) NOT NULL,
                decision VARCHAR(30) NOT NULL,
                result JSONB NOT NULL,
                created_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_assessment_created
            ON identity_assessments(created_at DESC)
        """)


def save_assessment(subject_id, actor_id, result):
    with connect() as conn:
        row = conn.execute("""
            INSERT INTO identity_assessments
            (subject_id, actor_id, risk_score,
             severity, decision, result)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id
        """, (
            subject_id,
            actor_id,
            result["fraud"]["risk_score"],
            result["fraud"]["severity"],
            result["decision"],
            Jsonb(result),
        )).fetchone()

        return row["id"]


def analytics():
    with connect() as conn:
        summary = conn.execute("""
            SELECT
                COUNT(*) AS total,
                COUNT(*) FILTER (
                    WHERE decision = 'DENY'
                ) AS denied,
                COUNT(*) FILTER (
                    WHERE decision = 'MANUAL_REVIEW'
                ) AS reviews,
                COUNT(*) FILTER (
                    WHERE decision = 'STEP_UP_MFA'
                ) AS step_up,
                COUNT(*) FILTER (
                    WHERE decision = 'ALLOW'
                ) AS allowed,
                COALESCE(AVG(risk_score), 0)::float
                    AS average_risk
            FROM identity_assessments
        """).fetchone()

        events = conn.execute("""
            SELECT id, subject_id, risk_score,
                   severity, decision, created_at
            FROM identity_assessments
            ORDER BY created_at DESC
            LIMIT 100
        """).fetchall()

        return {
            "summary": summary,
            "events": events,
        }


if __name__ == "__main__":
    initialize()
    print("[OK] PostgreSQL security schema initialized")
