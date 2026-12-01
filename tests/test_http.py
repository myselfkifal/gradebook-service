"""HTTP regression tests for student URLs."""

import http.client
import http.server
import json
import threading
from collections.abc import Iterator
from typing import Any

import pytest

import gradebook


@pytest.fixture
def port(state: dict[str, Any], monkeypatch: pytest.MonkeyPatch) -> Iterator[int]:
    monkeypatch.setattr(gradebook, "STATE", state)
    server = http.server.HTTPServer(("127.0.0.1", 0), gradebook.GradebookHandler)
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        yield server.server_port
    finally:
        server.shutdown()
        server.server_close()
        worker.join()


def send(
    port: int, method: str, path: str, body: bytes | None = None
) -> tuple[int, bytes]:
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    try:
        connection.request(method, path, body=body)
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


@pytest.mark.parametrize(
    "path", ["/students/S1", "/students/S1/", "/students/S1?format=json"]
)
def test_student_is_found_with_url_variants(port: int, path: str) -> None:
    status, _ = send(port, "GET", path)
    assert status == 200


def test_body_that_is_not_utf8_is_a_bad_request(port: int) -> None:
    status, _ = send(port, "POST", "/students", b"\x80\x81\x82")
    assert status == 400


def test_report_lists_students_and_percentages_in_insertion_order(
    port: int, state: dict[str, Any]
) -> None:
    state["students"] = {
        "S2": {"id": "S2", "name": "Bilal"},
        "S1": {"id": "S1", "name": "Ayesha"},
    }
    state["assessments"] = {
        "A1": {"id": "A1", "title": "Quiz", "weight": 10, "total": 20}
    }
    state["marks"] = [{"student": "S2", "assessment": "A1", "score": 15}]

    status, body = send(port, "GET", "/report")

    assert status == 200
    assert json.loads(body) == [
        {"student": {"id": "S2", "name": "Bilal"}, "percentage": 7.5},
        {"student": {"id": "S1", "name": "Ayesha"}, "percentage": 0.0},
    ]
