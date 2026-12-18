def fetch_web():
    """Return a list of sample web-scraped opportunities."""
    return [
        {
            "title": "Fundación Telefónica Open Academy",
            "organization": "Fundación Telefónica",
            "description": "Free training programs in technology and digital skills, open to Argentine residents.",
            "url": "https://example.com/telefonica-academy",
            "category": "Technology",
            "source": "Web Scrape",
            "raw_data": {"sample": True},
            "discovered_at": "2026-01-04",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None
        },
        {
            "title": "Santander Open Academy Scholarship",
            "organization": "Santander",
            "description": "Scholarships for technology and business training programs, fully funded.",
            "url": "https://example.com/santander-academy",
            "category": "Business",
            "source": "Web Scrape",
            "raw_data": {"sample": True},
            "discovered_at": "2026-01-04",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None
        }
    ]