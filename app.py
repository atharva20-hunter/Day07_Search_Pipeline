
import uuid

import streamlit as st

from pipeline.validation import validate_search_inputs
from pipeline.processor import process_records
from connectors.osm import (
    fetch_fixture_records,
    fetch_live_records
)
from storage.database import (
    initialize_database,
    create_job,
    save_records,
    update_job
)


# --------------------------------------------------
# Page configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Business Search Pipeline",
    page_icon="🔎",
    layout="wide"
)

initialize_database()


# --------------------------------------------------
# Supported search options
# --------------------------------------------------

SUPPORTED_LOCATIONS = {
    "India": []
}

SUPPORTED_CATEGORIES = [
    "Rental",
    "Manufacturing",
    "Logistics",
    "IT",
    "Education"
]

AVAILABLE_SOURCES = [
    "Fixture",
    "OpenStreetMap"
]


# --------------------------------------------------
# Page heading
# --------------------------------------------------

st.title("🔎 Business Search Pipeline")

st.caption(
    "Search, validate, clean and score business records "
    "using fixture or live data."
)

st.divider()


# --------------------------------------------------
# Search form
# --------------------------------------------------

st.subheader("Search Configuration")

with st.container(border=True):

    with st.form("search_form"):

        col1, col2 = st.columns(2)

        with col1:

            country = st.selectbox(
                "Country",
                ["India"]
            )

            city = st.text_input(
                "City",
                placeholder="Enter city (e.g. Pune, Mumbai, Delhi, Goa)"
            )

            industry = st.selectbox(
                "Industry",
                SUPPORTED_CATEGORIES
            )

        with col2:

            keyword = st.text_input(
                "Keyword",
                placeholder="Enter keyword (optional)"
            )

            source = st.selectbox(
                "Data Source",
                AVAILABLE_SOURCES
            )

            limit = st.number_input(
                "Record Limit",
                min_value=1,
                max_value=100,
                value=3,
                step=1
            )

        if source == "Fixture":
            st.info(
                "📁 Fixture Mode – Using sample records. "
                "Currently, sample records are available for Pune."
            )
        else:
            st.success(
                "🌐 Live Mode – Searching real OpenStreetMap data."
            )

        submitted = st.form_submit_button(
            "🔍 Search Businesses",
            use_container_width=True
        )


# --------------------------------------------------
# Search processing
# --------------------------------------------------

if submitted:

    job_id = None

    try:

        search_inputs = validate_search_inputs(
            country,
            city,
            industry,
            keyword,
            source,
            int(limit),
            SUPPORTED_LOCATIONS,
            SUPPORTED_CATEGORIES,
            AVAILABLE_SOURCES
        )

        job_id = str(uuid.uuid4())

        create_job(job_id, search_inputs)

        with st.spinner("Searching and processing records..."):

            if source == "Fixture":

                records = fetch_fixture_records(
                    city,
                    search_inputs["limit"],
                    industry=industry,
                    keyword=keyword
                )

            else:

                records = fetch_live_records(
                    city,
                    country,
                    industry,
                    search_inputs["limit"],
                    keyword
                )

            result = process_records(records)

            save_records(
                job_id,
                result["records"]
            )

            update_job(
                job_id,
                result
            )

        # Search summary

        st.divider()

        st.subheader("Search Summary")

        st.success("Search completed successfully.")

        st.caption(f"Job ID: {job_id}")

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Total Records",
            result["total_records"]
        )

        col2.metric(
            "Accepted",
            result["accepted_count"]
        )

        col3.metric(
            "Rejected",
            result["rejected_count"]
        )

        st.write("**Status:** Completed")

        # Search results

        st.divider()

        st.subheader("Processed Business Records")

        if result["records"]:

            st.dataframe(
                result["records"],
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info("No matching records were found.")

        if result["errors"]:

            st.warning(
                "Some records could not be processed."
            )

            st.write(result["errors"])

        if source == "OpenStreetMap":

            st.caption(
                "Data attribution: © OpenStreetMap contributors"
            )

    except Exception as error:

        if job_id:

            failed_result = {
                "total_records": 0,
                "accepted_count": 0,
                "rejected_count": 0
            }

            update_job(
                job_id,
                failed_result,
                status="failed",
                error=str(error)
            )

        st.error(f"Search failed: {error}")
