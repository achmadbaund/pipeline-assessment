import requests
from typing import List, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session

from database import settings
from models.customer import Customer
from services.dlt_pipeline import run_dlt_ingestion


class IngestionService:
    """Service for ingesting customer data from Flask API"""

    def __init__(self):
        self.flask_api_url = settings.flask_api_url

    def fetch_all_customers(self) -> List[Dict[str, Any]]:
        """
        Fetch all customers from Flask API using pagination
        Implements upsert logic by fetching all pages
        """
        all_customers = []
        page = 1
        limit = 100  # Maximum page size

        while True:
            try:
                response = requests.get(
                    f"{self.flask_api_url}/api/customers",
                    params={"page": page, "limit": limit},
                    timeout=30
                )
                response.raise_for_status()

                data = response.json()
                customers = data.get("data", [])
                all_customers.extend(customers)

                # Check if there are more pages
                if page >= data.get("total_pages", 1):
                    break

                page += 1

            except requests.RequestException as e:
                raise Exception(f"Failed to fetch customers from Flask API: {str(e)}")

        return all_customers

    def upsert_customers(self, db: Session, customers: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Upsert customers to PostgreSQL
        Updates existing records or inserts new ones based on customer_id
        """
        created = 0
        updated = 0

        for customer_data in customers:
            # Parse created_at string to datetime
            if isinstance(customer_data.get("created_at"), str):
                customer_data["created_at"] = datetime.fromisoformat(
                    customer_data["created_at"].replace("Z", "+00:00")
                )

            # Try to find existing customer
            existing = db.query(Customer).filter(
                Customer.customer_id == customer_data["customer_id"]
            ).first()

            if existing:
                # Update existing customer
                existing.first_name = customer_data["first_name"]
                existing.last_name = customer_data["last_name"]
                existing.email = customer_data["email"]
                existing.phone = customer_data["phone"]
                existing.address = customer_data["address"]
                existing.date_of_birth = customer_data["date_of_birth"]
                existing.account_balance = customer_data["account_balance"]
                existing.created_at = customer_data["created_at"]
                updated += 1
            else:
                # Create new customer
                new_customer = Customer(**customer_data)
                db.add(new_customer)
                created += 1

        try:
            db.commit()
        except Exception as e:
            db.rollback()
            raise Exception(f"Failed to save customers to database: {str(e)}")

        return {"created": created, "updated": updated}

    def ingest_with_dlt(self) -> Dict[str, Any]:
        """
        Ingest customers using dlt library
        Returns ingestion statistics
        """
        try:
            result = run_dlt_ingestion(self.flask_api_url)
            return {
                "status": "success",
                "method": "dlt",
                "stats": result
            }
        except Exception as e:
            return {
                "status": "error",
                "method": "dlt",
                "error": str(e)
            }

    def manual_ingest(self, db: Session) -> Dict[str, Any]:
        """
        Manual ingestion without dlt
        """
        try:
            customers = self.fetch_all_customers()
            stats = self.upsert_customers(db, customers)

            return {
                "status": "success",
                "total_fetched": len(customers),
                "stats": stats
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
