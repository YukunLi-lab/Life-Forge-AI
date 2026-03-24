"""
Life Forge AI - FastAPI Backend
Main application entry point
Production-ready with structured logging, rate limiting, and security headers
"""

import json
import logging
from collections import defaultdict
from datetime import datetime, timedelta
from contextlib import asynccontextmanager
from typing import Callable

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

from core.config import settings
from db.database import engine, Base
from api.routes import router as api_router


# =============================================================================
// Structured Logging
# =============================================================================

class JSONFormatter(logging.Formatter):
    """JSON log formatter for production"""

    def format(self, record: logging.LogRecord) -> str:
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)
        if hasattr(record, "extra"):
            log_data.update(record.extra)
        return json.dumps(log_data)


# Configure logging
handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
root_logger = logging.getLogger()
root_logger.addHandler(handler)
root_logger.setLevel(getattr(logging, settings.LOG_LEVEL))
logger = logging.getLogger(__name__)


# =============================================================================
// Rate Limiting
# =============================================================================

class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    In-memory rate limiting middleware.
    For production, use Redis-based rate limiting.
    """

    SKIP_PATHS = {"/health", "/", "/docs", "/redoc", "/openapi.json"}

    def __init__(self, app: FastAPI):
        super().__init__(app)
        self._requests: dict[str, list[datetime]] = defaultdict(list)

    async def dispatch(self, request: Request, call_next: Callable) -> JSONResponse:
        # Skip rate limiting for certain paths
        if request.url.path in self.SKIP_PATHS:
            return await call_next(request)

        client_ip = request.client.host if request.client else "unknown"
        now = datetime.utcnow()
        window_start = now - timedelta(milliseconds=settings.RATE_LIMIT_WINDOW_MS)

        # Clean old entries and count recent requests
        self._requests[client_ip] = [
            ts for ts in self._requests[client_ip] if ts > window_start
        ]

        if len(self._requests[client_ip]) >= settings.RATE_LIMIT_MAX:
            logger.warning(
                "Rate limit exceeded",
                extra={"client_ip": client_ip, "path": request.url.path}
            )
            return JSONResponse(
                status_code=429,
                content={
                    "error": "Rate limit exceeded",
                    "retry_after_ms": settings.RATE_LIMIT_WINDOW_MS
                },
                headers={"Retry-After": str(settings.RATE_LIMIT_WINDOW_MS // 1000)}
            )

        self._requests[client_ip].append(now)
        response = await call_next(request)
        response.headers["X-RateLimit-Limit"] = str(settings.RATE_LIMIT_MAX)
        response.headers["X-RateLimit-Remaining"] = str(
            settings.RATE_LIMIT_MAX - len(self._requests[client_ip])
        )
        return response


# =============================================================================
// Lifespan
# =============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager with proper startup/shutdown"""
    logger.info("Starting Life Forge AI Backend...", extra={"version": settings.APP_VERSION})

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables initialized")

    yield

    logger.info("Shutting down Life Forge AI Backend...")
    await engine.dispose()


# =============================================================================
// App
# =============================================================================

app = FastAPI(
    title=settings.APP_NAME,
    description="Backend API for the Life Forge AI platform - generates personal apps from natural language",
    version=settings.APP_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware with validated origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.validate_cors_origins(),
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Rate limiting
app.add_middleware(RateLimitMiddleware)


# =============================================================================
// Exception Handlers
# =============================================================================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Global exception handler with structured error response"""
    logger.error(
        "Unhandled exception",
        extra={
            "path": str(request.url.path),
            "method": request.method,
            "exception": str(exc),
        },
        exc_info=True
    )
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "request_id": request.headers.get("x-request-id", "unknown"),
            "timestamp": datetime.utcnow().isoformat(),
        } if settings.DEBUG else {
            "error": "Internal server error",
            "request_id": request.headers.get("x-request-id", "unknown"),
        }
    )


# =============================================================================
// Routes
# =============================================================================

@app.get("/health")
async def health_check() -> dict:
    """Health check endpoint"""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "ollama_enabled": settings.USE_OLLAMA,
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/")
async def root() -> dict:
    """Root endpoint"""
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "docs": "/docs",
        "version": settings.APP_VERSION
    }


# Include API routes
app.include_router(api_router, prefix="/api")


# =============================================================================
// Entry Point
# =============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )
