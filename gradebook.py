"""HTTP API server for gradebook-service with strict error handling and types."""

import json
import logging
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

import models
from errors import ConflictError, NotFoundError, ValidationError

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATA_FILE = Path("gradebook.json")

STATE: dict[str, Any] = {
    "students": {},
    "assessments": {},
    "marks": [],
}


def load_state() -> None:
    """Load gradebook state from disk file."""
    if not DATA_FILE.exists():
        return
    try:
        data = json.loads(DATA_FILE.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            STATE["students"] = data.get("students", {})
            STATE["assessments"] = data.get("assessments", {})
            STATE["marks"] = data.get("marks", [])
    except Exception as err:
        raise SystemExit(f"gradebook.json exists but is not valid JSON: {err}") from err


def save_state() -> None:
    """Save gradebook state to disk file."""
    DATA_FILE.write_text(json.dumps(STATE, indent=2), encoding="utf-8")



def pct(student_id: str) -> str:
    """Return the weighted percentage score for a student as a string."""
    has_mark = False
    total = 0.0
    for mark in STATE["marks"]:
        if mark["student"] == student_id:
            aid = mark["assessment"]
            if aid in STATE["assessments"]:
                has_mark = True
                ass = STATE["assessments"][aid]
                total += (mark["score"] / ass["total"]) * ass["weight"]
    if not has_mark:
        return "0"
    return str(round(total, 1))

def handle_get(path: str) -> tuple[int, Any]:
    """Handle HTTP GET routes."""
    if path == "/students":
        return 200, list(STATE["students"].values())
    if path.startswith("/students/"):
        sid = path.split("/students/", 1)[1]
        if sid not in STATE["students"]:
            raise NotFoundError("student not found")
        return 200, STATE["students"][sid]
    if path == "/assessments":
        return 200, list(STATE["assessments"].values())
    if path == "/marks":
        return 200, STATE["marks"]
    if path == "/report":
        report = []
        for sid, student in STATE["students"].items():
            total_weighted_percentage = 0.0
            for mark in STATE["marks"]:
                if mark["student"] == sid:
                    aid = mark["assessment"]
                    if aid in STATE["assessments"]:
                        ass = STATE["assessments"][aid]
                        pct = (mark["score"] / ass["total"]) * ass["weight"]
                        total_weighted_percentage += pct
            report.append({
                "student": student,
                "percentage": round(total_weighted_percentage, 2),
            })
        return 200, report
    raise NotFoundError("unknown route")


def handle_post(path: str, raw_body: str) -> tuple[int, Any]:
    """Handle HTTP POST routes."""
    try:
        body = json.loads(raw_body)
    except json.JSONDecodeError:
        raise ValidationError("body is not valid JSON") from None

    if path == "/students":
        st = models.parse_student(body)
        if st.id in STATE["students"]:
            raise ConflictError("student id already exists")
        STATE["students"][st.id] = {"id": st.id, "name": st.name}
        save_state()
        return 200, STATE["students"][st.id]

    if path == "/assessments":
        ass = models.parse_assessment(body)
        if ass.id in STATE["assessments"]:
            raise ConflictError("assessment id already exists")
        STATE["assessments"][ass.id] = {
            "id": ass.id,
            "title": ass.title,
            "weight": ass.weight,
            "total": ass.total,
        }
        save_state()
        return 200, STATE["assessments"][ass.id]

    if path == "/marks":
        mk = models.parse_mark(body)
        if mk.student not in STATE["students"]:
            raise NotFoundError("unknown student")
        if mk.assessment not in STATE["assessments"]:
            raise NotFoundError("unknown assessment")
        ass = STATE["assessments"][mk.assessment]
        if mk.score > ass["total"]:
            raise ValidationError("score is above total")
        mark_dict = {
            "student": mk.student,
            "assessment": mk.assessment,
            "score": mk.score,
        }
        STATE["marks"].append(mark_dict)
        save_state()
        return 200, mark_dict

    raise NotFoundError("unknown route")


class GradebookHandler(BaseHTTPRequestHandler):
    """HTTP request handler for gradebook API."""

    def send_json(self, status: int, data: Any) -> None:
        """Send JSON response."""
        body_bytes = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body_bytes)))
        self.end_headers()
        self.wfile.write(body_bytes)

    def dispatch(self, method: str) -> None:
        """Dispatch HTTP requests with error boundary mapping."""
        try:
            if method == "GET":
                status, body = handle_get(self.path)
            elif method == "POST":
                length_hdr = self.headers.get("Content-Length", "")
                try:
                    length = int(length_hdr)
                except ValueError:
                    raise ValidationError("Content-Length is not a number") from None
                raw_body = self.rfile.read(length).decode("utf-8")
                status, body = handle_post(self.path, raw_body)
            else:
                raise NotFoundError("method not supported")
            self.send_json(status, body)
        except ValidationError as err:
            self.send_json(400, {"error": str(err)})
        except ConflictError as err:
            self.send_json(409, {"error": str(err)})
        except NotFoundError as err:
            self.send_json(404, {"error": str(err)})
        except Exception:
            logger.exception("Unhandled error")
            self.send_json(500, {"error": "internal error"})

    def do_GET(self) -> None:
        """Handle GET requests."""
        self.dispatch("GET")

    def do_POST(self) -> None:
        """Handle POST requests."""
        self.dispatch("POST")


def main() -> None:
    """Main entrypoint for gradebook service."""
    port_str = sys.argv[1] if len(sys.argv) > 1 else "8000"
    try:
        port = int(port_str)
        if not (1 <= port <= 65535):
            raise ValueError()
    except ValueError:
        raise SystemExit(f"invalid port number: {port_str}") from None

    load_state()
    logger.info("gradebook listening on %s", port)
    server = HTTPServer(("localhost", port), GradebookHandler)
    server.serve_forever()


if __name__ == "__main__":
    main()
