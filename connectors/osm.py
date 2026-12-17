import json
import time
from pathlib import Path

import requests


PROJECT_ROOT = Path(__file__).resolve().parent.parent
FIXTURE_PATH = PROJECT_ROOT / "data" / "fixtures" / "businesses.json"

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OVERPASS_URL = "https://overpass-api.de/api/interpreter"

HEADERS = {
    "User-Agent": "Day07SearchPipeline/1.0"
}

INDUSTRY_KEYWORDS = {
    "Rental": ["rental", "rent", "leasing"],
    "Manufacturing": ["manufacturing", "factory", "production"],
    "Logistics": ["logistics", "transport", "shipping"],
    "IT": ["software", "technology", "it", "development"],
    "Education": ["education", "school", "college", "training"]
}

OSM_TAGS = {
    "Rental": [
        ("shop", "car_rental"),
        ("amenity", "car_rental")
    ],
    "Manufacturing": [
        ("man_made", "works"),
        ("industrial", None)
    ],
    "Logistics": [
        ("office", "logistics"),
        ("building", "warehouse")
    ],
    "IT": [
        ("office", "it"),
        ("office", "software")
    ],
    "Education": [
        ("amenity", "school"),
        ("amenity", "college"),
        ("amenity", "university")
    ]
}


def fetch_fixture_records(city, limit=100, industry=None, keyword=""):
    """Load sample records. These are not live API results."""

    with open(FIXTURE_PATH, "r", encoding="utf-8") as file:
        records = json.load(file)

    matching_records = []

    for record in records:
        if record.get("city", "").lower() != city.lower():
            continue

        description = record.get("description", "").lower()

        if industry:
            keywords = INDUSTRY_KEYWORDS.get(industry, [])
            if not any(word in description for word in keywords):
                continue

        searchable_text = (
            record.get("name", "") + " " + description
        ).lower()

        if keyword and keyword.lower() not in searchable_text:
            continue

        matching_records.append(record)

    return matching_records[:limit]


def geocode_city(city, country):
    """Find the city's geographical boundary using Nominatim."""

    try:
        response = requests.get(
            NOMINATIM_URL,
            params={
                "city": city,
                "country": country,
                "format": "json",
                "limit": 1
            },
            headers=HEADERS,
            timeout=30
        )

        response.raise_for_status()
        results = response.json()

    except requests.Timeout:
        raise RuntimeError("Nominatim city lookup timed out.")

    except requests.RequestException as error:
        raise RuntimeError(f"Nominatim request failed: {error}")

    if not results:
        raise ValueError("City could not be found.")

    return results[0]["boundingbox"]


def fetch_live_records(city, country, industry, limit=100, keyword=""):
    """Fetch real business/place records from OpenStreetMap."""

    if industry not in OSM_TAGS:
        raise ValueError("Unsupported industry for live search.")

    south, north, west, east = geocode_city(city, country)

    selectors = []

    for key, value in OSM_TAGS[industry]:
        if value is None:
            for element_type in ("node", "way"):
                selectors.append(
                    f'{element_type}["{key}"]'
                    f"({south},{west},{north},{east});"
                )
        else:
            for element_type in ("node", "way"):
                selectors.append(
                    f'{element_type}["{key}"="{value}"]'
                    f"({south},{west},{north},{east});"
                )

    query = (
        "[out:json][timeout:50];("
        + "".join(selectors)
        + ");out center tags;"
    )

    response = None

    for attempt in range(2):
        try:
            response = requests.post(
                OVERPASS_URL,
                data={"data": query},
                headers=HEADERS,
                timeout=60
            )

            if response.status_code == 429 or response.status_code >= 500:
                if attempt == 0:
                    time.sleep(3)
                    continue

            response.raise_for_status()
            break

        except requests.Timeout:
            if attempt == 0:
                time.sleep(3)
                continue

            raise RuntimeError(
                "Overpass API timed out after two attempts."
            )

        except requests.RequestException as error:
            if attempt == 0:
                time.sleep(3)
                continue

            raise RuntimeError(
                f"Overpass API request failed: {error}"
            )

    if response is None:
        raise RuntimeError("Overpass API did not return a response.")

    data = response.json()
    records = []
    seen_ids = set()

    for element in data.get("elements", []):
        tags = element.get("tags", {})
        name = tags.get("name")

        if not name:
            continue

        source_id = f"{element['type']}/{element['id']}"

        if source_id in seen_ids:
            continue

        searchable_text = (
            name + " " + " ".join(tags.values())
        ).lower()

        if keyword and keyword.lower() not in searchable_text:
            continue

        seen_ids.add(source_id)

        coordinates = element.get("center", element)

        records.append({
            "source_id": source_id,
            "source": "OpenStreetMap",
            "name": name,
            "description": " ".join(tags.values()),
            "city": city,
            "country": country,
            "industry": industry,
            "latitude": coordinates.get("lat"),
            "longitude": coordinates.get("lon"),
            "phone": tags.get("phone", ""),
            "email": tags.get("email", ""),
            "attribution": "© OpenStreetMap contributors"
        })

        if len(records) >= limit:
            break

    return records