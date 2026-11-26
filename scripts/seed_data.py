"""Create ShuttleCo's fake database: customers, products and orders.

Run from the project folder:  uv run python scripts/seed_data.py
The product list here must match orgs/shuttleco/docs/product_guide.md.
"""

import random
import sqlite3
from datetime import date, timedelta
from pathlib import Path

random.seed(42)  # same fake data every time you run it

DB = Path("orgs/shuttleco/data.db")
DB.parent.mkdir(parents=True, exist_ok=True)
if DB.exists():
    DB.unlink()  # start fresh

conn = sqlite3.connect(DB)
c = conn.cursor()

c.executescript("""
CREATE TABLE customers (
    id INTEGER PRIMARY KEY,
    name TEXT,
    email TEXT,
    province TEXT
);
CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT,
    category TEXT,
    price REAL,
    stock INTEGER
);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    customer_id INTEGER,
    product_id INTEGER,
    quantity INTEGER,
    order_date TEXT,
    status TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(id),
    FOREIGN KEY (product_id) REFERENCES products(id)
);
""")

# --- 20 fake customers -------------------------------------------------------
first = ["Alex", "Jordan", "Sam", "Taylor", "Morgan", "Casey", "Riley", "Jamie", "Avery", "Quinn"]
last = ["Chen", "Patel", "Nguyen", "Smith", "Kim", "Lee", "Garcia", "Singh", "Brown", "Wong"]
provinces = ["ON", "ON", "ON", "QC", "BC", "AB", "MB", "NS", "NL", "YT"]
for i in range(1, 21):
    f, l = random.choice(first), random.choice(last)
    c.execute(
        "INSERT INTO customers VALUES (?, ?, ?, ?)",
        (i, f"{f} {l}", f"{f.lower()}.{l.lower()}{i}@example.com", random.choice(provinces)),
    )

# --- 30 products (same order and prices as product_guide.md) ------------------
products = [
    # rackets
    ("AeroSmash 90", "racket", 219.99),
    ("AeroSmash 70", "racket", 169.99),
    ("AeroSmash 50", "racket", 119.99),
    ("AeroSmash 30", "racket", 89.99),
    ("Featherline Control Pro", "racket", 189.99),
    ("Featherline Control 6", "racket", 129.99),
    ("Featherline Speed 8", "racket", 149.99),
    ("Featherline Speed 4", "racket", 99.99),
    ("Featherline Junior", "racket", 49.99),
    ("Vortex Lite 5U", "racket", 79.99),
    ("Vortex Starter Set", "racket", 59.99),
    ("Vortex Power X", "racket", 69.99),
    # shoes
    ("CourtGrip Pro", "shoes", 149.99),
    ("CourtGrip Lite", "shoes", 99.99),
    ("CourtGrip Wide", "shoes", 109.99),
    ("CourtGrip Junior", "shoes", 59.99),
    ("SwiftStep Indoor", "shoes", 119.99),
    ("SwiftStep Flex", "shoes", 89.99),
    # shuttles
    ("Tournament Feather Shuttles (12)", "shuttles", 39.99),
    ("Club Feather Shuttles (12)", "shuttles", 29.99),
    ("Training Feather Shuttles (12)", "shuttles", 22.99),
    ("Nylon Shuttles, Medium (6)", "shuttles", 14.99),
    ("Nylon Shuttles, Slow (6)", "shuttles", 14.99),
    ("Outdoor Wind Shuttles (6)", "shuttles", 19.99),
    # bags, apparel, accessories
    ("ShuttleCo Overgrip (3 pack)", "accessories", 9.99),
    ("ShuttleCo Replacement String Set", "accessories", 14.99),
    ("ShuttleCo Racket Bag 6R", "bags", 79.99),
    ("ShuttleCo Backpack", "bags", 54.99),
    ("ShuttleCo Sweatband Set", "accessories", 11.99),
    ("ShuttleCo Court Shirt", "apparel", 34.99),
]
for i, (name, category, price) in enumerate(products, start=1):
    stock = random.choice([0, 0, 3, 8, 15, 25, 40])  # some out of stock on purpose
    c.execute("INSERT INTO products VALUES (?, ?, ?, ?, ?)", (i, name, category, price, stock))

# --- 60 orders, numbered #1001 to #1060 ---------------------------------------
statuses = ["processing", "shipped", "delivered", "delivered", "delivered", "returned", "cancelled"]
today = date(2026, 11, 26)
for order_id in range(1001, 1061):
    c.execute(
        "INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)",
        (
            order_id,
            random.randint(1, 20),
            random.randint(1, len(products)),
            random.choice([1, 1, 1, 2]),
            (today - timedelta(days=random.randint(1, 90))).isoformat(),
            random.choice(statuses),
        ),
    )

conn.commit()
conn.close()
print(f"Created {DB}: 20 customers, {len(products)} products, 60 orders")
