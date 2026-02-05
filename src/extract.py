"""Data extraction - generates synthetic e-commerce data."""

import random
import string
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict
import pandas as pd
import numpy as np
from src.config import RAW_DATA_DIR


def generate_raw_data(
    n_customers: int = 300,
    n_products: int = 80,
    n_orders: int = 1200,
    seed: int = 7
) -> Dict[str, Path]:
    """
    Generate synthetic e-commerce data with intentional "messiness".
    
    Args:
        n_customers: Number of customers to generate
        n_products: Number of products to generate
        n_orders: Number of orders to generate
        seed: Random seed for reproducibility
    
    Returns:
        Dictionary mapping data type to file path
    """
    random.seed(seed)
    np.random.seed(seed)
    
    print("📦 Generating synthetic e-commerce data...")
    
    # ===== CUSTOMERS =====
    first_names = ["James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael", 
                   "Linda", "William", "Barbara", "David", "Elizabeth", "Richard", "Susan",
                   "Joseph", "Jessica", "Thomas", "Sarah", "Charles", "Karen", "Daniel",
                   "Nancy", "Matthew", "Lisa", "Anthony", "Betty", "Mark", "Margaret",
                   "Donald", "Sandra", "Steven", "Ashley", "Paul", "Kimberly", "Andrew",
                   "Emily", "Joshua", "Donna", "Kenneth", "Michelle", "Kevin", "Dorothy",
                   "Brian", "Carol", "George", "Amanda", "Timothy", "Melissa", "Ronald",
                   "Deborah", "Edward", "Stephanie", "Jason", "Rebecca", "Jeffrey", "Sharon"]
    
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
                  "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez",
                  "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
                  "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark",
                  "Ramirez", "Lewis", "Robinson", "Walker", "Young", "Allen", "King",
                  "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores", "Green",
                  "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell",
                  "Carter", "Roberts"]
    
    cities_states = [
        ("New York", "NY"), ("Los Angeles", "CA"), ("Chicago", "IL"), ("Houston", "TX"),
        ("Phoenix", "AZ"), ("Philadelphia", "PA"), ("San Antonio", "TX"), ("San Diego", "CA"),
        ("Dallas", "TX"), ("San Jose", "CA"), ("Austin", "TX"), ("Jacksonville", "FL"),
        ("Fort Worth", "TX"), ("Columbus", "OH"), ("Charlotte", "NC"), ("San Francisco", "CA"),
        ("Indianapolis", "IN"), ("Seattle", "WA"), ("Denver", "CO"), ("Boston", "MA"),
        ("Portland", "OR"), ("Nashville", "TN"), ("Detroit", "MI"), ("Memphis", "TN"),
        ("Oklahoma City", "OK"), ("Las Vegas", "NV"), ("Louisville", "KY"), ("Baltimore", "MD"),
        ("Milwaukee", "WI"), ("Albuquerque", "NM"), ("Tucson", "AZ"), ("Fresno", "CA"),
        ("Mesa", "AZ"), ("Sacramento", "CA"), ("Atlanta", "GA"), ("Kansas City", "MO"),
        ("Colorado Springs", "CO"), ("Miami", "FL"), ("Raleigh", "NC"), ("Omaha", "NE")
    ]
    
    customers_data = []
    base_date = datetime(2023, 1, 1)
    
    for i in range(n_customers):
        customer_id = f"cus_{i+1:05d}"
        first_name = random.choice(first_names)
        last_name = random.choice(last_names)
        email = f"{first_name.lower()}.{last_name.lower()}{random.randint(1, 999)}@email.com"
        city, state = random.choice(cities_states)
        created_at = base_date + timedelta(days=random.randint(0, 365))
        
        customers_data.append({
            'customer_id': customer_id,
            'first_name': first_name,
            'last_name': last_name,
            'email': email,
            'city': city,
            'state': state,
            'created_at': created_at
        })
    
    # Add intentional duplicates (same customer_id, slightly different data)
    for _ in range(5):
        dup = random.choice(customers_data).copy()
        dup['email'] = f"updated.{dup['email']}"
        dup['created_at'] = dup['created_at'] + timedelta(days=30)
        customers_data.append(dup)
    
    df_customers = pd.DataFrame(customers_data)
    customers_path = RAW_DATA_DIR / 'customers.csv'
    df_customers.to_csv(customers_path, index=False)
    print(f"  ✓ Generated {len(df_customers)} customer records (with duplicates)")
    
    # ===== PRODUCTS =====
    categories = ["Electronics", "Clothing", "Home & Garden", "Sports & Outdoors", "Books & Media"]
    
    product_names = {
        "Electronics": ["Wireless Headphones", "Smart Watch", "Bluetooth Speaker", "USB-C Cable",
                       "Phone Case", "Laptop Stand", "Webcam", "Keyboard", "Mouse", "Monitor",
                       "Tablet", "Power Bank", "HDMI Cable", "External Hard Drive", "SD Card"],
        "Clothing": ["T-Shirt", "Jeans", "Sneakers", "Jacket", "Dress", "Sweater", "Shorts",
                    "Socks", "Hat", "Scarf", "Gloves", "Belt", "Hoodie", "Polo Shirt", "Boots"],
        "Home & Garden": ["Coffee Maker", "Blender", "Toaster", "Lamp", "Pillow", "Blanket",
                         "Plant Pot", "Garden Hose", "Tool Set", "Picture Frame", "Candle",
                         "Curtains", "Rug", "Trash Can", "Storage Box"],
        "Sports & Outdoors": ["Yoga Mat", "Dumbbells", "Water Bottle", "Resistance Bands",
                             "Camping Tent", "Backpack", "Bicycle Helmet", "Running Shoes",
                             "Soccer Ball", "Tennis Racket", "Sleeping Bag", "Hiking Boots",
                             "Jump Rope", "Foam Roller", "Camping Chair"],
        "Books & Media": ["Fiction Novel", "Cookbook", "Biography", "Self-Help Book", "Magazine",
                         "Board Game", "Puzzle", "Journal", "Art Supplies", "Music Album",
                         "DVD Movie", "Audiobook", "Comics", "Calendar", "Stickers"]
    }
    
    products_data = []
    product_idx = 1
    
    for category in categories:
        category_products = product_names[category]
        n_category_products = n_products // len(categories)
        
        for j in range(n_category_products):
            if product_idx > n_products:
                break
            
            product_id = f"prd_{product_idx:05d}"
            product_name = category_products[j % len(category_products)]
            
            # Price ranges by category
            price_ranges = {
                "Electronics": (15.99, 299.99),
                "Clothing": (9.99, 89.99),
                "Home & Garden": (12.99, 149.99),
                "Sports & Outdoors": (14.99, 199.99),
                "Books & Media": (4.99, 49.99)
            }
            min_price, max_price = price_ranges[category]
            price = round(random.uniform(min_price, max_price), 2)
            
            products_data.append({
                'product_id': product_id,
                'product_name': f"{product_name} {random.choice(['Pro', 'Plus', 'Max', 'Lite', 'Classic'])}",
                'category': category,
                'price': price
            })
            product_idx += 1
    
    df_products = pd.DataFrame(products_data)
    products_path = RAW_DATA_DIR / 'products.csv'
    df_products.to_csv(products_path, index=False)
    print(f"  ✓ Generated {len(df_products)} products")
    
    # ===== ORDERS =====
    orders_data = []
    order_items_data = []
    payments_data = []
    
    order_statuses = ["completed", "shipped", "processing", "cancelled"]
    payment_methods = ["credit_card", "debit_card", "paypal", "bank_transfer", "apple_pay"]
    payment_statuses = ["paid", "pending", "failed"]
    
    order_start_date = datetime(2024, 1, 1)
    order_end_date = datetime(2025, 12, 31)
    
    item_id_counter = 1
    payment_id_counter = 1
    
    valid_customer_ids = [c['customer_id'] for c in customers_data[:n_customers]]  # Exclude duplicates
    valid_product_ids = [p['product_id'] for p in products_data]
    
    for i in range(n_orders):
        order_id = f"ord_{i+1:06d}"
        customer_id = random.choice(valid_customer_ids)
        order_date = order_start_date + timedelta(
            days=random.randint(0, (order_end_date - order_start_date).days)
        )
        status = random.choice(order_statuses)
        
        orders_data.append({
            'order_id': order_id,
            'customer_id': customer_id,
            'order_date': order_date,
            'status': status
        })
        
        # Generate order items (1-5 items per order)
        n_items = random.randint(1, 5)
        order_total = 0
        
        for _ in range(n_items):
            order_item_id = f"item_{item_id_counter:07d}"
            product = random.choice(products_data)
            product_id = product['product_id']
            unit_price = product['price']
            
            # Intentionally set some quantities to null
            if random.random() < 0.02:  # 2% null quantities
                quantity = None
            else:
                quantity = random.randint(1, 5)
            
            if quantity is not None:
                order_total += quantity * unit_price
            
            order_items_data.append({
                'order_item_id': order_item_id,
                'order_id': order_id,
                'product_id': product_id,
                'quantity': quantity,
                'unit_price': unit_price
            })
            item_id_counter += 1
        
        # Generate payment (most orders have 1 payment, some have multiple attempts)
        n_payments = random.choices([1, 2], weights=[0.9, 0.1])[0]
        
        for p in range(n_payments):
            payment_id = f"pay_{payment_id_counter:07d}"
            payment_date = order_date + timedelta(minutes=random.randint(5, 120))
            payment_method = random.choice(payment_methods)
            
            # First payment attempt has higher success rate
            if p == 0:
                payment_status = random.choices(
                    payment_statuses,
                    weights=[0.85, 0.10, 0.05]  # 85% paid, 10% pending, 5% failed
                )[0]
            else:
                payment_status = random.choices(
                    payment_statuses,
                    weights=[0.70, 0.15, 0.15]
                )[0]
            
            payments_data.append({
                'payment_id': payment_id,
                'order_id': order_id,
                'payment_date': payment_date,
                'amount': round(order_total, 2),
                'payment_method': payment_method,
                'payment_status': payment_status
            })
            payment_id_counter += 1
    
    df_orders = pd.DataFrame(orders_data)
    orders_path = RAW_DATA_DIR / 'orders.csv'
    df_orders.to_csv(orders_path, index=False)
    print(f"  ✓ Generated {len(df_orders)} orders")
    
    df_order_items = pd.DataFrame(order_items_data)
    order_items_path = RAW_DATA_DIR / 'order_items.csv'
    df_order_items.to_csv(order_items_path, index=False)
    print(f"  ✓ Generated {len(df_order_items)} order items (some with null quantities)")
    
    # ===== PAYMENTS (JSON) =====
    payments_path = RAW_DATA_DIR / 'payments.json'
    df_payments = pd.DataFrame(payments_data)
    df_payments.to_json(payments_path, orient='records', date_format='iso', indent=2)
    print(f"  ✓ Generated {len(df_payments)} payment records (JSON)")
    
    print("✅ Data generation complete\n")
    
    return {
        'customers': customers_path,
        'products': products_path,
        'orders': orders_path,
        'order_items': order_items_path,
        'payments': payments_path
    }


if __name__ == '__main__':
    # Test data generation
    files = generate_raw_data()
    print("\nGenerated files:")
    for name, path in files.items():
        print(f"  {name}: {path}")
