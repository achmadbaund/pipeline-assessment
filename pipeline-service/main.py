from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import List
import uvicorn

from database import get_db, init_db, settings
from models.customer import Customer
from services.ingestion import IngestionService


app = FastAPI(
    title="Customer Pipeline API",
    description="FastAPI service that ingests customer data from Flask to PostgreSQL",
    version="1.0.0"
)

ingestion_service = IngestionService()


@app.on_event("startup")
async def startup_event():
    """Initialize database on startup"""
    init_db()


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "service": "pipeline-service",
        "status": "running",
        "flask_api_url": settings.flask_api_url,
        "database_url": settings.database_url
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "pipeline-service",
        "timestamp": init_db.__module__
    }


@app.post("/api/ingest")
async def ingest_customers(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db)
):
    """
    Trigger customer ingestion from Flask API to PostgreSQL

    Args:
        db: Database session

    Returns:
        Ingestion result with records_processed count
    """
    try:
        # Use manual ingestion (as per assessment requirements)
        result = ingestion_service.manual_ingest(db)

        if result["status"] == "success":
            # Return format matching assessment requirements
            records_processed = result["total_fetched"]
            return {
                "status": "success",
                "records_processed": records_processed
            }
        else:
            raise HTTPException(
                status_code=500,
                detail=result.get("error", "Ingestion failed")
            )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Ingestion failed: {str(e)}"
        )


@app.get("/api/customers")
async def list_customers(
    page: int = 1,
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """
    List all customers from PostgreSQL with pagination

    Args:
        page: Page number (default: 1)
        limit: Items per page (default: 10)
        db: Database session

    Returns:
        List of customers with pagination info
    """
    # Validate pagination params
    if page < 1:
        page = 1
    if limit < 1:
        limit = 10

    # Calculate offset
    offset = (page - 1) * limit

    # Get paginated customers
    customers = db.query(Customer).offset(offset).limit(limit).all()
    total = db.query(Customer).count()

    return {
        "data": [customer.to_dict() for customer in customers],
        "total": total,
        "page": page,
        "limit": limit
    }


@app.get("/api/customers/{id}")
async def get_customer(id: str, db: Session = Depends(get_db)):
    """
    Get a single customer by customer_id from PostgreSQL

    Args:
        id: Customer ID from Flask API
        db: Database session

    Returns:
        Customer details
    """
    customer = db.query(Customer).filter(
        Customer.customer_id == id
    ).first()

    if not customer:
        raise HTTPException(
            status_code=404,
            detail=f"Customer with ID '{id}' not found"
        )

    return {"data": customer.to_dict()}


@app.get("/stats")
async def get_ingestion_stats(db: Session = Depends(get_db)):
    """
    Get ingestion statistics

    Args:
        db: Database session

    Returns:
        Statistics about ingested customers
    """
    total_customers = db.query(Customer).count()

    return {
        "total_customers": total_customers,
        "flask_api_url": settings.flask_api_url,
        "database_connected": True
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
