def clean_record(record):
    """
    Clean a single business record.
    """

    cleaned = {}

    for key, value in record.items():

        # Remove unnecessary spaces from text
        if isinstance(value, str):
            cleaned[key] = value.strip()

        else:
            cleaned[key] = value

    # Standardize missing business names
    if not cleaned.get("name"):
        cleaned["name"] = "Unknown"

    # Standardize missing descriptions
    if not cleaned.get("description"):
        cleaned["description"] = ""

    return cleaned


def clean_records(records):
    """
    Clean multiple business records.
    """

    return [
        clean_record(record)
        for record in records
    ]
