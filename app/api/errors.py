"""
app/api/errors.py
Centralized error handler registration for Smart Logistics API.

Call register_error_handlers(app) from the app factory AFTER blueprints
are registered so all routes benefit from the same error contract.

Handler priority:
  1. APIError          -- business errors raised intentionally by routes/services
  2. 404 Not Found     -- Flask routing miss (URL does not exist)
  3. 405 Method Not Allowed -- correct URL, wrong HTTP method
  4. Exception         -- any other unhandled Python exception (500)

All handlers return the B2B standard error envelope:
  {"success": false, "error": {"code": "...", "message": "..."}}

The @app.after_request timing hook (Phase 4) continues to fire on all
these responses because they all return normal Flask Response objects
with content_type="application/json".
"""
import logging

from flask import jsonify, request

from app.utils.errors import APIError

logger = logging.getLogger(__name__)


def register_error_handlers(app) -> None:
    """Attach all error handlers to *app*. Called once from the factory."""

    # ── 1. Business errors (intentional raises from routes / services) ────────

    @app.errorhandler(APIError)
    def handle_api_error(exc: APIError):
        logger.warning(
            "API error [%s] on %s %s: %s",
            exc.code, request.method, request.path, exc.message,
        )
        response = jsonify({
            "success": False,
            "error": {
                "code":    exc.code,
                "message": exc.message,
            },
        })
        response.status_code = exc.status_code
        return response

    # ── 2. Flask routing: URL not found ───────────────────────────────────────

    @app.errorhandler(404)
    def handle_404(exc):
        logger.warning("404 Not Found: %s %s", request.method, request.path)
        response = jsonify({
            "success": False,
            "error": {
                "code":    "NOT_FOUND",
                "message": f"Endpoint '{request.path}' does not exist.",
            },
        })
        response.status_code = 404
        return response

    # ── 3. Flask routing: method not allowed ──────────────────────────────────

    @app.errorhandler(405)
    def handle_405(exc):
        logger.warning(
            "405 Method Not Allowed: %s %s", request.method, request.path
        )
        response = jsonify({
            "success": False,
            "error": {
                "code":    "METHOD_NOT_ALLOWED",
                "message": (
                    f"Method '{request.method}' is not allowed on '{request.path}'."
                ),
            },
        })
        response.status_code = 405
        return response

    # ── 4. Catch-all: unexpected server errors (500) ──────────────────────────

    @app.errorhandler(Exception)
    def handle_unexpected_error(exc: Exception):
        # logging.exception() writes the full traceback at ERROR level.
        # This is the ONLY place tracebacks are exposed — never to the client.
        logger.exception(
            "Unhandled exception on %s %s: %s",
            request.method, request.path, exc,
        )
        response = jsonify({
            "success": False,
            "error": {
                "code":    "INTERNAL_SERVER_ERROR",
                "message": "An unexpected error occurred. Please contact support.",
            },
        })
        response.status_code = 500
        return response
