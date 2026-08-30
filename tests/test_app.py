import http.client
import importlib.util
import base64
import json
import sqlite3
import tempfile
import threading
import unittest
import zlib
from pathlib import Path
from uuid import uuid4


PROJECT_DIR = Path(__file__).resolve().parents[1]
SERVER_FILE = PROJECT_DIR / "app" / "server.py"

server_spec = importlib.util.spec_from_file_location("school_report_server", SERVER_FILE)
server_module = importlib.util.module_from_spec(server_spec)
server_spec.loader.exec_module(server_module)

VALID_PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


class QuietReportHandler(server_module.ReportServer):
    def log_message(self, format_text, *args):
        pass


def build_multipart(fields, photo=None):
    boundary = f"----SchoolReportBoundary{uuid4().hex}"
    chunks = []

    for name, value in fields.items():
        chunks.extend(
            [
                f"--{boundary}\r\n".encode("ascii"),
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode("ascii"),
                str(value).encode("utf-8"),
                b"\r\n",
            ]
        )

    if photo is not None:
        filename, content_type, photo_data = photo
        chunks.extend(
            [
                f"--{boundary}\r\n".encode("ascii"),
                (
                    f'Content-Disposition: form-data; name="photo"; '
                    f'filename="{filename}"\r\n'
                ).encode("ascii"),
                f"Content-Type: {content_type}\r\n\r\n".encode("ascii"),
                photo_data,
                b"\r\n",
            ]
        )

    chunks.append(f"--{boundary}--\r\n".encode("ascii"))
    return b"".join(chunks), f"multipart/form-data; boundary={boundary}"


class AppIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.data_dir = Path(self.temp_dir.name) / "data"

        server_module.DATA_DIR = self.data_dir
        server_module.DB_FILE = self.data_dir / "reports.db"
        server_module.UPLOAD_DIR = self.data_dir / "uploads"
        server_module.init_database()

        self.server = server_module.ThreadingHTTPServer(("127.0.0.1", 0), QuietReportHandler)
        self.server.daemon_threads = True
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.port = self.server.server_address[1]

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        self.temp_dir.cleanup()

    def request(self, method, path, body=None, headers=None):
        request_headers = dict(headers or {})
        request_body = body
        if isinstance(body, (dict, list)):
            request_body = json.dumps(body).encode("utf-8")
            request_headers.setdefault("Content-Type", "application/json")

        connection = http.client.HTTPConnection("127.0.0.1", self.port, timeout=5)
        connection.request(method, path, body=request_body, headers=request_headers)
        response = connection.getresponse()
        response_body = response.read()
        response_headers = {name.lower(): value for name, value in response.getheaders()}
        connection.close()

        response_data = response_body
        if "application/json" in response_headers.get("content-type", "") and response_body:
            response_data = json.loads(response_body.decode("utf-8"))
        return response.status, response_headers, response_data

    def valid_report(self, **overrides):
        report = {
            "studentName": "Audit Student",
            "location": "Y Block",
            "issueType": "Broken furniture",
            "priority": "Medium",
            "description": "A chair leg is loose near the library entrance.",
        }
        report.update(overrides)
        return report

    def submit_json_report(self, **overrides):
        return self.request("POST", "/api/reports", self.valid_report(**overrides))

    def test_pages_and_security_headers(self):
        status, headers, body = self.request("GET", "/student")
        self.assertEqual(200, status)
        self.assertIn(b"Track a Report", body)
        self.assertEqual("DENY", headers["x-frame-options"])
        self.assertEqual("nosniff", headers["x-content-type-options"])
        self.assertEqual("no-referrer", headers["referrer-policy"])
        self.assertEqual("no-store", headers["cache-control"])
        self.assertIn("default-src 'self'", headers["content-security-policy"])

        status, _, body = self.request("GET", "/teacher?key=teacher123")
        self.assertEqual(200, status)
        self.assertIn(b"Teacher Dashboard", body)

    def test_teacher_api_requires_key_and_hides_tracking_reference(self):
        status, _, data = self.request("GET", "/api/reports")
        self.assertEqual(403, status)
        self.assertEqual("Teacher access required.", data["error"])

        status, _, _ = self.submit_json_report()
        self.assertEqual(201, status)

        status, _, data = self.request(
            "GET", "/api/reports", headers={"X-Teacher-Key": "wrong"}
        )
        self.assertEqual(403, status)
        self.assertEqual("Teacher access required.", data["error"])

        status, headers, reports = self.request(
            "GET", "/api/reports", headers={"X-Teacher-Key": "teacher123"}
        )
        self.assertEqual(200, status)
        self.assertEqual("no-store", headers["cache-control"])
        self.assertEqual(1, len(reports))
        self.assertNotIn("trackingReference", reports[0])

    def test_valid_submission_returns_private_tracking_reference(self):
        status, headers, report = self.submit_json_report()
        self.assertEqual(201, status)
        self.assertEqual("Pending", report["status"])
        self.assertEqual(32, len(report["trackingReference"]))
        self.assertTrue(server_module.tracking_reference_is_valid(report["trackingReference"]))
        self.assertEqual("no-store", headers["cache-control"])

        status, _, tracked = self.request(
            "POST",
            "/api/track",
            {"trackingReference": report["trackingReference"]},
        )
        self.assertEqual(200, status)
        self.assertEqual(
            {"issueType", "location", "status", "createdAt"},
            set(tracked),
        )
        self.assertEqual("Pending", tracked["status"])
        self.assertNotIn("studentName", tracked)
        self.assertNotIn("description", tracked)
        self.assertNotIn("photoUrl", tracked)

    def test_tracking_rejects_invalid_and_unknown_references(self):
        status, _, data = self.request(
            "POST", "/api/track", {"trackingReference": "too-short"}
        )
        self.assertEqual(400, status)
        self.assertEqual("Enter a valid tracking reference.", data["error"])

        status, _, data = self.request(
            "POST", "/api/track", {"trackingReference": "0" * 32}
        )
        self.assertEqual(404, status)
        self.assertEqual("Tracking reference not found.", data["error"])

    def test_teacher_status_update_is_visible_to_student_tracking(self):
        _, _, report = self.submit_json_report()
        report_id = report["id"]
        tracking_reference = report["trackingReference"]

        status, _, updated = self.request(
            "PATCH",
            f"/api/reports/{report_id}/status",
            {"status": "Under Repair"},
            {"X-Teacher-Key": "teacher123"},
        )
        self.assertEqual(200, status)
        self.assertEqual("Under Repair", updated["status"])

        status, _, tracked = self.request(
            "POST", "/api/track", {"trackingReference": tracking_reference}
        )
        self.assertEqual(200, status)
        self.assertEqual("Under Repair", tracked["status"])

    def test_report_validation_and_malformed_json(self):
        status, _, data = self.submit_json_report(studentName="")
        self.assertEqual(400, status)
        self.assertEqual("All fields are required.", data["error"])

        status, _, data = self.submit_json_report(studentName="A" * 81)
        self.assertEqual(400, status)
        self.assertEqual("studentName is too long.", data["error"])

        invalid_choices = (
            ("location", "Hidden roof", "Select a valid location."),
            ("issueType", "Anything", "Select a valid issue type."),
            ("priority", "Emergency", "Select a valid priority."),
        )
        for field, value, expected_error in invalid_choices:
            with self.subTest(field=field):
                status, _, data = self.submit_json_report(**{field: value})
                self.assertEqual(400, status)
                self.assertEqual(expected_error, data["error"])

        status, _, data = self.request(
            "POST",
            "/api/reports",
            b"{not-json",
            {"Content-Type": "application/json"},
        )
        self.assertEqual(400, status)
        self.assertEqual("Invalid report data.", data["error"])

        surrogate_body = (
            b'{"studentName":"\\ud800","location":"Library",'
            b'"issueType":"Broken furniture","priority":"Medium",'
            b'"description":"Unsafe chair"}'
        )
        status, _, data = self.request(
            "POST",
            "/api/reports",
            surrogate_body,
            {"Content-Type": "application/json"},
        )
        self.assertEqual(400, status)
        self.assertEqual("Invalid report text.", data["error"])

        status, _, reports = self.request("GET", "/api/reports?key=teacher123")
        self.assertEqual(200, status)
        self.assertEqual([], reports)

    def test_json_endpoints_reject_wrong_content_type(self):
        report_body = json.dumps(self.valid_report()).encode("utf-8")
        status, _, data = self.request(
            "POST",
            "/api/reports",
            report_body,
            {"Content-Type": "text/plain"},
        )
        self.assertEqual(415, status)
        self.assertEqual(
            "Content-Type must be application/json or multipart/form-data.",
            data["error"],
        )

        status, _, data = self.request(
            "POST",
            "/api/track",
            json.dumps({"trackingReference": "0" * 32}).encode("utf-8"),
            {"Content-Type": "text/plain"},
        )
        self.assertEqual(415, status)
        self.assertEqual("Content-Type must be application/json.", data["error"])

        status, _, data = self.request(
            "PATCH",
            "/api/reports/100/status?key=teacher123",
            json.dumps({"status": "Resolved"}).encode("utf-8"),
            {"Content-Type": "text/plain"},
        )
        self.assertEqual(415, status)
        self.assertEqual("Content-Type must be application/json.", data["error"])

        status, _, data = self.submit_json_report(studentName=None)
        self.assertEqual(400, status)
        self.assertEqual("Invalid report data.", data["error"])

    def test_invalid_status_and_invalid_report_id(self):
        status, _, data = self.request(
            "PATCH",
            "/api/reports/not-a-number/status?key=teacher123",
            {"status": "Resolved"},
        )
        self.assertEqual(400, status)
        self.assertEqual("Invalid report ID.", data["error"])

        for method, path in (
            ("PATCH", f"/api/reports/{'9' * 100}/status?key=teacher123"),
            ("DELETE", f"/api/reports/{'9' * 100}?key=teacher123"),
        ):
            body = {"status": "Resolved"} if method == "PATCH" else None
            status, _, data = self.request(method, path, body)
            self.assertEqual(400, status)
            self.assertEqual("Invalid report ID.", data["error"])

        status, _, data = self.request(
            "PATCH",
            "/api/reports/100/status?key=teacher123",
            {"status": "Unknown"},
        )
        self.assertEqual(400, status)
        self.assertEqual("Invalid status.", data["error"])

        status, _, data = self.request(
            "PATCH",
            "/api/reports/100/status?key=teacher123",
            ["Resolved"],
        )
        self.assertEqual(400, status)
        self.assertEqual("Invalid status data.", data["error"])

    def test_delete_removes_report_and_tracking_access(self):
        _, _, report = self.submit_json_report()

        status, headers, _ = self.request(
            "DELETE", f"/api/reports/{report['id']}?key=teacher123"
        )
        self.assertEqual(204, status)
        self.assertEqual("no-store", headers["cache-control"])

        status, _, data = self.request(
            "POST", "/api/track", {"trackingReference": report["trackingReference"]}
        )
        self.assertEqual(404, status)
        self.assertEqual("Tracking reference not found.", data["error"])

    def test_fake_image_is_rejected(self):
        body, content_type = build_multipart(
            self.valid_report(),
            ("fake.jpg", "image/jpeg", b"This is text, not a JPEG."),
        )
        status, _, data = self.request(
            "POST", "/api/reports", body, {"Content-Type": content_type}
        )
        self.assertEqual(400, status)
        self.assertEqual("The uploaded file is not a valid image.", data["error"])

    def test_incomplete_image_structures_are_rejected(self):
        def png_chunk(chunk_type, chunk_data):
            crc = zlib.crc32(chunk_type)
            crc = zlib.crc32(chunk_data, crc) & 0xFFFFFFFF
            return (
                len(chunk_data).to_bytes(4, "big")
                + chunk_type
                + chunk_data
                + crc.to_bytes(4, "big")
            )

        empty_idat_png = (
            b"\x89PNG\r\n\x1a\n"
            + png_chunk(
                b"IHDR",
                (1).to_bytes(4, "big")
                + (1).to_bytes(4, "big")
                + b"\x08\x02\x00\x00\x00",
            )
            + png_chunk(b"IDAT", b"")
            + png_chunk(b"IEND", b"")
        )

        empty_scan_jpeg = (
            b"\xff\xd8"
            + b"\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00"
            + b"\xff\xda\x00\x08\x01\x01\x00\x00\x3f\x00"
            + b"\xff\xd9"
        )

        vp8_header = (
            b"\x30\x00\x00\x9d\x01\x2a\x01\x00\x01\x00"
        )
        vp8_chunk = b"VP8 " + len(vp8_header).to_bytes(4, "little") + vp8_header
        vp8_without_payload = (
            b"RIFF"
            + (len(vp8_chunk) + 4).to_bytes(4, "little")
            + b"WEBP"
            + vp8_chunk
        )

        vp8l_header = b"\x2f\x00\x00\x00\x00"
        vp8l_chunk = b"VP8L" + len(vp8l_header).to_bytes(4, "little") + vp8l_header
        vp8l_without_payload = (
            b"RIFF"
            + (len(vp8l_chunk) + 4).to_bytes(4, "little")
            + b"WEBP"
            + vp8l_chunk
            + b"\x00"
        )

        vp8x_chunk = b"VP8X" + (10).to_bytes(4, "little") + (b"\x00" * 10)
        vp8x_without_image = (
            b"RIFF"
            + (len(vp8x_chunk) + 4).to_bytes(4, "little")
            + b"WEBP"
            + vp8x_chunk
        )

        incomplete_images = (
            ("header-only.png", "image/png", b"\x89PNG\r\n\x1a\nnot-an-image"),
            ("empty-image-data.png", "image/png", empty_idat_png),
            ("empty-scan.jpg", "image/jpeg", empty_scan_jpeg),
            ("empty-vp8.webp", "image/webp", vp8_without_payload),
            ("empty-vp8l.webp", "image/webp", vp8l_without_payload),
            ("header-only.webp", "image/webp", vp8x_without_image),
        )
        for filename, media_type, payload in incomplete_images:
            with self.subTest(filename=filename):
                body, content_type = build_multipart(
                    self.valid_report(),
                    (filename, media_type, payload),
                )
                status, _, data = self.request(
                    "POST", "/api/reports", body, {"Content-Type": content_type}
                )
                self.assertEqual(400, status)
                self.assertEqual(
                    "The uploaded file is not a valid image.", data["error"]
                )

    def test_valid_photo_is_protected_and_deleted_with_report(self):
        png_data = VALID_PNG
        body, content_type = build_multipart(
            self.valid_report(),
            ("evidence.png", "image/png", png_data),
        )
        status, _, report = self.request(
            "POST", "/api/reports", body, {"Content-Type": content_type}
        )
        self.assertEqual(201, status)
        self.assertTrue(report["photoUrl"].startswith("/uploads/"))

        saved_photo = server_module.UPLOAD_DIR / Path(report["photoUrl"]).name
        self.assertTrue(saved_photo.is_file())

        status, _, _ = self.request("GET", report["photoUrl"])
        self.assertEqual(403, status)

        status, headers, content = self.request(
            "GET", report["photoUrl"], headers={"X-Teacher-Key": "teacher123"}
        )
        self.assertEqual(200, status)
        self.assertEqual(png_data, content)
        self.assertEqual("private, no-store", headers["cache-control"])

        status, _, _ = self.request(
            "DELETE",
            f"/api/reports/{report['id']}",
            headers={"X-Teacher-Key": "teacher123"},
        )
        self.assertEqual(204, status)
        self.assertFalse(saved_photo.exists())

    def test_upload_path_traversal_is_not_exposed(self):
        status, _, _ = self.request("GET", "/uploads/../server.py?key=teacher123")
        self.assertEqual(404, status)

    def test_new_database_starts_empty_and_unusual_fixture_remains_readable(self):
        status, _, reports = self.request("GET", "/api/reports?key=teacher123")
        self.assertEqual(200, status)
        self.assertEqual([], reports)

        # Old databases can contain values that are outside the current form
        # choices. Migration must preserve and display those rows, while new
        # API submissions are validated against the current choices.
        tracking_token = server_module.generate_tracking_reference()
        with server_module.get_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO reports (
                    student_name, location, issue_type, priority,
                    description, status, photo_path, tracking_token, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "Robustness Fixture",
                    "ASIA",
                    "EMOTIONAL DAMAGE",
                    "FAILER",
                    "Temporary unusual-value regression fixture.",
                    "Pending",
                    None,
                    tracking_token,
                    "Legacy fixture time",
                ),
            )
            created_id = cursor.lastrowid

        status, _, reports = self.request("GET", "/api/reports?key=teacher123")
        self.assertEqual(200, status)
        stored = next(report for report in reports if report["id"] == created_id)
        self.assertEqual("ASIA", stored["location"])
        self.assertEqual("EMOTIONAL DAMAGE", stored["issueType"])
        self.assertEqual("FAILER", stored["priority"])


class MigrationTests(unittest.TestCase):
    def test_old_database_receives_status_photo_and_tracking_migration(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            data_dir = Path(temp_dir) / "data"
            data_dir.mkdir()
            database_file = data_dir / "reports.db"

            connection = sqlite3.connect(database_file)
            connection.execute(
                """
                CREATE TABLE reports (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_name TEXT NOT NULL,
                    location TEXT NOT NULL,
                    issue_type TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    description TEXT NOT NULL,
                    status TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            connection.execute(
                """
                INSERT INTO reports (
                    student_name, location, issue_type, priority,
                    description, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "Migration Student",
                    "Hall",
                    "Water leak",
                    "High",
                    "Old saved report",
                    "Completed",
                    "OLD_DATE",
                ),
            )
            connection.commit()
            connection.close()

            server_module.DATA_DIR = data_dir
            server_module.DB_FILE = database_file
            server_module.UPLOAD_DIR = data_dir / "uploads"
            server_module.init_database()

            connection = sqlite3.connect(database_file)
            connection.row_factory = sqlite3.Row
            columns = {
                row["name"]
                for row in connection.execute("PRAGMA table_info(reports)").fetchall()
            }
            row = connection.execute("SELECT * FROM reports").fetchone()
            indexes = connection.execute("PRAGMA index_list(reports)").fetchall()
            connection.close()

            self.assertIn("photo_path", columns)
            self.assertIn("tracking_token", columns)
            self.assertEqual("Resolved", row["status"])
            self.assertTrue(server_module.tracking_reference_is_valid(row["tracking_token"]))
            self.assertTrue(any(index[1] == "idx_reports_tracking_token" for index in indexes))


if __name__ == "__main__":
    unittest.main(verbosity=2)
