import io
import os
import sys
import unittest
from unittest.mock import MagicMock, patch

os.environ.setdefault("MPLBACKEND", "Agg")

BACKEND_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

# Mock MongoDB client before importing app so tests run offline in CI
mock_client = MagicMock()
mock_db = MagicMock()
mock_client.__getitem__.return_value = mock_db
mock_db["offres_emploi"].find.return_value = []

with patch("pymongo.MongoClient", return_value=mock_client):
    import app as backend_app


class TestBackendApp(unittest.TestCase):
    """Unit and smoke tests for the Flask + NLP backend."""

    def setUp(self):
        backend_app.app.config["TESTING"] = True
        self.client = backend_app.app.test_client()

    def test_health_endpoint(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {"status": "healthy"})

    def test_clean_and_preprocess(self):
        raw = "<script>alert(1)</script> Python & NLP!! Contact: user@example.com 9876543210 for the role"
        cleaned = backend_app.clean_and_preprocess(raw)
        self.assertNotIn("<script>", cleaned)
        self.assertNotIn("user@example.com", cleaned)
        self.assertNotIn("9876543210", cleaned)
        self.assertIn("python", cleaned)
        self.assertIn("nlp", cleaned)

    def test_is_valid_pdf(self):
        valid_pdf = MagicMock()
        valid_pdf.filename = "resume.pdf"
        valid_pdf.read.return_value = b"%PDF"
        self.assertTrue(backend_app.is_valid_pdf(valid_pdf))

        invalid_ext = MagicMock()
        invalid_ext.filename = "resume.txt"
        self.assertFalse(backend_app.is_valid_pdf(invalid_ext))

        spoofed_pdf = MagicMock()
        spoofed_pdf.filename = "fake.pdf"
        spoofed_pdf.read.return_value = b"MZ\x90\x00"
        self.assertFalse(backend_app.is_valid_pdf(spoofed_pdf))

    def test_api_process_uploaded_cv_requires_pdf(self):
        response = self.client.post("/api/process_uploaded_cv", data={})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.get_json()["status"], "error")

    def test_api_process_uploaded_cv_rejects_fake_pdf(self):
        data = {"pdfFile": (io.BytesIO(b"not a pdf"), "resume.pdf")}
        response = self.client.post(
            "/api/process_uploaded_cv",
            data=data,
            content_type="multipart/form-data",
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("Invalid file type", response.get_json()["message"])

    def test_api_demo_match_uses_fallback_listings(self):
        response = self.client.get("/api/demo_match")
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(payload["status"], "success")
        self.assertIn("recommendations", payload)
        self.assertIn("stats", payload)
        self.assertIn("chart_base64", payload)
        self.assertEqual(payload["stats"]["total_jobs"], len(backend_app.DEFAULT_JOB_LISTINGS))


if __name__ == "__main__":
    unittest.main()
