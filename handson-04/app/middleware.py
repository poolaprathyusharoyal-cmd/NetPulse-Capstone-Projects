import re
import time
import uuid

import structlog
from starlette.middleware.base import BaseHTTPMiddleware


_REQUEST_ID_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,64}$")


class RequestIDMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        structlog.contextvars.clear_contextvars()
        supplied = request.headers.get("x-request-id")
        request_id = supplied if supplied and _REQUEST_ID_PATTERN.fullmatch(supplied) else uuid.uuid4().hex
        structlog.contextvars.bind_contextvars(request_id=request_id)

        logger = structlog.get_logger("app")
        started = time.perf_counter()
        status_code = 500

        try:
            response = await call_next(request)
            status_code = response.status_code
            response.headers["X-Request-ID"] = request_id
            return response
        except Exception as exc:
            logger.exception(
                "request_failed",
                exception_type=type(exc).__name__,
                method=request.method,
            )
            raise
        finally:
            duration_ms = round((time.perf_counter() - started) * 1000, 3)
            route = request.scope.get("route")
            path_template = getattr(route, "path", None) or request.url.path
            logger.info(
                "request_completed",
                method=request.method,
                path=path_template,
                status_code=status_code,
                duration_ms=duration_ms,
            )
            structlog.contextvars.clear_contextvars()
