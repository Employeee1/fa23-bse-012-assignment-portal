"""POST the JSON report to the local report receiver."""
import sys
import urllib.request

path = sys.argv[1] if len(sys.argv) > 1 else "reports/test-report.json"
url = sys.argv[2] if len(sys.argv) > 2 else "http://host.docker.internal:5001/report"

with open(path, "rb") as f:
    body = f.read()
req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
with urllib.request.urlopen(req, timeout=15) as resp:
    print(resp.status, resp.read().decode())
