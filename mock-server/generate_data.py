import json
import os
from datetime import datetime, timedelta
import random

def generate_customers(count=25):
    """Generate mock customer data"""

    first_names = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", "Linda",
                   "William", "Elizabeth", "David", "Susan", "Richard", "Jessica", "Joseph", "Sarah",
                   "Thomas", "Karen", "Charles", "Nancy", "Christopher", "Margaret", "Daniel", "Lisa"]

    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis",
                   "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas"]

    domains = ["gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "icloud.com"]

    addresses = [
        "123 Main St, New York, NY 10001",
        "456 Oak Ave, Los Angeles, CA 90001",
        "789 Pine Rd, Chicago, IL 60601",
        "321 Elm St, Houston, TX 77001",
        "654 Maple Dr, Phoenix, AZ 85001",
        "987 Cedar Ln, Philadelphia, PA 19101",
        "147 Birch Blvd, San Antonio, TX 78201",
        "258 Walnut Way, San Diego, CA 92101",
        "369 Cherry Ct, Dallas, TX 75201",
        "741 Spruce St, San Jose, CA 95101"
    ]

    customers = []
    base_date = datetime.now()

    for i in range(count):
        customer_id = f"CUST{str(i+1).zfill(5)}"
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)

        # Generate date of birth (between 18 and 80 years old)
        days_old = random.randint(6570, 29200)  # 18-80 years in days
        dob = base_date - timedelta(days=days_old)

        # Generate email
        email = f"{first_name.lower()}.{last_name.lower()}{random.randint(1, 999)}@{random.choice(domains)}"

        # Generate phone
        phone = f"+1-{random.randint(200, 999)}-{random.randint(100, 999)}-{random.randint(1000, 9999)}"

        # Generate account balance (between 100 and 50000)
        account_balance = round(random.uniform(100, 50000), 2)

        # Generate created_at (within last year)
        days_ago = random.randint(1, 365)
        created_at = (base_date - timedelta(days=days_ago)).isoformat()

        customers.append({
            "customer_id": customer_id,
            "first_name": first_name,
            "last_name": last_name,
            "email": email,
            "phone": phone,
            "address": random.choice(addresses),
            "date_of_birth": dob.strftime("%Y-%m-%d"),
            "account_balance": account_balance,
            "created_at": created_at
        })

    return customers


if __name__ == '__main__':
    # Create data directory
    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    os.makedirs(data_dir, exist_ok=True)

    # Generate customers
    customers = generate_customers(25)

    # Save to JSON file
    output_file = os.path.join(data_dir, 'customers.json')
    with open(output_file, 'w') as f:
        json.dump(customers, f, indent=2)

    print(f"✅ Generated {len(customers)} customers")
    print(f"📁 Saved to: {output_file}")
