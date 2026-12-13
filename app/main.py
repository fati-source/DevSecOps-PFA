
import os
import json
import secrets
from pathlib import Path
from collections import Counter
from datetime import datetime

from flask import Flask, jsonify, render_template, request

from app.database import init_db, save_scan, get_scans

app = Flask(__name__)


def load_trivy_report():
    base_dir = Path(__file__).resolve().parent.parent
    report_path = base_dir / "trivy-current.json"

    if not report_path.exists():
        report_path = base_dir / "trivy-report.json"

    counts = Counter({
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0,
        "UNKNOWN": 0
    })

    try:
        with report_path.open("r", encoding="utf-8") as file:
            report = json.load(file)

        for result in report.get("Results", []):
            for vulnerability in result.get("Vulnerabilities", []) or []:
                severity = vulnerability.get("Severity", "UNKNOWN").upper()

                if severity in counts:
                    counts[severity] += 1
                else:
                    counts["UNKNOWN"] += 1

        return {
            "loaded": True,
            "counts": dict(counts),
            "total": sum(counts.values())
        }

    except (OSError, json.JSONDecodeError, TypeError):
        return {
            "loaded": False,
            "counts": dict(counts),
            "total": 0
        }


@app.route("/")
def home():
    return jsonify({
        "message": "Bienvenue dans notre application DevSecOps !",
        "status": "success"
    })


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy"
    })


@app.route("/dashboard")
def dashboard():
    trivy = load_trivy_report()

    return render_template(
    "dashboard.html",
    current_date=datetime.now().strftime("%d/%m/%Y"),
    trivy=trivy,
    scans=get_scans()
)


@app.route("/api/scans", methods=["GET"])
def api_get_scans():
    return jsonify({
        "status": "success",
        "scans": get_scans()
    })


@app.route("/api/scans", methods=["POST"])
def api_save_scan():
    api_token = os.environ.get("API_TOKEN")
    provided_token = request.headers.get("Authorization", "")

    if not api_token:
        return jsonify({
            "error": "API token not configured"
        }), 503

    expected_token = f"Bearer {api_token}"

    if not secrets.compare_digest(provided_token, expected_token):
        return jsonify({
            "error": "Unauthorized"
        }), 401

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "JSON object required"}), 400

    required_fields = [
        "CRITICAL", "HIGH", "MEDIUM", "LOW", "UNKNOWN"
    ]

    if any(field not in data for field in required_fields):
        return jsonify({
            "error": "All severity fields are required"
        }), 400

    counts = {}

    for field in required_fields:
        value = data[field]

        if type(value) is not int or value < 0:
            return jsonify({
                "error": f"Invalid value for {field}"
            }), 400

        counts[field] = value

    scan_id = save_scan(counts)

    return jsonify({
        "status": "success",
        "scan_id": scan_id,
        "message": "Scan saved successfully"
    }), 201


if __name__ == "__main__":
    init_db()

    host = os.environ.get("APP_HOST", "127.0.0.1")
    app.run(host=host, port=5000, debug=False)
