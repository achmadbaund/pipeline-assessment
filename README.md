# Customer Data Pipeline Assessment

A data pipeline built with Flask API, FastAPI, and PostgreSQL using Docker Compose.

## Architecture

```
┌─────────────────┐      ┌──────────────────┐      ┌─────────────────┐
│  Flask API      │ ───> │  FastAPI         │ ───> │  PostgreSQL     │
│  (mock-server)  │      │  (pipeline)      │      │  (database)     │
│  Port: 5000     │      │  Port: 8000      │      │  Port: 5432     │
└─────────────────┘      └──────────────────┘      └─────────────────┘
```

## Services

### 1. Flask Mock Server (mock-server)
- **Port**: 5000
- **Framework**: Flask
- **Purpose**: Serves mock customer data from JSON file
- **Endpoints**:
  - `GET /api/health` - Health check
  - `GET /api/customers?page=1&limit=10` - List customers with pagination
  - `GET /api/customers/{customer_id}` - Get single customer

### 2. FastAPI Pipeline Service (pipeline-service)
- **Port**: 8000
- **Framework**: FastAPI
- **Purpose**: Ingests customer data from Flask to PostgreSQL using dlt library
- **Endpoints**:
  - `GET /` - Service info
  - `GET /health` - Health check
  - `POST /api/ingest?use_dlt=true` - Trigger data ingestion
  - `GET /api/customers` - List customers from PostgreSQL
  - `GET /api/customers/{id}` - Get customer from PostgreSQL
  - `GET /stats` - Ingestion statistics

### 3. PostgreSQL Database
- **Port**: 5432
- **Database**: pipeline_db
- **User**: pipeline_user
- **Password**: pipeline_pass

## Database Schema

```sql
CREATE TABLE customers (
    id VARCHAR PRIMARY KEY,
    customer_id VARCHAR UNIQUE NOT NULL,
    first_name VARCHAR NOT NULL,
    last_name VARCHAR NOT NULL,
    email VARCHAR UNIQUE NOT NULL,
    phone VARCHAR NOT NULL,
    address VARCHAR NOT NULL,
    date_of_birth VARCHAR NOT NULL,
    account_balance NUMERIC(10,2) NOT NULL,
    created_at TIMESTAMP NOT NULL,
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

## Setup Instructions

### Prerequisites
- Docker
- Docker Compose

### Quick Start

1. **Start all services**:
   ```bash
   cd pipeline-assessment
   docker-compose up --build
   ```

2. **Verify services are running**:
   ```bash
   # Check Flask API
   curl http://localhost:5001/api/health

   # Check FastAPI service
   curl http://localhost:8000/health

   # Check PostgreSQL
   docker exec -it pipeline-postgres psql -U pipeline_user -d pipeline_db -c "SELECT version();"
   ```

3. **Trigger data ingestion**:
   ```bash
   # Using dlt library (recommended)
   curl -X POST http://localhost:8000/api/ingest?use_dlt=true

   # Using manual ingestion (fallback)
   curl -X POST http://localhost:8000/api/ingest?use_dlt=false
   ```

4. **Verify data in PostgreSQL**:
   ```bash
   curl http://localhost:8000/api/customers

   # Or query directly
   docker exec -it pipeline-postgres psql -U pipeline_user -d pipeline_db \
     -c "SELECT customer_id, first_name, last_name, email FROM customers;"
   ```

## Testing

### Test Flask API Endpoints

```bash
# Health check
curl http://localhost:5001/api/health

# Get all customers (page 1, limit 10)
curl http://localhost:5001/api/customers?page=1&limit=10

# Get specific customer
curl http://localhost:5001/api/customers/CUST00001
```

### Test FastAPI Pipeline Endpoints

```bash
# Service info
curl http://localhost:8000/

# List customers from database
curl http://localhost:8000/api/customers

# Get specific customer from database
curl http://localhost:8000/api/customers/CUST00001

# Get ingestion stats
curl http://localhost:8000/stats
```

### Test Complete Pipeline Flow

```bash
# 1. Check initial state (should be empty)
curl http://localhost:8000/stats

# 2. Trigger ingestion
curl -X POST http://localhost:8000/api/ingest?use_dlt=true

# 3. Verify data was ingested
curl http://localhost:8000/api/customers

# 4. Check specific customer
curl http://localhost:8000/api/customers/CUST00001

# 5. Re-run ingestion (should upsert, not duplicate)
curl -X POST http://localhost:8000/api/ingest?use_dlt=true
```

## API Documentation

### Flask API (Port 5000)

#### GET /api/health
Health check endpoint.

**Response**:
```json
{
  "status": "healthy",
  "service": "mock-server",
  "timestamp": "2024-03-10T12:00:00"
}
```

#### GET /api/customers
Get paginated list of customers.

**Query Parameters**:
- `page` (default: 1) - Page number
- `limit` (default: 10, max: 100) - Items per page

**Response**:
```json
{
  "data": [...],
  "total": 25,
  "page": 1,
  "limit": 10,
  "total_pages": 3
}
```

#### GET /api/customers/{customer_id}
Get single customer by ID.

**Response**:
```json
{
  "data": {
    "customer_id": "CUST00001",
    "first_name": "John",
    "last_name": "Doe",
    ...
  }
}
```

### FastAPI Pipeline (Port 8000)

#### POST /api/ingest
Trigger data ingestion from Flask to PostgreSQL.

**Query Parameters**:
- `use_dlt` (default: true) - Use dlt library or manual ingestion

**Response**:
```json
{
  "status": "success",
  "method": "dlt",
  "stats": {...}
}
```

#### GET /api/customers
List customers from PostgreSQL.

**Query Parameters**:
- `skip` (default: 0) - Number of records to skip
- `limit` (default: 100) - Maximum records to return

#### GET /api/customers/{id}
Get a single customer by ID from PostgreSQL.

## Project Structure

```
pipeline-assessment/
├── mock-server/
│   ├── data/
│   │   └── customers.json          # Mock customer data (25 records)
│   ├── app.py                       # Flask application
│   ├── generate_data.py             # Data generation script
│   ├── requirements.txt
│   └── Dockerfile
├── pipeline-service/
│   ├── models/
│   │   └── customer.py              # SQLAlchemy Customer model
│   ├── services/
│   │   ├── ingestion.py             # Ingestion service
│   │   └── dlt_pipeline.py          # dlt pipeline configuration
│   ├── main.py                      # FastAPI application
│   ├── database.py                  # Database configuration
│   ├── requirements.txt
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```

## Features Implemented

- ✅ Flask API serving mock data from JSON file
- ✅ Pagination support (page/limit parameters)
- ✅ FastAPI pipeline with dlt library integration
- ✅ PostgreSQL database with proper schema
- ✅ Upsert logic (update existing, insert new)
- ✅ Docker Compose orchestration
- ✅ Health checks for all services
- ✅ Service dependencies (wait for DB)
- ✅ Comprehensive error handling
- ✅ API documentation endpoints

## Troubleshooting

### Services won't start
```bash
# Check logs
docker-compose logs mock-server
docker-compose logs pipeline-service
docker-compose logs postgres
```

### Database connection errors
```bash
# Verify PostgreSQL is ready
docker exec -it pipeline-postgres pg_isready -U pipeline_user

# Check database exists
docker exec -it pipeline-postgres psql -U pipeline_user -d pipeline_db -c "\dt"
```

### Ingestion fails
```bash
# Verify Flask API is accessible
curl http://localhost:5001/api/health
curl http://localhost:5001/api/customers

# Check FastAPI can reach Flask (inside network)
docker exec -it fastapi-pipeline curl http://mock-server:5001/api/health
```

## Cleanup

```bash
# Stop all services
docker-compose down

# Remove volumes (deletes data)
docker-compose down -v

# Rebuild from scratch
docker-compose down -v
docker-compose up --build
```

## Notes

- The pipeline implements upsert logic using customer_id as the unique key
- dlt library is configured with `write_disposition="merge"` for automatic upserts
- Mock data includes 25 customers with realistic fields
- All services have health checks for proper orchestration
- Network isolation ensures services communicate via Docker network
