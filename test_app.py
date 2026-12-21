import os
import tempfile
import unittest

from app import create


class AppCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.app = create(os.path.join(self.tmp, "test.db"))
        self.app.config.update(TESTING=True)
        self.c = self.app.test_client()


class NgoTests(AppCase):
    def test_program_progress(self):
        r = self.c.get("/programs/1")
        self.assertIn(b"750,000.00", r.data)
        self.assertIn(b"38%", r.data)

    def test_donate_updates_progress(self):
        self.c.post("/donate", data={"program_id": "1", "donor_id": "2", "amount": "250000"})
        self.assertIn(b"1,000,000.00", self.c.get("/programs/1").data)

    def test_donation_must_be_positive(self):
        self.c.post("/donate", data={"program_id": "1", "donor_id": "2", "amount": "0"})
        self.assertIn(b"must be positive", self.c.get("/programs/1").data)

    def test_total_raised_stat(self):
        self.assertIn(b"1,950,000.00", self.c.get("/").data)

    def test_program_page_lists_donations_and_missing_returns_404(self):
        page = self.c.get("/programs/1").data
        self.assertIn(b"School books", page)
        self.assertIn(b"Aline Uwase", page)
        self.assertIn(b"750,000.00", page)
        missing = self.c.get("/programs/999")
        self.assertEqual(missing.status_code, 404)
        self.assertIn(b"Program not found", missing.data)

    def test_donate_rejects_unknown_program_or_donor(self):
        self.c.post("/donate", data={"program_id": "999", "donor_id": "1", "amount": "1000"})
        self.assertIn(b"Choose a program and a donor", self.c.get("/t/programs/").data)
        self.c.post("/donate", data={"program_id": "1", "donor_id": "999", "amount": "1000"})
        self.assertIn(b"Choose a program and a donor", self.c.get("/programs/1").data)

    def test_programs_page_shows_progress_cards(self):
        page = self.c.get("/programs").data
        self.assertIn(b"School books", page)
        self.assertIn(b"Clean water", page)
        self.assertIn(b"1,200,000.00", page)
        self.assertIn(b"5,000,000.00", page)

    def test_donate_invalid_amount_is_rejected(self):
        self.c.post("/donate", data={"program_id": "1", "donor_id": "1", "amount": "abc"})
        page = self.c.get("/programs/1").data
        self.assertIn(b"Donation must be positive", page)
        self.assertIn(b"750,000.00", page)
