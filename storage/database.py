import sqlite3
import json
from pathlib import Path


# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "search.db"


def get_connection():
    """Create database connection."""

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    return sqlite3.connect(DB_PATH)


def initialize_database():
    """Create required database tables."""

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                job_id TEXT PRIMARY KEY,
                country TEXT,
                city TEXT,
                industry TEXT,
                keyword TEXT,
                source TEXT,
                record_limit INTEGER,
                status TEXT,
                total_records INTEGER DEFAULT 0,
                accepted_count INTEGER DEFAULT 0,
                rejected_count INTEGER DEFAULT 0,
                error TEXT
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS business_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_id TEXT,
                record_data TEXT,
                FOREIGN KEY (job_id) REFERENCES jobs(job_id)
            )
        """)


def create_job(job_id, search_inputs):
    """Save a newly created search job."""

    with get_connection() as connection:

        connection.execute("""
            INSERT INTO jobs (
                job_id, country, city, industry,
                keyword, source, record_limit, status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            job_id,
            search_inputs["country"],
            search_inputs["city"],
            search_inputs["industry"],
            search_inputs["keyword"],
            search_inputs["source"],
            search_inputs["limit"],
            "running"
        ))


def save_records(job_id, records):
    """Save processed business records."""

    with get_connection() as connection:

        for record in records:

            connection.execute("""
                INSERT INTO business_records (
                    job_id, record_data
                )
                VALUES (?, ?)
            """, (
                job_id,
                json.dumps(record)
            ))


def update_job(job_id, result, status="completed", error=None):
    """Update job status and processing counts."""

    with get_connection() as connection:

        connection.execute("""
            UPDATE jobs
            SET status = ?,
                total_records = ?,
                accepted_count = ?,
                rejected_count = ?,
                error = ?
            WHERE job_id = ?
        """, (
            status,
            result.get("total_records", 0),
            result.get("accepted_count", 0),
            result.get("rejected_count", 0),
            error,
            job_id
        ))


def get_job(job_id):
    """Retrieve job details."""

    with get_connection() as connection:

        connection.row_factory = sqlite3.Row

        result = connection.execute("""
            SELECT * FROM jobs WHERE job_id = ?
        """, (job_id,)).fetchone()

        return dict(result) if result else None


def get_records(job_id):
    """Retrieve records belonging to a job."""

    with get_connection() as connection:

        rows = connection.execute("""
            SELECT record_data
            FROM business_records
            WHERE job_id = ?
        """, (job_id,)).fetchall()

        return [
            json.loads(row[0])
            for row in rows
        ]
