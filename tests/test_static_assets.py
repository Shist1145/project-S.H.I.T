import ast
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
SERVER_FILE = PROJECT_DIR / "app" / "server.py"
STUDENT_FILE = PROJECT_DIR / "app" / "static" / "student.html"
TEACHER_FILE = PROJECT_DIR / "app" / "static" / "teacher.html"
START_FILE = PROJECT_DIR / "START.bat"


class StaticAssetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server_source = SERVER_FILE.read_text(encoding="utf-8")
        cls.student_source = STUDENT_FILE.read_text(encoding="utf-8")
        cls.teacher_source = TEACHER_FILE.read_text(encoding="utf-8")
        cls.start_source = START_FILE.read_text(encoding="utf-8")
        cls.server_tree = ast.parse(cls.server_source)
        cls.server_constants = {}
        for node in cls.server_tree.body:
            if not isinstance(node, ast.Assign) or len(node.targets) != 1:
                continue
            target = node.targets[0]
            if isinstance(target, ast.Name):
                try:
                    cls.server_constants[target.id] = ast.literal_eval(node.value)
                except (ValueError, TypeError):
                    pass

    def test_python_source_parses(self):
        self.assertIsInstance(self.server_tree, ast.Module)

    def test_student_form_contains_accessible_tracking_controls(self):
        self.assertIn('id="trackingForm"', self.student_source)
        self.assertIn('pattern="[0-9a-fA-F]{32}"', self.student_source)
        self.assertIn('role="alert" aria-live="assertive"', self.student_source)
        self.assertIn('role="status" aria-live="polite"', self.student_source)
        self.assertIn('fetch("/api/track"', self.student_source)
        self.assertIn('placeholder="Example: Student A"', self.student_source)
        self.assertNotIn('placeholder="Example: Xukun Cai"', self.student_source)

    def test_student_required_fields_match_server_boundaries(self):
        self.assertRegex(
            self.student_source,
            r'id="studentName"[^>]*maxlength="80"[^>]*required',
        )
        self.assertRegex(
            self.student_source,
            r'id="description"[^>]*maxlength="600"[^>]*required',
        )
        for field_id in ("location", "issueType", "priority"):
            self.assertRegex(self.student_source, rf'id="{field_id}"[^>]*required')

        choice_constants = {
            "location": "VALID_LOCATIONS",
            "issueType": "VALID_ISSUE_TYPES",
            "priority": "VALID_PRIORITIES",
        }
        for field_id, constant_name in choice_constants.items():
            select = re.search(
                rf'<select id="{field_id}"[^>]*>([\s\S]*?)</select>',
                self.student_source,
            )
            self.assertIsNotNone(select)
            option_matches = re.findall(
                r'<option([^>]*)>([^<]+)</option>',
                select.group(1),
            )
            form_choices = tuple(
                label
                for attributes, label in option_matches
                if 'value=""' not in attributes
            )
            self.assertEqual(self.server_constants[constant_name], form_choices)

    def test_student_submit_stays_disabled_until_the_form_is_ready(self):
        self.assertRegex(
            self.student_source,
            r'id="submitButton"[^>]*aria-describedby="submitHelp"[^>]*disabled',
        )
        self.assertIn("function updateSubmitAvailability()", self.student_source)
        self.assertIn("reportForm.checkValidity()", self.student_source)
        self.assertIn(
            'reportForm.addEventListener("input", updateSubmitAvailability)',
            self.student_source,
        )
        self.assertIn(
            'reportForm.addEventListener("change", updateSubmitAvailability)',
            self.student_source,
        )

    def test_student_can_save_a_reference_without_browser_storage(self):
        for element_id in (
            "copyTrackingReferenceButton",
            "downloadTrackingReferenceButton",
            "trackingReferenceSaved",
            "trackingSaveStatus",
        ):
            self.assertIn(f'id="{element_id}"', self.student_source)
        self.assertIn("navigator.clipboard.writeText(reference)", self.student_source)
        self.assertIn('document.execCommand("copy")', self.student_source)
        self.assertIn("new Blob([reminder]", self.student_source)
        self.assertIn('window.addEventListener("beforeunload"', self.student_source)
        self.assertNotIn("localStorage", self.student_source)

    def test_start_launcher_accepts_an_explicit_python_path(self):
        self.assertIn("SCHOOL_REPORT_PYTHON", self.start_source)
        self.assertIn("SCHOOL_REPORT_CHECK_ONLY", self.start_source)
        self.assertNotIn(str(Path.home()), self.start_source)

        environment = os.environ.copy()
        environment["SCHOOL_REPORT_PYTHON"] = sys.executable
        environment["SCHOOL_REPORT_CHECK_ONLY"] = "1"
        result = subprocess.run(
            ["cmd.exe", "/d", "/c", str(START_FILE)],
            cwd=PROJECT_DIR,
            env=environment,
            capture_output=True,
            text=True,
            timeout=10,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
            check=False,
        )
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("Python launcher check passed.", result.stdout)

    def test_teacher_report_selection_uses_a_real_button(self):
        self.assertIn('selectButton.type = "button"', self.teacher_source)
        self.assertIn('selectButton.className = "report-select-button"', self.teacher_source)
        self.assertIn('selectButton.setAttribute("aria-label"', self.teacher_source)
        self.assertNotRegex(self.teacher_source, r'onclick\s*=')

    def test_teacher_access_is_inline_retryable_and_not_exposed_by_launcher(self):
        for element_id in (
            "teacherAccessForm",
            "teacherKeyInput",
            "teacherAccessError",
            "dashboardShell",
            "dashboardMessage",
        ):
            self.assertIn(f'id="{element_id}"', self.teacher_source)
        self.assertIn('id="teacherAccessForm" class="access-form" novalidate', self.teacher_source)
        self.assertIn('id="teacherKeyInput" type="password"', self.teacher_source)
        self.assertIn('type="password" autocomplete="off"', self.teacher_source)
        self.assertIn("window.history.replaceState", self.teacher_source)
        self.assertIn("Passcode not accepted. Try again.", self.teacher_source)
        self.assertIn('"X-Teacher-Key": teacherKey', self.teacher_source)
        self.assertIn('teacherFetch("/api/reports")', self.teacher_source)
        self.assertNotIn('`${path}?key=', self.teacher_source)
        self.assertNotIn('prompt("Teacher key")', self.teacher_source)
        self.assertNotIn("/teacher?key=teacher123", self.start_source)
        self.assertIn('http://127.0.0.1:8000/teacher"', self.start_source)
        self.assertIn("min-height: 44px", self.teacher_source)
        self.assertIn("min-height: 44px", self.student_source)
        self.assertIn("font-size: 16px", self.student_source)
        self.assertIn('id="searchReports" type="search"', self.teacher_source)
        self.assertIn(
            'searchReports.addEventListener("input", updateReportView)',
            self.teacher_source,
        )
        self.assertIn("searchableReport.includes(searchText)", self.teacher_source)
        self.assertIn("URL.createObjectURL(await response.blob())", self.teacher_source)
        self.assertIn('return "priority-unknown"', self.teacher_source)

    def test_teacher_delete_requires_confirmation_and_updates_local_collection(self):
        self.assertIn("window.confirm", self.teacher_source)
        self.assertIn("reports = reports.filter", self.teacher_source)

    def test_scripts_exist_as_single_parseable_blocks(self):
        for source in (self.student_source, self.teacher_source):
            scripts = re.findall(r"<script>([\s\S]*?)</script>", source, flags=re.IGNORECASE)
            self.assertEqual(1, len(scripts))
            self.assertTrue(scripts[0].strip())


if __name__ == "__main__":
    unittest.main(verbosity=2)
