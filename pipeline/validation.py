
def validate_search_inputs(
    country,
    city,
    industry,
    keyword,
    source,
    limit,
    supported_locations,
    supported_categories,
    available_sources
):
    """
    Validate search inputs before creating a job or calling a connector.
    """

    if not country or not country.strip():
        raise ValueError("Country is required.")

    if not city or not city.strip():
        raise ValueError("City is required.")

    if not industry or not industry.strip():
        raise ValueError("Industry is required.")

    if not source or not source.strip():
        raise ValueError("Source is required.")

    country = country.strip()
    city = city.strip()
    industry = industry.strip()
    source = source.strip()

    if country not in supported_locations:
        raise ValueError("Unsupported country.")

    # Accept any non-empty city for a supported country.

    if industry not in supported_categories:
        raise ValueError("Unsupported industry/category.")

    if source not in available_sources:
        raise ValueError("Selected source is unavailable.")

    if (
        not isinstance(limit, int)
        or isinstance(limit, bool)
        or not 1 <= limit <= 100
    ):
        raise ValueError("Limit must be between 1 and 100.")

    return {
        "country": country,
        "city": city,
        "industry": industry,
        "keyword": keyword.strip() if keyword else "",
        "source": source,
        "limit": limit
    }
