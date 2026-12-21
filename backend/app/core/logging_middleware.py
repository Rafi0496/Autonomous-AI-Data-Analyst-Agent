"""Structured logging middleware (pure ASGI) and consistent JSON error handlers (Plan M6)."""
import http.client
import logging
import time
import uuid
from contextvars import ContextVar
from typing import Optional
from fastapi import FastAPI, HTTPException, Request, status
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

logger = logging.getLogger("api.requests")

# Context variable to hold request_id across async calls
request_id_ctx: ContextVar[Optional[str]] = ContextVar("request_id_ctx", default=None)

def get_request_id() -> Optional[str]:
    return request_id_ctx.get()

def status_code_to_error_code(status_code: int) -> str:
    name = http.client.responses.get(status_code, "ERROR")
    clean_name = name.upper().replace(" ", "_").replace("'", "")
    return f"HTTP_{status_code}_{clean_name}"


class RequestLoggingMiddleware:
    """Pure ASGI middleware (zero BaseHTTPMiddleware stream-wrapping overhead)."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        req_id = None
        for k, v in scope.get("headers", []):
            if k.lower() == b"x-request-id":
                req_id = v.decode("latin-1")
                break
        if not req_id:
            req_id = uuid.uuid4().hex

        scope.setdefault("state", {})["request_id"] = req_id
        token = request_id_ctx.set(req_id)
        start_time = time.perf_counter()
        status_code = 500
        req_id_bytes = req_id.encode("latin-1")

        async def send_wrapper(message):
            nonlocal status_code
            if message["type"] == "http.response.start":
                status_code = message.get("status", 500)
                headers = [
                    (k, v)
                    for k, v in message.get("headers", [])
                    if k.lower() != b"x-request-id"
                ]
                headers.append((b"x-request-id", req_id_bytes))
                message = {**message, "headers": headers}
            await send(message)

        try:
            await self.app(scope, receive, send_wrapper)
        finally:
            elapsed_ms = round((time.perf_counter() - start_time) * 1000, 2)
            path = scope.get("path", "")
            method = scope.get("method", "")
            if path not in ("/health", "/api/v1/health"):
                logger.info(f"[{req_id}] {method} {path} -> {status_code} ({elapsed_ms}ms)")
            request_id_ctx.reset(token)


def register_error_handlers(app: FastAPI) -> None:
    """Register uniform JSON error handlers matching M6 error schema."""

    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
        req_id = getattr(request.state, "request_id", None) or get_request_id()
        error_code = status_code_to_error_code(exc.status_code)
        msg = str(exc.detail) if exc.detail else "An error occurred."

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "error": error_code,
                "message": msg,
                "details": exc.detail,
                "detail": exc.detail,  # backward compatibility for existing tests
                "request_id": req_id
            },
            headers=getattr(exc, "headers", None)
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        req_id = getattr(request.state, "request_id", None) or get_request_id()
        safe_errors = jsonable_encoder(exc.errors())

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "error": "VALIDATION_ERROR",
                "message": "Input validation failed.",
                "details": safe_errors,
                "detail": safe_errors,  # backward compatibility for existing tests
                "request_id": req_id
            }
        )

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        req_id = getattr(request.state, "request_id", None) or get_request_id()
        logger.exception(f"[{req_id}] Unhandled server exception on {request.method} {request.url.path}: {str(exc)}")

        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                "error": "INTERNAL_SERVER_ERROR",
                "message": "An internal server error occurred.",
                "details": "Internal server error occurred. Check server logs.",
                "detail": "An internal server error occurred.",
                "request_id": req_id
            }
        )
