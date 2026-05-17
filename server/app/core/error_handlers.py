"""
Kelola.AI — Global Error Handlers
====================================
Menangkap semua exception dan convert ke JSON response yang konsisten.

📚 PENJELASAN:
FastAPI punya default error handling, tapi formatnya tidak konsisten.
File ini memastikan SEMUA error — custom maupun unexpected — punya format:

{
    "error": {
        "code": "ERROR_CODE",
        "message": "Human-readable message",
        "field": null  // optional
    }
}

🔧 CARA REGISTER:
Di main.py: register_error_handlers(app)
"""

import logging
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from app.core.exceptions import AppError

logger = logging.getLogger(__name__)


def register_error_handlers(app: FastAPI) -> None:
    """
    Register semua error handlers ke FastAPI app.
    
    📚 PANGGIL INI DI main.py:
    ```python
    from app.core.error_handlers import register_error_handlers
    register_error_handlers(app)
    ```
    """

    @app.exception_handler(AppError)
    async def handle_app_error(request: Request, exc: AppError) -> JSONResponse:
        """
        Handle semua custom exceptions (NotFound, Forbidden, Conflict, dll).
        
        📚 ALUR:
        1. Service/API raise NotFoundError("Transaction", "abc")
        2. FastAPI tangkap → masuk ke handler ini
        3. Convert ke JSON response dengan status code yang sesuai
        """
        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": {
                    "code": exc.code,
                    "message": exc.message,
                    "field": exc.field,
                }
            },
        )

    @app.exception_handler(RequestValidationError)
    async def handle_validation_error(request: Request, exc: RequestValidationError) -> JSONResponse:
        """
        Handle Pydantic validation errors (format input salah).
        
        📚 CONTOH:
        POST /transactions dengan body {"amount": "bukan-angka"}
        → Pydantic reject → masuk ke handler ini
        → Return: {"error": {"code": "VALIDATION_ERROR", ...}}
        """
        errors = exc.errors()
        first_error = errors[0] if errors else {}
        
        field = " → ".join(str(loc) for loc in first_error.get("loc", []))
        message = first_error.get("msg", "Validation error")
        
        return JSONResponse(
            status_code=422,
            content={
                "error": {
                    "code": "VALIDATION_ERROR",
                    "message": message,
                    "field": field or None,
                }
            },
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(request: Request, exc: Exception) -> JSONResponse:
        """
        Catch-all untuk unexpected errors (bug, database down, dll).
        
        📚 KENAPA INI PENTING:
        - JANGAN pernah expose stack trace ke user (security risk!)
        - Log full error untuk developer debugging
        - Return generic message ke user
        """
        logger.exception(f"Unexpected error on {request.method} {request.url.path}: {exc}")
        
        return JSONResponse(
            status_code=500,
            content={
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "An unexpected error occurred. Please try again later.",
                    "field": None,
                }
            },
        )
