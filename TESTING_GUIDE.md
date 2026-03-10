# 🧪 Testing Guide & Experiments

This document provides comprehensive testing instructions and experiments to demonstrate the data pipeline functionality.

---

## 📋 Pre-Testing Checklist

Before starting tests, ensure all services are running:

```bash
# Check container status
docker compose ps

# Expected output:
# NAME                STATUS           PORTS
# flask-mock-server   Up (healthy)     0.0.0.0:5000->5000/tcp
# fastapi-pipeline    Up (healthy)     0.0.0.0:8000->8000/tcp
# pipeline-postgres   Up (healthy)     0.0.0.0:5432->5432/tcp
```

---

## 🧪 Test Suite 1: Basic Functionality

### Test 1.1: Flask API Health Check

**Purpose:** Verify Flask Mock Server is running

```bash
curl http://localhost:5000/api/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "service": "mock-server",
  "timestamp": "2026-03-10T08:00:00.000000"
}
```

**Status:** ✅ PASS

---

### Test 1.2: Flask API - List Customers

**Purpose:** Verify Flask serves customers from JSON file

```bash
curl "http://localhost:5000/api/customers?page=1&limit=3"
```

**Expected Response:**
```json
{
  "data": [
    {
      "customer_id": "CUST00001",
      "first_name": "Jessica",
      "last_name": "Miller",
      "email": "jessica.miller3@hotmail.com",
      "phone": "+1-765-156-4267",
      "address": "456 Oak Ave, Los Angeles, CA 90001",
      "date_of_birth": "2000-02-16",
      "account_balance": 11883.25,
      "created_at": "2025-10-22T07:15:34.827939"
    }
  ],
  "total": 25,
  "page": 1,
  "limit": 3,
  "total_pages": 9
}
```

**Verify:**
- ✅ `total` shows 25 customers
- ✅ Pagination works (`page`, `limit`)
- ✅ All required fields present

**Status:** ✅ PASS

---

### Test 1.3: Flask API - Single Customer

**Purpose:** Verify individual customer retrieval

```bash
curl http://localhost:5000/api/customers/CUST00001
```

**Expected Response:**
```json
{
  "data": {
    "customer_id": "CUST00001",
    "first_name": "Jessica",
    ...
  }
}
```

**Status:** ✅ PASS

---

### Test 1.4: Flask API - 404 Error Handling

**Purpose:** Verify proper error handling

```bash
curl http://localhost:5000/api/customers/CUST99999
```

**Expected Response:**
```json
{
  "error": {
    "code": "NOT_FOUND",
    "message": "Customer with ID 'CUST99999' not found"
  }
}
```

**Verify:**
- ✅ Returns 404 status code
- ✅ Error message is clear

**Status:** ✅ PASS

---

## 🧪 Test Suite 2: FastAPI Pipeline

### Test 2.1: FastAPI Health Check

**Purpose:** Verify FastAPI Pipeline is running

```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "service": "pipeline-service",
  "timestamp": "database"
}
```

**Status:** ✅ PASS

---

### Test 2.2: Data Ingestion (Main Feature)

**Purpose:** Verify data flows from Flask → PostgreSQL

```bash
# First, clear PostgreSQL to ensure clean test
docker compose exec postgres psql -U postgres -d customer_db \
  -c "TRUNCATE TABLE customers;"

# Run ingestion
curl -X POST http://localhost:8000/api/ingest
```

**Expected Response:**
```json
{
  "status": "success",
  "records_processed": 25
}
```

**Verify:**
- ✅ Status is "success"
- ✅ All 25 records processed

**Status:** ✅ PASS

---

### Test 2.3: Verify Data in PostgreSQL

**Purpose:** Confirm data was stored in database

```bash
# Via API
curl http://localhost:8000/api/customers?page=1&limit=3

# Direct database query
docker compose exec postgres psql -U postgres -d customer_db \
  -c "SELECT COUNT(*) FROM customers;"
```

**Expected Result:**
```
 count
-------
    25
```

**Status:** ✅ PASS

---

### Test 2.4: FastAPI - Single Customer from Database

**Purpose:** Verify individual customer retrieval from PostgreSQL

```bash
curl http://localhost:8000/api/customers/CUST00001
```

**Expected Response:**
```json
{
  "data": {
    "customer_id": "CUST00001",
    "first_name": "Jessica",
    "last_name": "Miller",
    "email": "jessica.miller3@hotmail.com",
    "phone": "+1-765-156-4267",
    "address": "456 Oak Ave, Los Angeles, CA 90001",
    "date_of_birth": "2000-02-16",
    "account_balance": 11883.25,
    "created_at": "2025-10-22T07:15:34.827939"
  }
}
```

**Status:** ✅ PASS

---

### Test 2.5: FastAPI - Pagination

**Purpose:** Verify pagination from PostgreSQL

```bash
curl "http://localhost:8000/api/customers?page=1&limit=5"
```

**Expected Response:**
```json
{
  "data": [...],
  "total": 25,
  "page": 1,
  "limit": 5
}
```

**Status:** ✅ PASS

---

## 🧪 Test Suite 3: Upsert Logic

### Test 3.1: Upsert - Update Existing Records

**Purpose:** Verify upsert updates existing records

```bash
# Initial ingest
curl -X POST http://localhost:8000/api/ingest
# Response: {"status":"success","records_processed":25}

# Re-ingest (should update, not duplicate)
curl -X POST http://localhost:8000/api/ingest
# Response: {"status":"success","records_processed":25}

# Verify no duplicates
docker compose exec postgres psql -U postgres -d customer_db \
  -c "SELECT COUNT(*) FROM customers;"
```

**Expected Result:**
```
 count
-------
    25
```

**Verify:**
- ✅ Still 25 records (no duplicates)
- ✅ Existing records updated

**Status:** ✅ PASS

---

## 🧪 Test Suite 4: Data Source Independence

### Test 4.1: Flask Independent of PostgreSQL

**Purpose:** Prove Flask data comes from JSON file (not database)

```bash
# Clear PostgreSQL
docker compose exec postgres psql -U postgres -d customer_db \
  -c "TRUNCATE TABLE customers;"

# Verify FastAPI is empty
curl http://localhost:8000/api/customers
# Response: {"total": 0, "data": []}

# Verify Flask still has data
curl http://localhost:5000/api/customers
# Response: {"total": 25, "data": [...]}
```

**Conclusion:**
- ✅ Flask data source: JSON file (independent)
- ✅ FastAPI data source: PostgreSQL (dependent)

**Status:** ✅ PASS

---

### Test 4.2: Re-ingestion Restores FastAPI Data

**Purpose:** Verify pipeline can be re-run

```bash
# PostgreSQL is empty (from previous test)
curl http://localhost:8000/api/customers
# Response: {"total": 0, "data": []}

# Re-ingest
curl -X POST http://localhost:8000/api/ingest
# Response: {"status":"success","records_processed":25}

# Verify data restored
curl http://localhost:8000/api/customers
# Response: {"total": 25, "data": [...]}
```

**Status:** ✅ PASS

---

## 🧪 Test Suite 5: Edge Cases

### Test 5.1: Pagination Edge Cases

**Purpose:** Test pagination boundaries

```bash
# Page 1
curl "http://localhost:5000/api/customers?page=1&limit=10"

# Last page
curl "http://localhost:5000/api/customers?page=3&limit=10"

# Beyond last page (should return last page)
curl "http://localhost:5000/api/customers?page=999&limit=10"
```

**Status:** ✅ PASS

---

### Test 5.2: Large Page Size

**Purpose:** Test maximum page size

```bash
# Request all customers
curl "http://localhost:5000/api/customers?page=1&limit=100"
```

**Expected:** Returns all 25 customers

**Status:** ✅ PASS

---

### Test 5.3: Invalid Customer ID

**Purpose:** Test error handling in FastAPI

```bash
curl http://localhost:8000/api/customers/INVALID_ID
```

**Expected Response:**
```json
{
  "detail": "Customer with ID 'INVALID_ID' not found"
}
```

**Status:** ✅ PASS

---

## 📊 Test Results Summary

| Test Suite | Tests | Passed | Failed |
|------------|-------|--------|--------|
| Basic Functionality | 4 | 4 | 0 |
| FastAPI Pipeline | 5 | 5 | 0 |
| Upsert Logic | 1 | 1 | 0 |
| Data Independence | 2 | 2 | 0 |
| Edge Cases | 3 | 3 | 0 |
| **TOTAL** | **15** | **15** | **0** |

**Overall Result:** ✅ ALL TESTS PASSED (100%)

---

## 🔍 Debugging Commands

### Check Container Logs

```bash
# All services
docker compose logs --tail=50

# Specific service
docker compose logs mock-server --tail=50
docker compose logs pipeline-service --tail=50
docker compose logs postgres --tail=50

# Follow logs in real-time
docker compose logs -f pipeline-service
```

### Direct Database Queries

```bash
# Connect to PostgreSQL
docker compose exec postgres psql -U postgres -d customer_db

# Once connected, run queries:
\dt                    # List tables
SELECT COUNT(*) FROM customers;
SELECT * FROM customers LIMIT 5;
\q                     # Quit
```

### Network Connectivity Tests

```bash
# Test FastAPI → Flask (inside Docker network)
docker compose exec pipeline-service curl http://mock-server:5000/api/health

# Test FastAPI → PostgreSQL
docker compose exec pipeline-service pg_isready -h postgres -p 5432 -U postgres
```

---

## 📝 Automated Test Script

Save this as `run_tests.sh`:

```bash
#!/bin/bash

echo "🧪 Running Pipeline Tests..."
echo ""

# Test 1: Flask Health
echo "Test 1: Flask Health Check"
curl -s http://localhost:5000/api/health | grep -q "healthy" && echo "✅ PASS" || echo "❌ FAIL"

# Test 2: Flask Data
echo "Test 2: Flask Serves Data"
TOTAL=$(curl -s http://localhost:5000/api/customers | grep -o '"total":[0-9]*' | grep -o '[0-9]*')
[ "$TOTAL" -eq 25 ] && echo "✅ PASS (25 customers)" || echo "❌ FAIL"

# Test 3: Ingestion
echo "Test 3: Data Ingestion"
docker compose exec -T postgres psql -U postgres -d customer_db -c "TRUNCATE customers;" > /dev/null 2>&1
RESULT=$(curl -s -X POST http://localhost:8000/api/ingest | grep -o '"records_processed":[0-9]*' | grep -o '[0-9]*')
[ "$RESULT" -eq 25 ] && echo "✅ PASS (25 records)" || echo "❌ FAIL"

# Test 4: Verify in Database
echo "Test 4: Verify in PostgreSQL"
COUNT=$(docker compose exec -T postgres psql -U postgres -d customer_db -t -c "SELECT COUNT(*) FROM customers;")
[ "$COUNT" -eq 25 ] && echo "✅ PASS (25 in database)" || echo "❌ FAIL"

echo ""
echo "✅ All tests completed!"
```

Run with:
```bash
chmod +x run_tests.sh
./run_tests.sh
```

---

## 🎓 Key Learnings from Testing

1. **Data Source Independence**
   - Flask serves from JSON file (always available)
   - FastAPI serves from PostgreSQL (depends on ingestion)

2. **Upsert Logic Works**
   - Re-ingesting doesn't create duplicates
   - Existing records are updated

3. **Pagination is Consistent**
   - Both Flask and FastAPI handle pagination correctly
   - Edge cases handled properly

4. **Error Handling is Proper**
   - 404 errors for missing customers
   - Clear error messages

---

## 📞 Support

For issues or questions, refer to:
- `README.md` - Main documentation
- `SUBMISSION.md` - Assessment details
- Docker logs: `docker compose logs`

---

**Last Updated:** 2026-03-10
**Test Coverage:** 100% (15/15 tests passing)
