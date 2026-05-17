"""
GRC Agentic AI Platform - Main FastAPI Application
"""
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from contextlib import asynccontextmanager

from .core.config import settings
from .core.database import init_db, get_db
from .api import frameworks, audits, findings, dashboard, assistant, actions

# OAuth2 scheme for authentication
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/login")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler."""
    # Startup
    init_db()
    print(f"✅ {settings.APP_NAME} v{settings.APP_VERSION} started")
    yield
    # Shutdown
    print(f"👋 Shutting down {settings.APP_NAME}")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="""
## GRC Agentic AI Platform

An autonomous AI-powered Governance, Risk, and Compliance automation platform.

### Features
- **Framework Management**: ISO 27001, GDPR, PCI DSS, ISR, BCM
- **Audit Management**: Internal/external audits with gap analysis
- **Finding Tracking**: Compliance gaps and remediation
- **AI Assistant**: Natural language queries and report generation
- **Dashboard**: Real-time compliance posture visualization
- **Automated Remediation**: CAPA workflows and recommendations

### Supported Standards
- ISO 27001:2022
- GDPR
- PCI DSS v4.0.1
- ISR
- Business Continuity Management
- NIST CSF 2.0
- NIST 800-53
- ICS Security
    """,
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Check application health status."""
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT
    }


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "docs": "/docs",
        "redoc": "/redoc",
        "openapi": "/openapi.json"
    }


# Include routers
app.include_router(frameworks.router, prefix="/api/v1/frameworks", tags=["Frameworks"])
app.include_router(audits.router, prefix="/api/v1/audits", tags=["Audits"])
app.include_router(findings.router, prefix="/api/v1/findings", tags=["Findings"])
app.include_router(actions.router, prefix="/api/v1/actions", tags=["Actions"])
app.include_router(dashboard.router, prefix="/api/v1/dashboard", tags=["Dashboard"])
app.include_router(assistant.router, prefix="/api/v1/assistant", tags=["AI Assistant"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG
    )
