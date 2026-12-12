"""Local report receiver: run on the host machine (outside Docker)."""
import json
import os
from datetime import datetime

from flask import Flask, jsonify, request

app = Flask(__name__)
OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "received_reports")
os.makedirs(OUT_DIR, exist_ok=True)


@app.route("/report", methods=["POST"])
def receive_report():
    report = request.get_json(silent=True)
    if report is None:
        return jsonify({"status": "error", "message": "JSON body required"}), 400
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    name = f"build-{report.get('build_number', 'x')}-{report.get('result', 'UNKNOWN')}-{stamp}.json"
    with open(os.path.join(OUT_DIR, name), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    with open(os.path.join(OUT_DIR, "latest-report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(f"[receiver] build #{report.get('build_number')} result={report.get('result')} "
          f"passed={report.get('passed')} failed={report.get('failed')} -> {name}")
    return jsonify({"status": "received", "file": name}), 200


@app.route("/reports", methods=["GET"])
def list_reports():
    return jsonify(sorted(os.listdir(OUT_DIR)))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
