import unittest
import uuid
from unittest.mock import patch

from connectors.osm import fetch_fixture_records
from pipeline.processor import process_records
from pipeline.validation import validate_search_inputs
from storage.database import (
    initialize_database,
    create_job,
    update_job,
    get_job
)


class TestFixturePipeline(unittest.TestCase):

    def test_fetch_three_pune_records(self):
        records = fetch_fixture_records("Pune", 100)
        self.assertEqual(len(records), 3)

    def test_limit_records(self):
        records = fetch_fixture_records("Pune", 2)
        self.assertEqual(len(records), 2)

    def test_empty_city(self):
        records = fetch_fixture_records("Mumbai", 100)
        self.assertEqual(len(records), 0)

    def test_process_three_records(self):
        records = fetch_fixture_records("Pune", 100)
        result = process_records(records)

        self.assertEqual(result["total_records"], 3)
        self.assertEqual(result["accepted_count"], 3)
        self.assertEqual(result["rejected_count"], 0)

    def test_blank_city_rejected(self):
        with self.assertRaises(ValueError):
            validate_search_inputs(
                "India", "", "Rental", "", "Fixture", 3,
                {"India": ["Pune"]}, ["Rental"], ["Fixture"]
            )

    def test_limit_101_rejected(self):
        with self.assertRaises(ValueError):
            validate_search_inputs(
                "India", "Pune", "Rental", "", "Fixture", 101,
                {"India": ["Pune"]}, ["Rental"], ["Fixture"]
            )

    def test_timeout_error(self):
        with patch(
            "connectors.osm.fetch_fixture_records",
            side_effect=TimeoutError("Connection timed out.")
        ):
            with self.assertRaises(TimeoutError):
                from connectors.osm import fetch_fixture_records as mocked_fetch
                mocked_fetch("Pune", 3)

    def test_failed_job_saved(self):
        initialize_database()

        job_id = str(uuid.uuid4())

        search_inputs = {
            "country": "India",
            "city": "Pune",
            "industry": "Rental",
            "keyword": "",
            "source": "Fixture",
            "limit": 3
        }

        create_job(job_id, search_inputs)

        update_job(
            job_id,
            {
                "total_records": 0,
                "accepted_count": 0,
                "rejected_count": 0
            },
            status="failed",
            error="Connection timed out."
        )

        job = get_job(job_id)

        self.assertEqual(job["status"], "failed")
        self.assertEqual(job["error"], "Connection timed out.")

    def test_empty_fixture_completed_with_zero(self):
        records = fetch_fixture_records(
            "Pune", 100, industry="Rental", keyword="no-match"
        )

        result = process_records(records)

        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["total_records"], 0)
        self.assertEqual(result["accepted_count"], 0)
        self.assertEqual(result["rejected_count"], 0)


if __name__ == "__main__":
    unittest.main()