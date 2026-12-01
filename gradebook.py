"""HTTP API server for gradebook-service with strict error handling and types."""

import json
import logging
import sys
from collections.abc import Callable
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

import models
from errors import ConflictError, NotFoundError, ValidationError
from rules import ensure_weight_fits

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

DATA = Path("gradebook.json")
DEFAULT_PORT = 8000

STATE: dict[str, Any] = {
    "students": {},
    "assessments": {},
    "marks": [],
}


def load() -> dict[str, Any]:
    """Load gradebook from disk; return default dict if file absent."""
    if not DATA.exists():
        return {"students": {}, "assessments": {}, "marks": []}
    data = json.loads(DATA.read_text(encoding="utf-8"))
    if isinstance(data, dict):
        return {
            "students": data.get("students", {}),
            "assessments": data.get("assessments", {}),
            "marks": data.get("marks", []),
        }
    return {"students": {}, "assessments": {}, "marks": []}

def save() -> None:
    """Save gradebook state to disk file."""
    DATA.write_text(json.dumps(STATE, indent=2), encoding="utf-8")



def pct(state: dict[str, Any], sid: str) -> str:
    """Return a student's weighted percentage as a string."""
    has_mark = False
    total = 0.0
    for mark in state["marks"]:
        if mark["student"] == sid:
            aid = mark["assessment"]
            if aid in state["assessments"]:
                has_mark = True
                assessment = state["assessments"][aid]
                total += (mark["score"] / assessment["total"]) * assessment["weight"]
    if not has_mark:
        return "0"
    return str(round(total, 1))


def now() -> str:
    """Return the current timestamp as a formatted string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def add_assessment(
    state: dict[str, Any],
    assessment: models.Assessment,
    save: Callable[[], None],
) -> dict[str, Any]:
    """Validate and store an assessment; ensure total weight fits within 100."""
    if assessment.id in state["assessments"]:
        raise ConflictError("assessment id already exists")
    existing_weights = [ass["weight"] for ass in state["assessments"].values()]
    ensure_weight_fits(existing_weights, assessment.weight)
    ass_dict: dict[str, Any] = {
        "id": assessment.id,
        "title": assessment.title,
        "weight": assessment.weight,
        "total": assessment.total,
    }
    state["assessments"][assessment.id] = ass_dict
    try:
        save()
    except OSError:
        del state["assessments"][assessment.id]
        logger.warning("could not save assessment %s; change rolled back", assessment.id)
        raise
    return ass_dict


def add_mark(
    state: dict[str, Any],
    mark: models.Mark,
    now: Callable[[], str],
    save: Callable[[], None],
) -> dict[str, Any]:
    """Validate and append a mark; raise on bad data; call save on success."""
    # All checks come first, so a rejected mark leaves no trace.
    if mark.student not in state["students"]:
        raise NotFoundError("unknown student")
    if mark.assessment not in state["assessments"]:
        raise NotFoundError("unknown assessment")
    ass = state["assessments"][mark.assessment]
    if mark.score > ass["total"]:
        raise ValidationError("score is above total")
    state["marks"] = [
        m for m in state["marks"]
        if not (m["student"] == mark.student and m["assessment"] == mark.assessment)
    ]
    mark_dict: dict[str, Any] = {
        "student": mark.student,
        "assessment": mark.assessment,
        "score": mark.score,
        "at": now(),
    }
    state["marks"].append(mark_dict)
    save()
    return mark_dict


def handle_get(path: str) -> tuple[int, Any]:
    """Handle HTTP GET routes."""
    if path == "/students":
        return 200, list(STATE["students"].values())
    if path.startswith("/students/"):
        sid = path.split("?", 1)[0].rstrip("/").removeprefix("/students/")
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
        save()
        return 200, STATE["students"][st.id]

    if path == "/assessments":
        ass = models.parse_assessment(body)
        ass_dict = add_assessment(STATE, ass, save)
        return 200, ass_dict

    if path == "/marks":
        mk = models.parse_mark(body)
        mark_dict = add_mark(STATE, mk, now, save)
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

    def _read_json(self) -> str:
        """Read the request body as a UTF-8 string."""
        length_hdr = self.headers.get("Content-Length", "")
        try:
            length = int(length_hdr)
        except ValueError:
            raise ValidationError("Content-Length is not a number") from None
        try:
            return self.rfile.read(length).decode("utf-8")
        except UnicodeDecodeError as exc:
            raise ValidationError("body is not valid UTF-8") from exc

    def dispatch(self, method: str) -> None:
        """Dispatch HTTP requests with error boundary mapping."""
        try:
            if method == "GET":
                status, body = handle_get(self.path)
            elif method == "POST":
                raw_body = self._read_json()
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
    port_str = sys.argv[1] if len(sys.argv) > 1 else str(DEFAULT_PORT)
    try:
        port = int(port_str)
        if not (1 <= port <= 65535):
            raise ValueError()
    except ValueError:
        raise SystemExit(f"invalid port number: {port_str}") from None

    STATE.update(load())
    logger.info("gradebook listening on %s", port)
    server = HTTPServer(("localhost", port), GradebookHandler)
    server.serve_forever()


if __name__ == "__main__":
    main()
