from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from contextlib import contextmanager
from email.parser import BytesParser
from email.policy import default
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse
import hmac
import json
import sqlite3
import zlib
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
VALID_LOCATIONS = (
    "Cafe",
    "Ken Havill Centre for Learning",
    "Turf Court",
    "Y Block",
    "PH Block",
    "Te Whakamanu",
    "Gym",
    "Toilets",
    "WSCW Northern Fields",
    "Waiora",
    "Waioteao",
    "Te Rehu",
    "Nga Oho",
    "Hall",
    "WSC Admin",
    "Te Wharau",
    "Whare Puoro",
    "TAPAC",
)
VALID_ISSUE_TYPES = (
    "Broken furniture",
    "Damaged wall",
    "Broken window",
    "Unsafe floor",
    "Water leak",
    "Lights or power",
    "Door or lock problem",
    "Other",
)
VALID_PRIORITIES = ("Low", "Medium", "High")
TRACKING_REFERENCE_LENGTH = 32
MAX_SQLITE_INTEGER = (2 ** 63) - 1
JPEG_START_OF_FRAME_MARKERS = {
    0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
    0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF,
}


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


# Create the table and update old saved data without inserting fake reports.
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


# Check the complete PNG chunk structure, including CRCs and dimensions.
def png_file_is_valid(photo_data):
    if not photo_data.startswith(b"\x89PNG\r\n\x1a\n"):
        return False

    position = 8
    saw_header = False
    image_data_bytes = 0
    while position + 12 <= len(photo_data):
        chunk_length = int.from_bytes(photo_data[position:position + 4], "big")
        chunk_type = photo_data[position + 4:position + 8]
        chunk_start = position + 8
        chunk_end = chunk_start + chunk_length
        crc_end = chunk_end + 4
        if chunk_end < chunk_start or crc_end > len(photo_data):
            return False

        chunk_data = photo_data[chunk_start:chunk_end]
        saved_crc = int.from_bytes(photo_data[chunk_end:crc_end], "big")
        calculated_crc = zlib.crc32(chunk_type)
        calculated_crc = zlib.crc32(chunk_data, calculated_crc) & 0xFFFFFFFF
        if saved_crc != calculated_crc:
            return False

        if not saw_header:
            if chunk_type != b"IHDR" or chunk_length != 13:
                return False
            width = int.from_bytes(chunk_data[0:4], "big")
            height = int.from_bytes(chunk_data[4:8], "big")
            if width == 0 or height == 0:
                return False
            saw_header = True
        elif chunk_type == b"IHDR":
            return False

        if chunk_type == b"IDAT":
            image_data_bytes += chunk_length
        if chunk_type == b"IEND":
            return (
                chunk_length == 0
                and saw_header
                and image_data_bytes > 0
                and crc_end == len(photo_data)
            )

        position = crc_end

    return False


# Check JPEG segment lengths, dimensions, scan data, and the final marker.
def jpeg_file_is_valid(photo_data):
    if len(photo_data) < 12 or not photo_data.startswith(b"\xff\xd8"):
        return False

    position = 2
    saw_dimensions = False
    saw_scan = False
    while position < len(photo_data):
        if photo_data[position] != 0xFF:
            return False

        while position < len(photo_data) and photo_data[position] == 0xFF:
            position += 1
        if position >= len(photo_data):
            return False

        marker = photo_data[position]
        position += 1
        if marker == 0xD9:
            return saw_dimensions and saw_scan and position == len(photo_data)
        if marker == 0xD8:
            return False
        if marker == 0x01 or 0xD0 <= marker <= 0xD7:
            continue
        if position + 2 > len(photo_data):
            return False

        segment_length = int.from_bytes(photo_data[position:position + 2], "big")
        segment_end = position + segment_length
        if segment_length < 2 or segment_end > len(photo_data):
            return False
        segment_data = photo_data[position + 2:segment_end]

        if marker in JPEG_START_OF_FRAME_MARKERS:
            if len(segment_data) < 6:
                return False
            height = int.from_bytes(segment_data[1:3], "big")
            width = int.from_bytes(segment_data[3:5], "big")
            component_count = segment_data[5]
            if (
                width == 0
                or height == 0
                or component_count == 0
                or len(segment_data) != 6 + (3 * component_count)
            ):
                return False
            saw_dimensions = True

        position = segment_end
        if marker != 0xDA:
            continue

        if len(segment_data) < 6:
            return False
        scan_component_count = segment_data[0]
        if (
            scan_component_count == 0
            or len(segment_data) != 1 + (2 * scan_component_count) + 3
        ):
            return False

        saw_scan = True
        scan_data_bytes = 0
        while position < len(photo_data):
            if photo_data[position] != 0xFF:
                scan_data_bytes += 1
                position += 1
                continue

            marker_start = position
            while position < len(photo_data) and photo_data[position] == 0xFF:
                position += 1
            if position >= len(photo_data):
                return False

            scan_marker = photo_data[position]
            position += 1
            if scan_marker == 0x00:
                scan_data_bytes += 1
                continue
            if 0xD0 <= scan_marker <= 0xD7:
                continue
            if scan_marker == 0xD9:
                return (
                    saw_dimensions
                    and scan_data_bytes > 0
                    and position == len(photo_data)
                )

            if scan_data_bytes == 0:
                return False
            position = marker_start
            break

    return False


# Check the RIFF length and a real WebP image chunk with valid dimensions.
def webp_file_is_valid(photo_data):
    if (
        len(photo_data) < 20
        or not photo_data.startswith(b"RIFF")
        or photo_data[8:12] != b"WEBP"
        or int.from_bytes(photo_data[4:8], "little") + 8 != len(photo_data)
    ):
        return False

    position = 12
    saw_image_payload = False
    while position + 8 <= len(photo_data):
        chunk_type = photo_data[position:position + 4]
        chunk_length = int.from_bytes(photo_data[position + 4:position + 8], "little")
        chunk_start = position + 8
        chunk_end = chunk_start + chunk_length
        if chunk_end < chunk_start or chunk_end > len(photo_data):
            return False

        chunk_data = photo_data[chunk_start:chunk_end]
        if chunk_type == b"VP8 ":
            frame_tag = int.from_bytes(chunk_data[0:3], "little")
            first_partition_length = frame_tag >> 5
            if (
                len(chunk_data) < 10
                or frame_tag & 0x01
                or not (frame_tag & 0x10)
                or first_partition_length == 0
                or 10 + first_partition_length > len(chunk_data)
                or chunk_data[3:6] != b"\x9d\x01\x2a"
                or int.from_bytes(chunk_data[6:8], "little") & 0x3FFF == 0
                or int.from_bytes(chunk_data[8:10], "little") & 0x3FFF == 0
            ):
                return False
            saw_image_payload = True
        elif chunk_type == b"VP8L":
            if (
                len(chunk_data) <= 5
                or chunk_data[0] != 0x2F
                or chunk_data[4] & 0xE0
            ):
                return False
            width = 1 + chunk_data[1] + ((chunk_data[2] & 0x3F) << 8)
            height = 1 + (chunk_data[2] >> 6) + (chunk_data[3] << 2) + ((chunk_data[4] & 0x0F) << 10)
            if width == 0 or height == 0:
                return False
            saw_image_payload = True
        elif chunk_type == b"VP8X":
            if len(chunk_data) != 10:
                return False
            width = 1 + int.from_bytes(chunk_data[4:7], "little")
            height = 1 + int.from_bytes(chunk_data[7:10], "little")
            if width == 0 or height == 0:
                return False

        position = chunk_end + (chunk_length % 2)

    # VP8X only describes the extended canvas. A real image still needs a
    # VP8/VP8L payload; accepting the header alone would repeat the original
    # signature-only upload defect.
    return position == len(photo_data) and saw_image_payload


# Check that uploaded bytes have a valid image-container structure.
def photo_signature_is_valid(photo_data, content_type):
    validators = {
        "image/jpeg": jpeg_file_is_valid,
        "image/png": png_file_is_valid,
        "image/webp": webp_file_is_valid,
    }
    validator = validators.get(content_type)
    return validator is not None and validator(photo_data)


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
        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            return None, "Invalid report text."
        cleaned[field] = value

    choice_rules = {
        "location": (VALID_LOCATIONS, "Select a valid location."),
        "issueType": (VALID_ISSUE_TYPES, "Select a valid issue type."),
        "priority": (VALID_PRIORITIES, "Select a valid priority."),
    }
    for field, (allowed_values, error_message) in choice_rules.items():
        if cleaned[field] not in allowed_values:
            return None, error_message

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
            self.discard_request_body(MAX_MULTIPART_BYTES)
            self.send_error(404, "Not found")
            return

        data, photo, upload_error, upload_status = self.read_report_submission()
        if upload_error:
            self.send_json({"error": upload_error}, status=upload_status)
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
        data, request_error, request_status = self.read_json("Invalid tracking request.")
        if request_error:
            self.send_json({"error": request_error}, status=request_status)
            return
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
            self.discard_request_body(MAX_JSON_BYTES)
            self.send_error(404, "Not found")
            return

        if not self.has_teacher_access():
            self.discard_request_body(MAX_JSON_BYTES)
            self.send_json({"error": "Teacher access required."}, status=403)
            return

        report_id = self.parse_report_id(parts[2])
        if report_id is None:
            self.discard_request_body(MAX_JSON_BYTES)
            self.send_json({"error": "Invalid report ID."}, status=400)
            return

        data, request_error, request_status = self.read_json("Invalid status data.")
        if request_error:
            self.send_json({"error": request_error}, status=request_status)
            return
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
            self.discard_request_body(MAX_JSON_BYTES)
            self.send_error(404, "Not found")
            return

        if not self.has_teacher_access():
            self.discard_request_body(MAX_JSON_BYTES)
            self.send_json({"error": "Teacher access required."}, status=403)
            return

        report_id = self.parse_report_id(parts[2])
        if report_id is None:
            self.discard_request_body(MAX_JSON_BYTES)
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
        header_key = self.headers.get("X-Teacher-Key", "")
        if hmac.compare_digest(header_key, TEACHER_KEY):
            return True

        # Keep old saved links working, while the current interface sends the
        # passcode in a request header so it is not placed in request URLs.
        parsed_path = urlparse(self.path)
        query = parse_qs(parsed_path.query)
        return any(
            hmac.compare_digest(candidate, TEACHER_KEY)
            for candidate in query.get("key", [])
        )

    # Read report ID from URL text.
    def parse_report_id(self, value):
        if not value.isascii() or not value.isdecimal():
            return None
        try:
            report_id = int(value)
        except ValueError:
            return None
        if report_id < 1 or report_id > MAX_SQLITE_INTEGER:
            return None
        return report_id

    # Consume a small rejected body so Windows does not reset the connection
    # before the client receives the controlled error response.
    def discard_request_body(self, maximum_bytes):
        try:
            content_length = int(self.headers.get("Content-Length", 0))
        except ValueError:
            self.close_connection = True
            return

        if content_length <= 0:
            return
        if content_length > maximum_bytes:
            self.close_connection = True
            return
        self.rfile.read(content_length)

    # Read JSON body from request.
    def read_json(self, invalid_message):
        media_type = (
            self.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
        )
        if media_type != "application/json":
            self.discard_request_body(MAX_JSON_BYTES)
            return None, "Content-Type must be application/json.", 415

        try:
            content_length = int(self.headers.get("Content-Length", 0))
        except ValueError:
            return None, invalid_message, 400

        if content_length <= 0:
            return None, invalid_message, 400
        if content_length > MAX_JSON_BYTES:
            self.close_connection = True
            return None, "JSON request is too large.", 413

        try:
            raw_body = self.rfile.read(content_length).decode("utf-8")
            return json.loads(raw_body), None, None
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None, invalid_message, 400

    # Read JSON or multipart report data.
    def read_report_submission(self):
        content_type = self.headers.get("Content-Type", "")
        media_type = content_type.split(";", 1)[0].strip().lower()
        if media_type == "multipart/form-data":
            data, photo, error = self.read_multipart_report(content_type)
            return data, photo, error, 400 if error else None
        if media_type != "application/json":
            self.discard_request_body(MAX_JSON_BYTES)
            return (
                None,
                None,
                "Content-Type must be application/json or multipart/form-data.",
                415,
            )

        data, error, status = self.read_json("Invalid report data.")
        return data, None, error, status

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
        if self.close_connection:
            self.send_header("Connection", "close")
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
