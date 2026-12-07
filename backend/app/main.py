from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.logging_config import StructuredLoggingMiddleware
from app.routers import auth, health, requests, users

app = FastAPI(
    title="SmartFix Enterprise IT Asset & Service Request API",
    description="REST API for SmartFix IT service request lifecycle, authentication, and RBAC.",
    version=settings.app_version,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(StructuredLoggingMiddleware)

app.include_router(health.router)
app.include_router(auth.router)
app.include_router(requests.router)
app.include_router(users.router)


@app.get("/", tags=["Root"])
def root() -> dict[str, str]:
    """Root endpoint returning service metadata."""
    return {"service": "SmartFix API", "version": settings.app_version, "docs": "/docs"}
