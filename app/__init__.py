"""
app/__init__.py
Flask application factory for Smart Logistics API.
"""
import json
import logging
import time

from flask import Flask, g, jsonify, request
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models.base import Base

logger = logging.getLogger(__name__)


def create_app(db_url: str = "sqlite:///logistics.db") -> Flask:
    """Create and configure the Flask application."""
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = db_url
    app.config["DB_URL"] = db_url

    # ── Database setup ────────────────────────────────────────────────────────
    engine = create_engine(db_url, echo=False)
    Base.metadata.create_all(engine)          # create tables if not exist
    app.config["DB_ENGINE"] = engine
    app.config["DB_SESSION"] = sessionmaker(bind=engine)

    logger.info("Database initialised: %s", db_url)

    # ── Request lifecycle hooks ───────────────────────────────────────────────

    @app.before_request
    def open_db_and_start_timer():
        """Open a DB session and record the request start time."""
        g.start_time = time.time()
        Session = app.config["DB_SESSION"]
        g.db = Session()
        logger.debug("DB session opened for %s %s", request.method, request.path)

    @app.teardown_request
    def close_db(exc=None):
        """Always close the DB session, even if the request raised an exception."""
        db = g.pop("db", None)
        if db is not None:
            db.close()
            logger.debug("DB session closed")

    @app.after_request
    def inject_response_time(response):
        """Inject response_time_ms into every JSON response body."""
        if response.content_type.startswith("application/json"):
            elapsed_ms = round((time.time() - g.get("start_time", time.time())) * 1000, 2)
            data = response.get_json(silent=True)
            if isinstance(data, dict):
                data["response_time_ms"] = elapsed_ms
                response.set_data(json.dumps(data))
        return response

    # ── Health endpoint ───────────────────────────────────────────────────────
    @app.get("/health")
    def health():
        return jsonify({"status": "ok", "service": "smart-logistics-api"}), 200

    # ── Blueprints & error handlers ─────────────────────────────────────────
    from app.api.freight import freight_bp
    from app.api.errors import register_error_handlers
    app.register_blueprint(freight_bp)
    register_error_handlers(app)

    return app
