import json

def _is_tech_category(category):
    tech_keywords = ['data', 'ia', 'ia', 'artificial intelligence', 'ai', 'machine learning', 'machine learning', 'deep learning', 'cloud', 'business intelligence', 'data analytics', 'data science', 'technology', 'it']
    cat_lower = category.lower()
    return any(kw in cat_lower for kw in tech_keywords)

def _is_recognized_org(organization):
    recognized = [
        'google', 'microsoft', 'ibm', 'aws', 'oracle', 'cisco', 'salesforce', 'nvidia',
        'apple', 'meta', 'amazon', 'twitter', 'linkedin', 'github', 'intel', 'vmware'
    ]
    org_lower = organization.lower()
    return any(name.lower() in org_lower for name in recognized)

def _is_argentina_eligible(country_eligibility):
    # Accept various formats: "Argentina", "AR", "Argentina, Chile", etc.
    if not country_eligibility:
        return False
    # Normalize: lower case, split by commas, spaces
    parts = [p.strip().lower() for p in str(country_eligibility).split(',')]
    return 'argentina' in parts

def compute_score(opportunity):
    """
    Compute a relevance score (0-100) based on:
    - 30% affiliation with Data, IA and technology
    - 20% recognition of the organization
    - 25% professional value (could be inferred from category, description, etc.)
    - 25% eligibility for applicants from Argentina
    """
    # 1. Tech affinity
    tech_affinity = 1.0 if _is_tech_category(opportunity.get('category', '')) else 0.0

    # 2. Organization recognition
    org_recognized = 1.0 if _is_recognized_org(opportunity.get('organization', '')) else 0.0

    # 3. Professional value (simple heuristic: if category is tech-related or description contains 'certification', 'bootcamp', 'program', etc.)
    desc = opportunity.get('description', '').lower()
    professional_value = 1.0 if any(word in desc for word in ['certification', 'bootcamp', 'program', 'training', 'course']) else 0.0

    # 4. Argentina eligibility
    argentina_eligible = 1.0 if _is_argentina_eligible(opportunity.get('country_eligibility')) else 0.0

    # Weighted sum
    score = (
        tech_affinity * 30 +
        org_recognized * 20 +
        professional_value * 25 +
        argentina_eligible * 25
    )
    # Ensure range 0-100
    return max(0.0, min(100.0, score))