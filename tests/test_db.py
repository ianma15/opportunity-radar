import os
import tempfile
import unittest
import json
from unittest.mock import patch
from db import OpportunitiesDB

class TestOpportunitiesDB(unittest.TestCase):
    def setUp(self):
        # Create a temporary database file
        self.temp_db = tempfile.NamedTemporaryFile(delete=False, suffix='.db')
        self.temp_db.close()
        self.db = OpportunitiesDB(self.temp_db.name)

    def tearDown(self):
        self.db.close()
        os.unlink(self.temp_db.name)

    def test_insert_new_opportunity(self):
        opp = {
            "title": "Test Opportunity",
            "organization": "TestOrg",
            "description": "Sample description",
            "url": "https://example.com/test",
            "category": "Data",
            "source": "test",
            "relevance_score": 50,
            "discovered_at": "2026-01-01",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None,
            "raw_data": {"test": True}
        }
        result = self.db.upsert([opp])
        self.assertEqual(len(result), 1)
        id_val, is_new = result[0]
        self.assertIsInstance(id_val, int)
        self.assertTrue(is_new)
        # Verify row exists
        cur = self.db.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM opportunities WHERE id = ?", (id_val,))
        count = cur.fetchone()[0]
        self.assertEqual(count, 1)

    def test_duplicate_url(self):
        opp1 = {
            "title": "First",
            "organization": "OrgA",
            "description": "desc",
            "url": "https://example.com/unique",
            "category": "Data",
            "source": "test",
            "relevance_score": 50,
            "discovered_at": "2026-01-01",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None,
            "raw_data": {"test": True}
        }
        opp2 = {
            "title": "Duplicate",
            "organization": "OrgB",
            "description": "desc2",
            "url": "https://example.com/unique",  # same URL
            "category": "Data",
            "source": "test",
            "relevance_score": 50,
            "discovered_at": "2026-01-02",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None,
            "raw_data": {"test": True}
        }
        # Ensure URLs are exactly the same
        self.assertEqual(repr(opp1['url']), repr(opp2['url']))
        ids = self.db.upsert([opp1, opp2])
        # Verify that only one row exists for the duplicated URL
        cur = self.db.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM opportunities WHERE url = ?", ("https://example.com/unique",))
        count = cur.fetchone()[0]
        self.assertEqual(count, 1)
        # Verify that the first row is new and the second is not
        first_is_new = next(item[1] for item in ids if item[0] == self._find_id_by_url('https://example.com/unique'))
        self.assertTrue(first_is_new)
        second_is_new = next(item[1] for item in ids if item[0] == self._find_id_by_url('https://example.com/unique'))
        self.assertFalse(second_is_new)

    def _find_id_by_url(self, url):
        cur = self.db.conn.cursor()
        cur.execute("SELECT id FROM opportunities WHERE url = ?", (url,))
        row = cur.fetchone()
        return row[0] if row else None

    def test_title_organization_duplicate_not_duplicate_by_url(self):
        # Two opportunities with same title+org but different URLs -> should be distinct
        opp1 = {
            "title": "Same Title",
            "organization": "SameOrg",
            "description": "desc1",
            "url": "https://example.com/url1",
            "category": "Data",
            "source": "test",
            "relevance_score": 50,
            "discovered_at": "2026-01-01",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None,
            "raw_data": {"test": True}
        }
        opp2 = {
            "title": "Same Title",
            "organization": "SameOrg",
            "description": "desc2",
            "url": "https://example.com/url2",  # different URL
            "category": "Data",
            "source": "test",
            "relevance_score": 50,
            "discovered_at": "2026-01-02",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None,
            "raw_data": {"test": True}
        }
        ids = self.db.upsert([opp1, opp2])
        self.assertEqual(len(ids), 2)
        ids_set = {item[0] for item in ids}
        self.assertEqual(len(ids_set), 2)  # two distinct ids

    def test_update_existing_no_new_row(self):
        # Insert first opportunity
        opp1 = {
            "title": "Initial",
            "organization": "OrgX",
            "description": "desc1",
            "url": "https://example.com/url1",
            "category": "Data",
            "source": "test",
            "relevance_score": 50,
            "discovered_at": "2026-01-01",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None,
            "raw_data": {"test": True}
        }
        ids_before = self.db.upsert([opp1])
        self.assertEqual(len(ids_before), 1)
        first_id = ids_before[0][0]

        # Insert again with same URL but different description -> should not create new row
        opp2 = {
            "title": "Initial",
            "organization": "OrgX",
            "description": "updated desc",
            "url": "https://example.com/url1",  # same URL
            "category": "Data",
            "source": "test",
            "relevance_score": 50,
            "discovered_at": "2026-01-02",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None,
            "raw_data": {"updated": True}
        }
        ids_after = self.db.upsert([opp2])
        self.assertEqual(len(ids_after), 1)  # still one row
        # Verify that only one row exists
        cur = self.db.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM opportunities WHERE url = ?", ("https://example.com/url1",))
        count = cur.fetchone()[0]
        self.assertEqual(count, 1)

    def test_pending_notifications(self):
        # Insert a new opportunity that is not yet notified
        opp = {
            "title": "Pending",
            "organization": "OrgP",
            "description": "desc",
            "url": "https://example.com/pending",
            "category": "Data",
            "source": "test",
            "relevance_score": 50,
            "discovered_at": "2026-01-01",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None,
            "raw_data": {"test": True}
        }
        db_results = self.db.upsert([opp])
        self.assertTrue(opp['is_new'])  # should be new
        # Get pending notifications
        pending = self.db.get_pending_notifications()
        self.assertEqual(len(pending), 1)
        self.assertEqual(pending[0]['title'], "Pending")

    def test_successful_notification_sets_timestamp(self):
        # Insert opportunity
        opp = {
            "title": "Notify Me",
            "organization": "OrgN",
            "description": "desc",
            "url": "https://example.com/notify",
            "category": "Data",
            "source": "test",
            "relevance_score": 50,
            "discovered_at": "2026-01-01",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None,
            "raw_data": {"test": True}
        }
        db_results = self.db.upsert([opp])
        self.assertTrue(opp['is_new'])
        opp_id = opp['id']
        # Mark as notified (successful send)
        self.db.mark_notified(opp_id, attempt_send=True)
        # Check that notified_at is set
        cur = self.db.conn.cursor()
        cur.execute("SELECT notified_at FROM opportunities WHERE id = ?", (opp_id,))
        row = cur.fetchone()
        self.assertIsNotNone(row)
        self.assertIsNotNone(row[0])

    def test_failed_notification_does_not_mark(self):
        # Insert opportunity
        opp = {
            "title": "Fail Notify",
            "organization": "OrgF",
            "description": "desc",
            "url": "https://example.com/fail",
            "category": "Data",
            "source": "test",
            "relevance_score": 50,
            "discovered_at": "2026-01-01",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None,
            "raw_data": {"test": True}
        }
        db_results = self.db.upsert([opp])
        opp_id = opp['id']
        # Simulate send_email raising an exception (mocked)
        from unittest.mock import patch
        with patch('notifications.smtp.send_email', side_effect=Exception("SMTP error")):
            # Call mark_notified with attempt_send=True (default) -> should NOT set notified_at
            self.db.mark_notified(opp_id, attempt_send=True)
            # Verify notified_at remains None
            cur = self.db.conn.cursor()
            cur.execute("SELECT notified_at FROM opportunities WHERE id = ?", (opp_id,))
            row = cur.fetchone()
            self.assertIsNone(row[0])

if __name__ == '__main__':
    unittest.main()