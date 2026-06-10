from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routers import telemetry

app = FastAPI(
    title=settings.PROJECT_NAME, 
    version="1.0.0-Release-2026",
    description="Autonomous Zero-Trust Agentic Compliance Platform Core Routing Service Engine"
)

# Enforce secure transit rules so our frontend canvas can execute pipeline calls safely
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount the live telemetry ingestion pipeline
app.include_router(telemetry.router)

@app.get("/health", tags=["Infrastructure System Diagnostics"])
def health_check():
    return {
        "status": "ONLINE",
        "engine": "AetherGuard Core Engine Core Instance Running Active"
    }