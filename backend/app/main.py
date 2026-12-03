from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
import os
import psycopg
import httpx

load_dotenv(".env", override=True)

app = FastAPI(
    title="ZeroTrust-AuthGuard",
    description=(
        "Enterprise Identity Assurance, AI Fraud Intelligence "
        "and Zero Trust Security Automation"
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3010"],
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["Authorization", "Content-Type"],
)


@app.get("/")
def root():
    return {
        "platform": "ZeroTrust-AuthGuard",
        "version": "1.0.0",
        "environment": "development",
        "focus": "Enterprise Identity Security",
    }


@app.get("/health")
def health():
    services = {
        "api": "healthy",
        "postgresql": "unavailable",
        "keycloak": "unavailable",
    }

    try:
        with psycopg.connect(
            host="127.0.0.1",
            port=5435,
            dbname=os.getenv("POSTGRES_DB"),
            user=os.getenv("POSTGRES_USER"),
            password=os.getenv("POSTGRES_PASSWORD"),
            connect_timeout=3,
        ) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1")
                if cur.fetchone()[0] == 1:
                    services["postgresql"] = "healthy"
    except psycopg.Error:
        pass

    try:
        response = httpx.get(
            "http://127.0.0.1:8090/realms/master/"
            ".well-known/openid-configuration",
            timeout=3,
        )
        if response.status_code == 200:
            services["keycloak"] = "healthy"
    except httpx.HTTPError:
        pass

    healthy = all(v == "healthy" for v in services.values())

    return JSONResponse(
        status_code=200 if healthy else 503,
        content={
            "status": "healthy" if healthy else "degraded",
            "services": services,
        },
    )


from backend.app.api.identity import router as identity_router

app.include_router(identity_router)

from backend.app.api.intelligence import router as intelligence_router

app.include_router(intelligence_router)
