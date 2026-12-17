
DEFAULT_WEIGHTS = {
    "industry": 40,
    "product": 30,
    "geography": 20,
    "contact": 10
}


INDUSTRY_KEYWORDS = {
    "rental": ["rental", "rent", "leasing"],
    "manufacturing": ["manufacturing", "factory", "production"],
    "logistics": ["logistics", "transport", "shipping"],
    "it": ["software", "technology", "IT", "development"],
    "education": ["education", "school", "college", "training"]
}

PRODUCT_KEYWORDS = [
    "product",
    "products",
    "goods",
    "equipment",
    "service",
    "services",
    "rental",
    "leasing",
    "manufacturing",
    "production",
    "transport",
    "software",
    "training",
    "education"
]


def calculate_score(record):
    """
    Identify industry and product/service matches,
    then calculate the business score.
    """

    description = record.get("description", "").lower()

    industry = "Unknown"

    for category, keywords in INDUSTRY_KEYWORDS.items():
        if any(word.lower() in description for word in keywords):
            industry = category.upper() if category == "it" else category.title()
            break

    industry_match = industry != "Unknown"

    product_match = any(
        word in description
        for word in PRODUCT_KEYWORDS
    )

    geography_match = bool(
        record.get("city") and record.get("country")
    )

    contact_available = bool(
        record.get("phone") or record.get("email")
    )

    matches = {
        "industry": industry_match,
        "product": product_match,
        "geography": geography_match,
        "contact": contact_available
    }

    score = sum(
        DEFAULT_WEIGHTS[key]
        for key, matched in matches.items()
        if matched
    )

    record["industry"] = industry
    record["score"] = score

    record["components"] = {
        key: {
            "matched": matched,
            "points": DEFAULT_WEIGHTS[key] if matched else 0
        }
        for key, matched in matches.items()
    }

    return record


def score_records(records):
    """Calculate scores for multiple business records."""

    return [
        calculate_score(record)
        for record in records
    ]
