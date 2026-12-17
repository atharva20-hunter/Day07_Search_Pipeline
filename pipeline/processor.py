from pipeline.cleaning import clean_record
from pipeline.scoring import calculate_score


def validate_record(record):
    if not isinstance(record, dict):
        raise ValueError("Record must be a dictionary.")

    if not record.get("name") and not record.get("business_name"):
        raise ValueError("Business name is missing.")

    if not record.get("city"):
        raise ValueError("City is missing.")

    return True


def process_records(records):
    accepted_records = []
    rejected_records = []
    errors = []

    for index, record in enumerate(records, start=1):
        try:
            validate_record(record)

            cleaned_record = clean_record(record)

            if not record.get("name") and record.get("business_name"):
                cleaned_record["name"] = record["business_name"]

            scored_record = calculate_score(cleaned_record)
            accepted_records.append(scored_record)

        except (ValueError, TypeError, KeyError) as error:
            rejected_records.append(record)
            errors.append({
                "record": index,
                "error": str(error)
            })

    return {
        "status": "completed",
        "total_records": len(records),
        "accepted_count": len(accepted_records),
        "rejected_count": len(rejected_records),
        "records": accepted_records,
        "rejected_records": rejected_records,
        "errors": errors
    }