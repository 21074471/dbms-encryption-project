import pandas as pd
import mysql.connector
from cryptography.fernet import Fernet

# === CONFIGURATION ===
CSV_PATH = "/Users/_zjie0803/Downloads/dbms-encryption-project/customer_dataset/customers-100000.csv"
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '12345678',
    'database': 'customer_encryption_benchmark'
}
KEY_PATH = "fernet.key"

# === 1. Load or Generate Fernet Key ===
try:
    with open(KEY_PATH, "rb") as f:
        key = f.read()
except FileNotFoundError:
    key = Fernet.generate_key()
    with open(KEY_PATH, "wb") as f:
        f.write(key)

fernet = Fernet(key)

# === 2. Load Dataset ===
df = pd.read_csv(CSV_PATH)

# === 3. Connect to Database ===
conn = mysql.connector.connect(**DB_CONFIG)
cursor = conn.cursor()

# === 4. Encrypt and Insert ===
insert_query = """
    INSERT INTO customers_encrypted (
        customer_id, first_name, last_name, company, city, country,
        phone1, phone2, email, subscription_date, website
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

for _, row in df.iterrows():
    encrypted_row = [
        fernet.encrypt(str(value).encode()) if pd.notnull(value) else None
        for value in row[1:]  # Skip the Index column
    ]
    cursor.execute(insert_query, encrypted_row)

    # Optional: Print progress every 10,000 rows
    if (_ + 1) % 10000 == 0:
        print(f"{_ + 1} records encrypted and inserted.")

conn.commit()
print("All data encrypted and inserted successfully.")

# === 5. Close Connection ===
cursor.close()
conn.close()
