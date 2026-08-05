import ast
import re
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
SERVER_FILE = PROJECT_DIR / "app" / "server.py"
STUDENT_FILE = PROJECT_DIR / "app" / "static" / "student.html"
TEACHER_FILE = PROJECT_DIR / "app" / "static" / "teacher.html"


class StaticAssetTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server_source = SERVER_FILE.read_text(encoding="utf-8")
        cls.student_source = STUDENT_FILE.read_text(encoding="utf-8")
        cls.teacher_source = TEACHER_FILE.read_text(encoding="utf-8")

    def test_python_source_parses(self):
        ast.parse(self.server_source)

    def test_student_form_contains_accessible_tracking_controls(self):
        self.assertIn('id="trackingForm"', self.student_source)
        self.assertIn('pattern="[0-9a-fA-F]{32}"', self.student_source)
        self.assertIn('role="alert" aria-live="assertive"', self.student_source)
        self.assertIn('role="status" aria-live="polite"', self.student_source)
        self.assertIn('fetch("/api/track"', self.student_source)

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

    def test_teacher_report_selection_uses_a_real_button(self):
        self.assertIn('selectButton.type = "button"', self.teacher_source)
        self.assertIn('selectButton.className = "report-select-button"', self.teacher_source)
        self.assertIn('selectButton.setAttribute("aria-label"', self.teacher_source)
        self.assertNotRegex(self.teacher_source, r'onclick\s*=')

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
