import sqlite3
import json
from datetime import datetime, timezone

class OpportunitiesDB:
    def __init__(self, db_path):
        self.conn = sqlite3.connect(db_path)
        self.conn.execute("""CREATE TABLE IF NOT EXISTS opportunities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT,
            organization TEXT,
            description TEXT,
            url TEXT UNIQUE,
            category TEXT,
            source TEXT,
            relevance_score REAL,
            discovered_at TEXT,
            deadline TEXT,
            country_eligibility TEXT,
            status TEXT,
            notified_at TEXT,
            raw_data TEXT
        )""")
        # Create indexes
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_url ON opportunities(url);")
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_org ON opportunities(organization);")
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_cat ON opportunities(category);")
        self.conn.execute("CREATE INDEX IF NOT EXISTS idx_det on opportunities(discovered_at);")
        self.conn.commit()

    def upsert(self, rows):
        """
        Insert new opportunities or update existing ones (by URL).
        Returns a list of (id, is_new) tuples.
        """
        cur = self.conn.cursor()
        results = []  # list of (id, is_new) tuples
        for row in rows:
            url = row['url']
            try:
                # Attempt insert; if URL exists, SQLite raises IntegrityError
                cur.execute("""INSERT INTO opportunities (
                    title, organization, description, url, category, source,
                    relevance_score, discovered_at, deadline, country_eligibility,
                    status, notified_at, raw_data) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (row['title'], row['organization'], row['description'],
                     url, row['category'], row['source'],
                     row['relevance_score'], row['discovered_at'],
                     row['deadline'], row['country_eligibility'],
                     row['status'], row['notified_at'], json.dumps(row['raw_data'])))
                row_id = cur.lastrowid
                is_new = True
            except sqlite3.IntegrityError:
                # URL already exists -> update mutable fields (except notified_at)
                cur.execute("""UPDATE opportunities SET
                    title = ?, organization = ?, description = ?, category = ?, source = ?,
                    relevance_score = ?, discovered_at = ?, deadline = ?, country_eligibility = ?, status = ?
                    WHERE url = ?""",
                    (row['title'], row['organization'], row['description'],
                     row['category'], row['source'],
                     row['relevance_score'], row['discovered_at'],
                     row['deadline'], row['country_eligibility'],
                     row['status'], url))
                # Retrieve the id of the existing row
                cur.execute("SELECT id FROM opportunities WHERE url = ?", (url,))
                row_id = cur.fetchone()[0]
                is_new = False
            results.append((row_id, is_new))
            # Attach id and is_new to the row dict for downstream use
            row['id'] = row_id
            row['is_new'] = is_new
        self.conn.commit()
        return results

    def mark_notified(self, opportunity_id, attempt_send=True):
        """
        Mark an opportunity as notified.
        If attempt_send is True, attempt to send email; notified_at is set only on success.
        """
        cur = self.conn.cursor()
        if attempt_send:
            try:
                # Import inside to avoid circular imports
                from notifications.smtp import send_email
                # Retrieve the opportunity to get email data (could be passed, but we fetch)
                opp = self.get_opportunity_by_id(opportunity_id)
                send_email(opp)
                # If we reach here, email sent successfully
                cur.execute("UPDATE opportunities SET notified_at = ? WHERE id = ?",
                            (datetime.now(timezone.utc).isoformat(), opportunity_id))
        self.conn.commit()

    def get_opportunity_by_id(self, opportunity_id):
        cur = self.conn.cursor()
        cur.execute("""SELECT title, organization, description, url, category, source,
                        relevance_score, discovered_at, deadline, country_eligibility,
                        status, notified_at, raw_data FROM opportunities WHERE id = ?""",
                    (opportunity_id,))
        row = cur.fetchone()
        if row is None:
            return None
        cols = ["title", "organization", "description", "url", "category", "source",
                "relevance_score", "discovered_at", "deadline", "country_eligibility",
                "status", "notified_at", "raw_data"]
        return dict(zip(cols, row))

    def get_pending_notifications(self):
        """Return list of opportunities where notified_at is NULL."""
        cur = self.conn.cursor()
        cur.execute("""SELECT id, title, organization, url, relevance_score,
                       discovered_at FROM opportunities WHERE notified_at IS NULL""")
        rows = cur.fetchall()
        cols = ["id", "title", "organization", "url", "relevance_score", "discovered_at"]
        return [dict(zip(cols, row)) for row in rows]

    def find_potential_duplicates(self):
        """
        Return a list of (id, title, organization) tuples for rows that have
        the same normalized title and organization (ignoring URL).
        Used for secondary deduplication awareness.
        """
        cur = self.conn.cursor()
        cur.execute("""SELECT id, title, organization FROM opportunities""")
        rows = cur.fetchall()
        seen = {}
        result = []
        for row in rows:
            id_, title, org = row
            # Normalize: lower case and strip spaces
            norm_title = title.lower().strip()
            norm_org = org.lower().strip()
            key = (norm_title, norm_org)
            if key not in seen:
                seen[key] = []
            seen[key].append((id_, title, org))
        # Collect groups with more than one entry
        for key, group in seen.items():
            if len(group) > 1:
                result.extend(group)
        return result

    def close(self):
        self.conn.close()

    def __del__(self):
        self.close()