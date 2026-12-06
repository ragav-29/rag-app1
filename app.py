import os
import logging
from datetime import datetime, timezone

from flask import Flask, jsonify, request, g
from werkzeug.exceptions import HTTPException

app = Flask(__name__)

APP_NAME = os.getenv("APP_NAME", "flask-argocd")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
APP_ENV = os.getenv("APP_ENV", "production")

logging.basicConfig(
    level=os.getenv("LOG_LEVEL", "INFO"),
    format="%(asctime)s %(levelname)s %(name)s %(message)s"
)

logger = logging.getLogger(APP_NAME)


@app.before_request
def before_request():
    g.started = datetime.now(timezone.utc)
    logger.info(
        "Request received: %s %s",
        request.method,
        request.path
    )


@app.after_request
def after_request(response):
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Cache-Control"] = "no-store"

    duration = (
        datetime.now(timezone.utc) - g.started
    ).total_seconds()

    logger.info(
        "Request completed: %s %s status=%s duration=%.4f",
        request.method,
        request.path,
        response.status_code,
        duration
    )

    return response


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "success": True,
        "message": "Argo CD: Basics to Production",
        "application": APP_NAME,
        "version": APP_VERSION,
        "environment": APP_ENV,
        "gateway": "Traefik",
        "deployment": "Kubernetes GitOps via Argo CD",
        "timestamp": datetime.now(timezone.utc).isoformat()
    })


@app.route("/health/live", methods=["GET"])
def liveness():
    return jsonify({"status": "alive"}), 200


@app.route("/health/ready", methods=["GET"])
def readiness():
    return jsonify({"status": "ready"}), 200


@app.route("/api/v1/info", methods=["GET"])
def info():
    return jsonify({
        "application": APP_NAME,
        "version": APP_VERSION,
        "platform": "Kubernetes",
        "gateway": "Traefik",
        "deployment_tool": "Argo CD"
    })


@app.errorhandler(HTTPException)
def handle_http_error(error):
    return jsonify({
        "success": False,
        "error": error.name,
        "message": error.description
    }), error.code


@app.errorhandler(Exception)
def handle_error(error):
    logger.exception("Unexpected application error")

    return jsonify({
        "success": False,
        "error": "Internal Server Error",
        "message": "An unexpected error occurred"
    }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "5000")),
        debug=False
    )
