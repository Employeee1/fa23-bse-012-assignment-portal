"""Build a JSON report from the JUnit XML produced by pytest (actual test results)."""
import json
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

junit_path = sys.argv[1] if len(sys.argv) > 1 else "reports/junit.xml"
out_path = sys.argv[2] if len(sys.argv) > 2 else "reports/test-report.json"

report = {
    "student_name": "Abeera",
    "registration_number": "FA23-BSE-012",
    "job_name": os.getenv("JOB_NAME", "local"),
    "build_number": os.getenv("BUILD_NUMBER", "0"),
    "build_url": os.getenv("BUILD_URL", ""),
    "agent_name": os.getenv("NODE_NAME", "local"),
    "git_commit": os.getenv("GIT_COMMIT", ""),
    "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "total": 0, "passed": 0, "failed": 0, "errors": 0, "skipped": 0,
    "tests": [],
}

if os.path.exists(junit_path):
    root = ET.parse(junit_path).getroot()
    for case in root.iter("testcase"):
        if case.find("failure") is not None:
            status, node = "failed", case.find("failure")
        elif case.find("error") is not None:
            status, node = "error", case.find("error")
        elif case.find("skipped") is not None:
            status, node = "skipped", None
        else:
            status, node = "passed", None
        report["tests"].append({
            "name": case.get("name"),
            "classname": case.get("classname"),
            "time": float(case.get("time", 0)),
            "status": status,
            "message": node.get("message", "") if node is not None else "",
        })
    t = report["tests"]
    report["total"] = len(t)
    report["passed"] = sum(x["status"] == "passed" for x in t)
    report["failed"] = sum(x["status"] == "failed" for x in t)
    report["errors"] = sum(x["status"] == "error" for x in t)
    report["skipped"] = sum(x["status"] == "skipped" for x in t)
    report["result"] = "SUCCESS" if report["failed"] == 0 and report["errors"] == 0 else "FAILURE"
else:
    report["result"] = "FAILURE"
    report["note"] = f"{junit_path} not found - tests did not run"

os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(report, f, indent=2)
print(json.dumps({k: report[k] for k in ("result", "total", "passed", "failed", "errors")}))
