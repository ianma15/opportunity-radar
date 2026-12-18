def fetch_api():
    """Return a list of sample API-based opportunities."""
    return [
        {
            "title": "AWS Certified Cloud Practitioner Free Tier",
            "organization": "Amazon Web Services",
            "description": "AWS provides free access to the Certified Cloud Practitioner exam for eligible students in Argentina.",
            "url": "https://example.com/aws-free",
            "category": "Cloud Computing",
            "source": "AWS API",
            "raw_data": {"sample": True},
            "discovered_at": "2026-01-03",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None
        },
        {
            "title": "IBM SkillsBuild Free Courses",
            "organization": "IBM",
            "description": "IBM offers free training and certification pathways, including Data Science and AI.",
            "url": "https://example.com/ibm-skillsbuild",
            "category": "Data Science",
            "source": "IBM API",
            "raw_data": {"sample": True},
            "discovered_at": "2026-01-03",
            "deadline": "2026-12-31",
            "country_eligibility": "Argentina",
            "status": "open",
            "notified_at": None
        }
    ]