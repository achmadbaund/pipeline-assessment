import json
import os
from datetime import datetime, timedelta
from flask import Flask, jsonify, request, abort
import math

app = Flask(__name__)

# Configuration
DATA_FILE = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')
DEFAULT_PAGE_SIZE = 10
MAX_PAGE_SIZE = 100


def load_customers():
    """Load customers from JSON file"""
    try:
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []


@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "mock-server",
        "timestamp": datetime.utcnow().isoformat()
    })


@app.route('/api/customers', methods=['GET'])
def get_customers():
    """Get paginated list of customers"""
    customers = load_customers()

    # Get pagination params
    page = request.args.get('page', 1, type=int)
    limit = request.args.get('limit', DEFAULT_PAGE_SIZE, type=int)

    # Validate pagination params
    if page < 1:
        page = 1
    if limit < 1 or limit > MAX_PAGE_SIZE:
        limit = DEFAULT_PAGE_SIZE

    # Calculate pagination
    total = len(customers)
    total_pages = math.ceil(total / limit)

    # Ensure page is within range
    if page > total_pages and total_pages > 0:
        page = total_pages

    start_idx = (page - 1) * limit
    end_idx = start_idx + limit

    paginated_customers = customers[start_idx:end_idx]

    return jsonify({
        "data": paginated_customers,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": total_pages
    })


@app.route('/api/customers/<customer_id>', methods=['GET'])
def get_customer(customer_id):
    """Get single customer by ID"""
    customers = load_customers()

    # Find customer by ID
    customer = next((c for c in customers if c['customer_id'] == customer_id), None)

    if not customer:
        abort(404, description=f"Customer with ID '{customer_id}' not found")

    return jsonify({
        "data": customer
    })


@app.errorhandler(404)
def not_found(error):
    """Handle 404 errors"""
    return jsonify({
        "error": {
            "code": "NOT_FOUND",
            "message": str(error.description)
        }
    }), 404


@app.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    return jsonify({
        "error": {
            "code": "INTERNAL_ERROR",
            "message": "Internal server error"
        }
    }), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
