# Day07 – Search Pipeline

## 1. Learning Evidence

### Reference 1: Streamlit Getting Started
Reference: https://docs.streamlit.io/get-started

- **Section studied:** Streamlit widgets and application execution.
- **Concept learned:** Streamlit reruns the script when a user interacts with widgets.
- **Where used:** `app.py` – country, city, industry, keyword, source and record-limit inputs.

### Reference 2: Streamlit Forms
Reference: https://docs.streamlit.io/develop/api-reference/execution-flow/st.form

- **Section studied:** Form submission and batching inputs.
- **Concept learned:** `st.form` collects multiple inputs and processes them together when the submit button is clicked.
- **Where used:** `app.py` – Search form and Search button.

## 2. Implementation Summary

- Created a Streamlit Search page.
- Added country, city, industry, keyword, source and record-limit inputs.
- Added input validation before job creation.
- Implemented fixture and live OpenStreetMap search.
- Added record cleaning and scoring.
- Implemented SQLite storage for job details and accepted records.
- Added job status, record counts and error display.
- Clearly labelled Fixture mode and Live mode.

## 3. Search Output

### Fixture Search
- Country: India
- City: Pune
- Industry: Rental
- Source: Fixture
- Total records: 1
- Accepted: 1
- Rejected: 0
- Status: completed
- Score: 100

### Live Search
- Country: India
- City: Pune
- Industry: Education
- Source: OpenStreetMap
- Record limit: 3
- Total records: 3
- Accepted: 3
- Rejected: 0
- Status: completed
- Job ID: cdaecea3-e482-460f-a85d-acaaa6b8f823

## 4. Scoring Components

| Component | Weight |
|---|---:|
| Industry | 40 |
| Product/Service | 30 |
| Geography | 20 |
| Contact | 10 |
| Total | 100 |

## 5. Test Results

Automated tests executed using:

`py -m unittest discover -s tests -v`

- Tests passed: 9
- Tests failed: 0

| Test scenario | Expected result | Actual result |
|---|---|---|
| Fixture search | 3 matching records | Passed |
| Fixture limit | Maximum 2 records | Passed |
| Unknown city | Empty result | Passed |
| Valid processing | 3 accepted | Passed |
| Blank city | Validation rejected | Passed |
| Limit 101 | Validation rejected | Passed |
| Timeout | Error handled | Passed |
| Failed job | Failure saved in database | Passed |
| Empty fixture | Completed with zero records | Passed |

## 6. Dependencies

- Streamlit
- Requests
- SQLite3 (Python standard library)

## 7. Limitations

- Currently supported location: India – Pune.
- Live search depends on Nominatim and Overpass API availability.
- Industry and product/service identification use keyword-based rules.
- Live results depend on information available in OpenStreetMap.

## 8. Blockers and Next Steps

- Live API timeout occurred during an earlier attempt; a subsequent search succeeded.
- Both fixture and live search modes were tested successfully.
- Next: final verification, Git commit and project demonstration.

## 9. Daily Work Record

- Daily hours: [Enter actual hours]
- Git commit hash: [Enter after final commit]
