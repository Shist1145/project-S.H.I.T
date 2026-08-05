from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from contextlib import contextmanager
from email.parser import BytesParser
from email.policy import default
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse
import json
import sqlite3
from datetime import datetime
from uuid import uuid4


# Basic file and server settings.
APP_DIR = Path(__file__).resolve().parent
PROJECT_DIR = APP_DIR.parent
STATIC_DIR = APP_DIR / "static"
DATA_DIR = PROJECT_DIR / "data"
STUDENT_FILE = STATIC_DIR / "student.html"
TEACHER_FILE = STATIC_DIR / "teacher.html"
DB_FILE = DATA_DIR / "reports.db"
UPLOAD_DIR = DATA_DIR / "uploads"
HOST = "127.0.0.1"
PORT = 8000
TEACHER_KEY = "teacher123"
MAX_JSON_BYTES = 10000
MAX_PHOTO_BYTES = 5 * 1024 * 1024
MAX_MULTIPART_BYTES = MAX_PHOTO_BYTES + 100000
PHOTO_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}
MAX_FIELD_LENGTHS = {
    "studentName": 80,
    "location": 100,
    "issueType": 80,
    "priority": 30,
    "description": 600,
}
VALID_STATUSES = ("Pending", "Under Repair", "Resolved")
TRACKING_REFERENCE_LENGTH = 32


# Create one private reference for student status tracking.
def generate_tracking_reference():
    return uuid4().hex


# Check the format before using a tracking reference in a query.
def tracking_reference_is_valid(value):
    return (
        len(value) == TRACKING_REFERENCE_LENGTH
        and all(character in "0123456789abcdef" for character in value)
    )


# Open the SQLite database and close it after use.
@contextmanager
def get_connection():
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


# Add new fields to an old database and update old records.
def migrate_report_data(connection):
    columns = {
        row["name"]
        for row in connection.execute("PRAGMA table_info(reports)").fetchall()
    }
    if "status" not in columns:
        connection.execute(
            "ALTER TABLE reports ADD COLUMN status TEXT NOT NULL DEFAULT 'Pending'"
        )
    if "photo_path" not in columns:
        connection.execute("ALTER TABLE reports ADD COLUMN photo_path TEXT")
    if "tracking_token" not in columns:
        connection.execute("ALTER TABLE reports ADD COLUMN tracking_token TEXT")

    old_status_names = {
        "In Progress": "Under Repair",
        "Completed": "Resolved",
    }
    for old_status, new_status in old_status_names.items():
        connection.execute(
            "UPDATE reports SET status = ? WHERE status = ?",
            (new_status, old_status),
        )

    rows_without_tracking = connection.execute(
        """
        SELECT id FROM reports
        WHERE tracking_token IS NULL OR tracking_token = ''
        """
    ).fetchall()
    for row in rows_without_tracking:
        connection.execute(
            "UPDATE reports SET tracking_token = ? WHERE id = ?",
            (generate_tracking_reference(), row["id"]),
        )

    connection.execute(
        """
        CREATE UNIQUE INDEX IF NOT EXISTS idx_reports_tracking_token
        ON reports(tracking_token)
        """
    )


# Create table, update old data, and add test data.
def init_database():
    DATA_DIR.mkdir(exist_ok=True)
    UPLOAD_DIR.mkdir(exist_ok=True)

    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_name TEXT NOT NULL,
                location TEXT NOT NULL,
                issue_type TEXT NOT NULL,
                priority TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT NOT NULL,
                photo_path TEXT,
                tracking_token TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL
            )
            """
        )

        migrate_report_data(connection)

        report_count = connection.execute("SELECT COUNT(*) FROM reports").fetchone()[0]
        if report_count == 0:
            connection.execute(
                """
                INSERT INTO reports (
                    id, student_name, location, issue_type, priority,
                    description, status, tracking_token, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    100,
                    "Steven He",
                    "ASIA",
                    "EMOTIONAL DAMAGE",
                    "FAILER",
                    "WHY YOU NEED CALCULATOR? USE YOUR BRAIN, IT SHOULD GO RING RING!!!",
                    "Pending",
                    generate_tracking_reference(),
                    "EMOTION_TEST",
                ),
            )


# Change database row names to JavaScript names.
def row_to_report(row):
    return {
        "id": row["id"],
        "studentName": row["student_name"],
        "location": row["location"],
        "issueType": row["issue_type"],
        "priority": row["priority"],
        "description": row["description"],
        "status": row["status"],
        "photoUrl": row["photo_path"] or "",
        "createdAt": row["created_at"],
    }


# Return only the limited fields a student needs to track progress.
def row_to_tracking_result(row):
    return {
        "trackingReference": row["tracking_token"],
        "issueType": row["issue_type"],
        "location": row["location"],
        "status": row["status"],
        "createdAt": row["created_at"],
    }


# Get one report by ID.
def get_report(connection, report_id):
    row = connection.execute(
        "SELECT * FROM reports WHERE id = ?",
        (report_id,),
    ).fetchone()
    if row is None:
        return None
    return row_to_report(row)


# Make a database error text.
def database_error_message(error):
    return f"Database error: {error}"


# Check that uploaded bytes match the selected image type.
def photo_signature_is_valid(photo_data, content_type):
    if content_type == "image/jpeg":
        return photo_data.startswith(b"\xff\xd8\xff")
    if content_type == "image/png":
        return photo_data.startswith(b"\x89PNG\r\n\x1a\n")
    if content_type == "image/webp":
        return (
            len(photo_data) >= 12
            and photo_data.startswith(b"RIFF")
            and photo_data[8:12] == b"WEBP"
        )
    return False


# Check one optional uploaded photo.
def validate_photo(photo):
    if photo is None:
        return None

    photo_data = photo["data"]
    content_type = photo["contentType"]
    if not photo_data:
        return "The selected photo is empty."
    if len(photo_data) > MAX_PHOTO_BYTES:
        return "Photo must be 5 MB or smaller."
    if content_type not in PHOTO_TYPES:
        return "Photo must be a JPEG, PNG, or WebP image."
    if not photo_signature_is_valid(photo_data, content_type):
        return "The uploaded file is not a valid image."
    return None


# Save one uploaded photo with a random file name.
def save_uploaded_photo(photo):
    extension = PHOTO_TYPES[photo["contentType"]]
    file_name = f"{uuid4().hex}{extension}"
    photo_path = UPLOAD_DIR / file_name
    photo_path.write_bytes(photo["data"])
    return f"/uploads/{file_name}"


# Delete a photo that belongs to a deleted report.
def remove_uploaded_photo(photo_url):
    if not photo_url:
        return

    file_name = Path(photo_url).name
    if photo_url != f"/uploads/{file_name}":
        return

    try:
        (UPLOAD_DIR / file_name).unlink(missing_ok=True)
    except OSError:
        pass


# Check report data before saving it.
def clean_report_data(data):
    if not isinstance(data, dict):
        return None, "Invalid report data."

    cleaned = {}
    for field, max_length in MAX_FIELD_LENGTHS.items():
        value = data.get(field, "")
        if not isinstance(value, str):
            return None, "Invalid report data."
        value = value.strip()
        if not value:
            return None, "All fields are required."
        if len(value) > max_length:
            return None, f"{field} is too long."
        cleaned[field] = value

    return cleaned, None


class ReportServer(BaseHTTPRequestHandler):
    # Add common protection headers to every response.
    def end_headers(self):
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        super().end_headers()

    # Serve pages and teacher report list API.
    def do_GET(self):
        parsed_path = urlparse(self.path)
        request_path = unquote(parsed_path.path)

        if request_path == "/":
            self.send_redirect("/student")
            return

        if request_path in ("/student", "/student.html", f"/{STUDENT_FILE.name}"):
            self.send_html(STUDENT_FILE)
            return

        if request_path in ("/teacher", "/teacher.html"):
            self.send_html(TEACHER_FILE)
            return

        if request_path.startswith("/uploads/"):
            if not self.has_teacher_access():
                self.send_json({"error": "Teacher access required."}, status=403)
                return
            self.send_uploaded_photo(request_path)
            return

        if request_path == "/api/reports":
            if not self.has_teacher_access():
                self.send_json({"error": "Teacher access required."}, status=403)
                return

            try:
                with get_connection() as connection:
                    rows = connection.execute(
                        "SELECT * FROM reports ORDER BY id DESC"
                    ).fetchall()
            except sqlite3.Error as error:
                self.send_json({"error": database_error_message(error)}, status=500)
                return

            self.send_json([row_to_report(row) for row in rows])
            return

        self.send_error(404, "Not found")

    # Student APIs: create a report or privately track its status.
    def do_POST(self):
        request_path = urlparse(self.path).path
        if request_path == "/api/track":
            self.handle_tracking_lookup()
            return

        if request_path != "/api/reports":
            self.send_error(404, "Not found")
            return

        data, photo, upload_error = self.read_report_submission()
        if upload_error:
            self.send_json({"error": upload_error}, status=400)
            return

        report_data, error = clean_report_data(data)
        if error:
            self.send_json({"error": error}, status=400)
            return

        photo_error = validate_photo(photo)
        if photo_error:
            self.send_json({"error": photo_error}, status=400)
            return

        photo_url = ""
        if photo is not None:
            try:
                photo_url = save_uploaded_photo(photo)
            except OSError:
                self.send_json({"error": "Could not save the uploaded photo."}, status=500)
                return

        created_at = datetime.now().strftime("%d/%m/%Y, %I:%M %p")
        tracking_reference = generate_tracking_reference()
        try:
            with get_connection() as connection:
                cursor = connection.execute(
                    """
                    INSERT INTO reports (
                        student_name, location, issue_type, priority,
                        description, status, photo_path, tracking_token, created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        report_data["studentName"],
                        report_data["location"],
                        report_data["issueType"],
                        report_data["priority"],
                        report_data["description"],
                        "Pending",
                        photo_url or None,
                        tracking_reference,
                        created_at,
                    ),
                )
                report = get_report(connection, cursor.lastrowid)
        except sqlite3.Error as error:
            remove_uploaded_photo(photo_url)
            self.send_json({"error": database_error_message(error)}, status=500)
            return

        report["trackingReference"] = tracking_reference
        self.send_json(report, status=201)

    # Student API: return limited status data for one private reference.
    def handle_tracking_lookup(self):
        data = self.read_json()
        if not isinstance(data, dict):
            self.send_json({"error": "Invalid tracking request."}, status=400)
            return

        tracking_reference = str(data.get("trackingReference", "")).strip().lower()
        if not tracking_reference_is_valid(tracking_reference):
            self.send_json({"error": "Enter a valid tracking reference."}, status=400)
            return

        try:
            with get_connection() as connection:
                row = connection.execute(
                    "SELECT * FROM reports WHERE tracking_token = ?",
                    (tracking_reference,),
                ).fetchone()
        except sqlite3.Error as error:
            self.send_json({"error": database_error_message(error)}, status=500)
            return

        if row is None:
            self.send_json({"error": "Tracking reference not found."}, status=404)
            return

        self.send_json(row_to_tracking_result(row))

    # Teacher API: update report status.
    def do_PATCH(self):
        parts = urlparse(self.path).path.strip("/").split("/")
        if len(parts) != 4 or parts[:2] != ["api", "reports"] or parts[3] != "status":
            self.send_error(404, "Not found")
            return

        if not self.has_teacher_access():
            self.send_json({"error": "Teacher access required."}, status=403)
            return

        report_id = self.parse_report_id(parts[2])
        if report_id is None:
            self.send_json({"error": "Invalid report ID."}, status=400)
            return

        data = self.read_json()
        if not isinstance(data, dict):
            self.send_json({"error": "Invalid status data."}, status=400)
            return

        new_status = str(data.get("status", "")).strip()
        if new_status not in VALID_STATUSES:
            self.send_json({"error": "Invalid status."}, status=400)
            return

        try:
            with get_connection() as connection:
                cursor = connection.execute(
                    "UPDATE reports SET status = ? WHERE id = ?",
                    (new_status, report_id),
                )
                if cursor.rowcount == 0:
                    self.send_json({"error": "Report not found."}, status=404)
                    return
                report = get_report(connection, report_id)
        except sqlite3.Error as error:
            self.send_json({"error": database_error_message(error)}, status=500)
            return

        self.send_json(report)

    # Teacher API: delete one report.
    def do_DELETE(self):
        parts = urlparse(self.path).path.strip("/").split("/")
        if len(parts) != 3 or parts[:2] != ["api", "reports"]:
            self.send_error(404, "Not found")
            return

        if not self.has_teacher_access():
            self.send_json({"error": "Teacher access required."}, status=403)
            return

        report_id = self.parse_report_id(parts[2])
        if report_id is None:
            self.send_json({"error": "Invalid report ID."}, status=400)
            return

        try:
            with get_connection() as connection:
                row = connection.execute(
                    "SELECT photo_path FROM reports WHERE id = ?",
                    (report_id,),
                ).fetchone()
                if row is None:
                    self.send_json({"error": "Report not found."}, status=404)
                    return
                photo_url = row["photo_path"]
                connection.execute("DELETE FROM reports WHERE id = ?", (report_id,))
        except sqlite3.Error as error:
            self.send_json({"error": database_error_message(error)}, status=500)
            return

        remove_uploaded_photo(photo_url)

        self.send_response(204)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    # Check simple teacher key.
    def has_teacher_access(self):
        parsed_path = urlparse(self.path)
        query = parse_qs(parsed_path.query)
        return TEACHER_KEY in query.get("key", [])

    # Read report ID from URL text.
    def parse_report_id(self, value):
        try:
            return int(value)
        except ValueError:
            return None

    # Read JSON body from request.
    def read_json(self):
        try:
            content_length = int(self.headers.get("Content-Length", 0))
        except ValueError:
            return None

        if content_length == 0:
            return None
        if content_length > MAX_JSON_BYTES:
            self.rfile.read(content_length)
            return None

        try:
            raw_body = self.rfile.read(content_length).decode("utf-8")
            return json.loads(raw_body)
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None

    # Read JSON or multipart report data.
    def read_report_submission(self):
        content_type = self.headers.get("Content-Type", "")
        if content_type.lower().startswith("multipart/form-data"):
            return self.read_multipart_report(content_type)
        return self.read_json(), None, None

    # Read form fields and one optional photo from multipart data.
    def read_multipart_report(self, content_type):
        try:
            content_length = int(self.headers.get("Content-Length", 0))
        except ValueError:
            return None, None, "Invalid upload data."

        if content_length <= 0:
            return None, None, "Invalid upload data."
        if content_length > MAX_MULTIPART_BYTES:
            self.close_connection = True
            return None, None, "Photo must be 5 MB or smaller."

        raw_body = self.rfile.read(content_length)
        mime_headers = (
            f"Content-Type: {content_type}\r\n"
            "MIME-Version: 1.0\r\n\r\n"
        ).encode("utf-8")

        try:
            message = BytesParser(policy=default).parsebytes(mime_headers + raw_body)
        except (TypeError, ValueError):
            return None, None, "Invalid upload data."
        if not message.is_multipart():
            return None, None, "Invalid upload data."

        fields = {}
        photo = None
        for part in message.iter_parts():
            field_name = part.get_param("name", header="content-disposition")
            if not field_name:
                continue

            payload = part.get_payload(decode=True) or b""
            if field_name == "photo" and part.get_filename():
                photo = {
                    "data": payload,
                    "contentType": part.get_content_type().lower(),
                }
                continue

            charset = part.get_content_charset() or "utf-8"
            try:
                fields[field_name] = payload.decode(charset)
            except (LookupError, UnicodeDecodeError):
                return None, None, "Invalid form text."

        return fields, photo, None

    # Send browser redirect.
    def send_redirect(self, location):
        self.send_response(302)
        self.send_header("Location", location)
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    # Send one HTML file.
    def send_html(self, html_file):
        if not html_file.exists():
            self.send_error(404, "HTML file not found")
            return

        content = html_file.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' blob: data:; "
            "style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; "
            "connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; "
            "form-action 'self'",
        )
        self.end_headers()
        self.wfile.write(content)

    # Send one uploaded photo to an authorised teacher page.
    def send_uploaded_photo(self, request_path):
        file_name = request_path.removeprefix("/uploads/")
        photo_file = UPLOAD_DIR / file_name
        suffix = photo_file.suffix.lower()
        content_types = {extension: content_type for content_type, extension in PHOTO_TYPES.items()}

        if (
            not file_name
            or Path(file_name).name != file_name
            or suffix not in content_types
            or len(photo_file.stem) != 32
            or any(character not in "0123456789abcdef" for character in photo_file.stem)
            or not photo_file.is_file()
        ):
            self.send_error(404, "Photo not found")
            return

        content = photo_file.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", content_types[suffix])
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "private, no-store")
        self.end_headers()
        self.wfile.write(content)

    # Send JSON response.
    def send_json(self, data, status=200):
        content = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(content)


if __name__ == "__main__":
    # Start database and server.
    try:
        init_database()
    except sqlite3.Error as error:
        raise SystemExit(database_error_message(error))

    try:
        server = ThreadingHTTPServer((HOST, PORT), ReportServer)
    except OSError as error:
        raise SystemExit(f"Could not start server on http://{HOST}:{PORT}: {error}")

    print(f"Server running at http://{HOST}:{PORT}")
    print(f"SQLite database: {DB_FILE}")
    server.serve_forever()
