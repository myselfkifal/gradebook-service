"""Exit with zero when a trailing-slash student URL works."""

import http.client
import http.server
import sys
import threading
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gradebook


def main() -> int:
    gradebook.STATE = {
        "students": {"S1": {"id": "S1", "name": "Ayesha", "joined": "2026-01-01"}},
        "assessments": {},
        "marks": [],
    }
    handler = getattr(gradebook, "Handler", None) or gradebook.GradebookHandler
    server = http.server.HTTPServer(("127.0.0.1", 0), handler)
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=5)
    try:
        connection.request("GET", "/students/S1/")
        response = connection.getresponse()
        status = response.status
        response.read()
        print("GET /students/S1/ ->", status)
        return 0 if status == 200 else 1
    finally:
        connection.close()
        server.shutdown()
        server.server_close()
        worker.join()


if __name__ == "__main__":
    raise SystemExit(main())
