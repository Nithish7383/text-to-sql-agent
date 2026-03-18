import sqlite3
import os
import random
from datetime import datetime, timedelta

# Always resolve DB path relative to this file — works from any working directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH  = os.path.join(BASE_DIR, "..", "data", "sample.db")


def get_db_path() -> str:
    return os.path.abspath(DB_PATH)


def create_sample_database():
    """
    Creates a SQLite database with realistic e-commerce sample data.
    Safe to call multiple times — skips creation if DB already exists.
    """
    db_path = get_db_path()
    os.makedirs(os.path.dirname(db_path), exist_ok=True)

    if os.path.exists(db_path):
        return db_path

    conn   = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS customers (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            email       TEXT UNIQUE NOT NULL,
            city        TEXT NOT NULL,
            joined_date TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS products (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            category    TEXT NOT NULL,
            price       REAL NOT NULL,
            stock       INTEGER NOT NULL
        );

        CREATE TABLE IF NOT EXISTS orders (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_id  INTEGER NOT NULL,
            product_id   INTEGER NOT NULL,
            quantity     INTEGER NOT NULL,
            total_amount REAL NOT NULL,
            order_date   TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(id),
            FOREIGN KEY (product_id)  REFERENCES products(id)
        );
    """)

    # Sample customers
    customers = [
        ("Nithish A",      "nithish@example.com",  "Chennai"),
        ("Priya S",        "priya@example.com",    "Bangalore"),
        ("Arjun K",        "arjun@example.com",    "Mumbai"),
        ("Sneha R",        "sneha@example.com",    "Hyderabad"),
        ("Vikram M",       "vikram@example.com",   "Chennai"),
        ("Ananya T",       "ananya@example.com",   "Pune"),
        ("Rahul G",        "rahul@example.com",    "Delhi"),
        ("Kavya P",        "kavya@example.com",    "Bangalore"),
        ("Suresh N",       "suresh@example.com",   "Coimbatore"),
        ("Divya L",        "divya@example.com",    "Madurai"),
        ("Karthik B",      "karthik@example.com",  "Chennai"),
        ("Meena V",        "meena@example.com",    "Hyderabad"),
        ("Arun D",         "arun@example.com",     "Mumbai"),
        ("Lakshmi J",      "lakshmi@example.com",  "Pune"),
        ("Rajesh C",       "rajesh@example.com",   "Delhi"),
        ("Pooja H",        "pooja@example.com",    "Bangalore"),
        ("Manoj F",        "manoj@example.com",    "Chennai"),
        ("Deepa W",        "deepa@example.com",    "Coimbatore"),
        ("Sanjay Q",       "sanjay@example.com",   "Mumbai"),
        ("Riya Z",         "riya@example.com",     "Hyderabad"),
    ]
    base_date = datetime(2023, 1, 1)
    customer_rows = [
        (name, email, city,
         (base_date + timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d"))
        for name, email, city in customers
    ]
    cursor.executemany(
        "INSERT INTO customers (name, email, city, joined_date) VALUES (?, ?, ?, ?)",
        customer_rows
    )

    # Sample products
    products = [
        ("iPhone 15",           "Electronics",  89999, 50),
        ("Samsung Galaxy S24",  "Electronics",  79999, 40),
        ("Sony Headphones",     "Electronics",  12999, 100),
        ("Nike Running Shoes",  "Footwear",      8999, 200),
        ("Adidas T-Shirt",      "Clothing",      2499, 300),
        ("Python Book",         "Books",          799, 150),
        ("LangChain Guide",     "Books",          999, 120),
        ("Whey Protein 1kg",    "Fitness",       2999, 80),
        ("Yoga Mat",            "Fitness",       1499, 60),
        ("Laptop Stand",        "Accessories",   1999, 90),
        ("Mechanical Keyboard", "Accessories",   5999, 45),
        ("Wireless Mouse",      "Accessories",   2499, 110),
        ("HDMI Cable",          "Accessories",    499, 250),
        ("Coffee Maker",        "Appliances",    3999, 35),
        ("Air Purifier",        "Appliances",   12999, 25),
    ]
    cursor.executemany(
        "INSERT INTO products (name, category, price, stock) VALUES (?, ?, ?, ?)",
        products
    )

    # Sample orders — 100 rows
    random.seed(42)
    order_rows = []
    for _ in range(100):
        customer_id  = random.randint(1, 20)
        product_id   = random.randint(1, 15)
        quantity     = random.randint(1, 3)
        price        = products[product_id - 1][2]
        total_amount = round(price * quantity, 2)
        order_date   = (base_date + timedelta(days=random.randint(0, 365))).strftime("%Y-%m-%d")
        order_rows.append((customer_id, product_id, quantity, total_amount, order_date))

    cursor.executemany(
        "INSERT INTO orders (customer_id, product_id, quantity, total_amount, order_date) VALUES (?, ?, ?, ?, ?)",
        order_rows
    )

    conn.commit()
    conn.close()
    print(f"✅ Database created at: {db_path}")
    return db_path


def get_schema_info() -> str:
    """Returns human-readable schema for the LLM system prompt."""
    db_path = get_db_path()
    conn    = sqlite3.connect(db_path)
    cursor  = conn.cursor()

    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
    tables = cursor.fetchall()

    schema_parts = []
    for (table_name,) in tables:
        cursor.execute(f"PRAGMA table_info({table_name})")
        columns = cursor.fetchall()
        col_desc = ", ".join(f"{col[1]} ({col[2]})" for col in columns)
        cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
        count = cursor.fetchone()[0]
        schema_parts.append(f"Table '{table_name}' ({count} rows): {col_desc}")

    conn.close()
    return "\n".join(schema_parts)