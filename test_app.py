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
