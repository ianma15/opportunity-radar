def fetch_rss():
    """Return a list of sample RSS-based opportunities."""
    return [
        {
            "title": "Google Career Certificates Scholarship",
            "organization": "Google",
            "description": "Google offers fully funded scholarships for its career certificate programs, focusing on Data Analytics and IT.",
            "url": "https://example.com/google-scholarship",
            "category": "Data Analytics",
            "source": "Google RSS",
            "raw_data": {"sample": True},
            "discovered_at": "2026-01-01",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None
        },
        {
            "title": "Microsoft Leap Scholarship",
            "organization": "Microsoft",
            "description": "Microsoft Leap Scholarship provides free access to Microsoft Learn and certification exams for students in technology fields.",
            "url": "https://example.com/microsoft-leap",
            "category": "Technology",
            "source": "Microsoft RSS",
            "raw_data": {"sample": True},
            "discovered_at": "2026-01-02",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None
        }
    ]