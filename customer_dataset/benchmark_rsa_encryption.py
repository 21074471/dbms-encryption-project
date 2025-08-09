import pandas as pd
import mysql.connector
from Crypto.PublicKey import RSA
from Crypto.Cipher import PKCS1_OAEP
import time
import psutil
import os
import csv

# === CONFIGURATION ===
CSV_PATH = "/Users/_zjie0803/Downloads/dbms-encryption-project/customer_dataset/customers-100000.csv"
RESULTS_FILE = "/Users/_zjie0803/Downloads/dbms-encryption-project/customer_dataset/rsa_benchmark_results.csv"
PRIVATE_KEY_PATH = "rsa_private.pem"
PUBLIC_KEY_PATH = "rsa_public.pem"
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '12345678',
    'database': 'customer_encryption_benchmark'
}

# === 1. Generate or Load RSA Key Pair (2048 bits) ===
if not os.path.exists(PRIVATE_KEY_PATH) or not os.path.exists(PUBLIC_KEY_PATH):
    key = RSA.generate(2048)
    private_key = key.export_key()
    public_key = key.publickey().export_key()
    with open(PRIVATE_KEY_PATH, 'wb') as f:
        f.write(private_key)
    with open(PUBLIC_KEY_PATH, 'wb') as f:
        f.write(public_key)

with open(PRIVATE_KEY_PATH, 'rb') as f:
    private_key = RSA.import_key(f.read())
with open(PUBLIC_KEY_PATH, 'rb') as f:
    public_key = RSA.import_key(f.read())

cipher_rsa = PKCS1_OAEP.new(public_key)
decipher_rsa = PKCS1_OAEP.new(private_key)

# === 2. Load Dataset ===
df = pd.read_csv(CSV_PATH)

# === 3. Connect to Database ===
conn = mysql.connector.connect(**DB_CONFIG)
cursor = conn.cursor()

# Create a new table for RSA-encrypted data
cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers_encrypted_rsa (
        id INT AUTO_INCREMENT PRIMARY KEY,
        customer_id VARBINARY(512),
        first_name VARBINARY(512),
        last_name VARBINARY(512),
        company VARBINARY(512),
        city VARBINARY(512),
        country VARBINARY(512),
        phone1 VARBINARY(512),
        phone2 VARBINARY(512),
        email VARBINARY(512),
        subscription_date VARBINARY(512),
        website VARBINARY(512)
    )
""")

insert_query = """
    INSERT INTO customers_encrypted_rsa (
        customer_id, first_name, last_name, company, city, country,
        phone1, phone2, email, subscription_date, website
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

# === 4. Encrypt Helper Function ===
def rsa_encrypt(text: str) -> bytes:
    # RSA has a size limit (~190 bytes), truncate longer input for now
    if len(text.encode()) > 190:
        text = text[:90]
    return cipher_rsa.encrypt(text.encode())

def rsa_decrypt(ciphertext: bytes) -> str:
    return decipher_rsa.decrypt(ciphertext).decode()

# === 5. Benchmark Insertion ===
print("Starting RSA encryption and insertion benchmark...")

start_time = time.time()
cpu_percent_before = psutil.cpu_percent(interval=None)
total_cipher_bytes = 0

for _, row in df.iterrows():
    encrypted_row = []
    for value in row[1:]:  # Skip index
        if pd.notnull(value):
            encrypted = rsa_encrypt(str(value))
            encrypted_row.append(encrypted)
            total_cipher_bytes += len(encrypted)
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

# === 6. Benchmark Query + Decryption ===
print("\nStarting RSA decryption benchmark...")

start_time = time.time()
cursor.execute("SELECT customer_id, first_name, last_name, company, city, country, phone1, phone2, email, subscription_date, website FROM customers_encrypted_rsa")
rows = cursor.fetchall()

for row in rows:
    _ = [rsa_decrypt(col) if col is not None else None for col in row]

end_time = time.time()
query_time = end_time - start_time

print(f"\n--- QUERY BENCHMARK ---")
print(f"Time taken to query + decrypt {len(rows)} records: {query_time:.2f} seconds")

# === 7. Export Benchmark Results ===
fieldnames = ["Method", "Records", "Insert Time (s)", "Query Time (s)", "CPU Usage (%)", "Cipher Text Size (MB)"]
file_exists = os.path.isfile(RESULTS_FILE)

with open(RESULTS_FILE, mode="a", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    if not file_exists:
        writer.writeheader()
    writer.writerow({
        "Method": "RSA-2048",
        "Records": len(df),
        "Insert Time (s)": round(insert_time, 2),
        "Query Time (s)": round(query_time, 2),
        "CPU Usage (%)": round(cpu_percent_after, 2),
        "Cipher Text Size (MB)": round(ciphertext_size_mb, 2)
    })

print(f"\nBenchmark results saved to '{RESULTS_FILE}'")

# === 8. Clean up ===
cursor.close()
conn.close()
