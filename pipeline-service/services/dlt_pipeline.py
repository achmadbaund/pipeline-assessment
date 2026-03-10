import dlt
from dlt.sources.helpers import requests
from datetime import datetime


def fetch_customers_from_flask(flask_api_url: str):
    """
    dlt source generator for fetching customers from Flask API
    Implements pagination
    """
    page = 1
    limit = 100

    while True:
        # Fetch page from Flask API
        response = requests.get(
            f"{flask_api_url}/api/customers",
            params={"page": page, "limit": limit},
            timeout=30
        )
        response.raise_for_status()

        data = response.json()
        customers = data.get("data", [])

        if not customers:
            break

        # Transform and yield customers
        for customer in customers:
            # Parse datetime fields
            if isinstance(customer.get("created_at"), str):
                customer["created_at"] = datetime.fromisoformat(
                    customer["created_at"].replace("Z", "+00:00")
                )

            # Add metadata
            customer["ingested_at"] = datetime.utcnow()

            yield customer

        # Check if there are more pages
        if page >= data.get("total_pages", 1):
            break

        page += 1


@dlt.resource(
    name="customers",
    write_disposition="merge",  # Enables upsert logic
    primary_key="customer_id"
)
def customers_resource(flask_api_url: str):
    """dlt resource for customers"""
    for customer in fetch_customers_from_flask(flask_api_url):
        yield customer


def run_dlt_ingestion(flask_api_url: str) -> dlt.Pipeline:
    """
    Run dlt pipeline to ingest customers from Flask to PostgreSQL

    Returns:
        dlt.Pipeline: The pipeline object with load info
    """
    # Create pipeline
    pipeline = dlt.pipeline(
        pipeline_name="customer_ingestion",
        destination="postgres",
        dataset_name="public",
    )

    # Run pipeline
    load_info = pipeline.run(
        customers_resource(flask_api_url),
        table_name="customers"
    )

    return load_info
