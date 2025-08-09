import pandas as pd
import mysql.connector
from cryptography.fernet import Fernet
import time
import psutil
import os
import csv

# === CONFIGURATION ===
CSV_PATH = "/Users/_zjie0803/Downloads/dbms-encryption-project/customer_dataset/customers-100000.csv"
KEY_PATH = "fernet.key"
RESULTS_FILE = "/Users/_zjie0803/Downloads/dbms-encryption-project/customer_dataset/fernet_benchmark_results.csv"
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '12345678',
    'database': 'customer_encryption_benchmark'
}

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

insert_query = """
    INSERT INTO customers_encrypted (
        customer_id, first_name, last_name, company, city, country,
        phone1, phone2, email, subscription_date, website
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

# === 4. Benchmark Insertion ===
print("Starting Fernet encryption and insertion benchmark...")

start_time = time.time()
cpu_percent_before = psutil.cpu_percent(interval=None)
total_cipher_bytes = 0

for _, row in df.iterrows():
    encrypted_row = []
    for value in row[1:]:  # Skip the index
        if pd.notnull(value):
            ciphertext = fernet.encrypt(str(value).encode())
            encrypted_row.append(ciphertext)
            total_cipher_bytes += len(ciphertext)
        else:
            encrypted_row.append(None)
    cursor.execute(insert_query, encrypted_row)

conn.commit()
end_time = time.time()
cpu_percent_after = psutil.cpu_percent(interval=1)

insert_time = end_time - start_time
ciphertext_size_mb = total_cipher_bytes / 1024 / 1024

print(f"\n--- INSERTION BENCHMARK ---")
print(f"Time taken to insert {len(df)} records: {insert_time:.2f} seconds")
print(f"CPU usage during insertion: {cpu_percent_after:.2f}%")
print(f"Total ciphertext size: {ciphertext_size_mb:.2f} MB")

# === 5. Benchmark Query + Decryption ===
print("\nStarting Fernet decryption benchmark...")

start_time = time.time()
cursor.execute("SELECT customer_id, first_name, last_name, company, city, country, phone1, phone2, email, subscription_date, website FROM customers_encrypted")
rows = cursor.fetchall()

for row in rows:
    _ = [fernet.decrypt(col).decode() if col is not None else None for col in row]

end_time = time.time()
query_time = end_time - start_time

print(f"\n--- QUERY BENCHMARK ---")
print(f"Time taken to query + decrypt {len(rows)} records: {query_time:.2f} seconds")

# === 6. Export Benchmark Results ===
fieldnames = ["Method", "Records", "Insert Time (s)", "Query Time (s)", "CPU Usage (%)", "Cipher Text Size (MB)"]
file_exists = os.path.isfile(RESULTS_FILE)

with open(RESULTS_FILE, mode="a", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    if not file_exists:
        writer.writeheader()
    writer.writerow({
        "Method": "Fernet",
        "Records": len(df),
        "Insert Time (s)": round(insert_time, 2),
        "Query Time (s)": round(query_time, 2),
        "CPU Usage (%)": round(cpu_percent_after, 2),
        "Cipher Text Size (MB)": round(ciphertext_size_mb, 2)
    })

print(f"\nBenchmark results saved to '{RESULTS_FILE}'")

# === 7. Clean up ===
cursor.close()
conn.close()
