import pandas as pd
import mysql.connector
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
import time
import psutil
import os
import csv

# === CONFIGURATION ===
CSV_PATH = "/Users/_zjie0803/Downloads/dbms-encryption-project/customer_dataset/customers-100000.csv"
KEY_PATH = "aes.key"
RESULTS_FILE = "/Users/_zjie0803/Downloads/dbms-encryption-project/customer_dataset/aes_benchmark_results.csv"
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '12345678',
    'database': 'customer_encryption_benchmark'
}

# === 1. Load or Generate AES Key (256-bit) ===
try:
    with open(KEY_PATH, "rb") as f:
        key = f.read()
except FileNotFoundError:
    key = get_random_bytes(32)
    with open(KEY_PATH, "wb") as f:
        f.write(key)

# === 2. Load Dataset ===
df = pd.read_csv(CSV_PATH)

# === 3. Connect to Database ===
conn = mysql.connector.connect(**DB_CONFIG)
cursor = conn.cursor()

# Create a new table for AES-encrypted data
cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers_encrypted_aes (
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
    INSERT INTO customers_encrypted_aes (
        customer_id, first_name, last_name, company, city, country,
        phone1, phone2, email, subscription_date, website
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

# === AES Helper Functions ===
def encrypt_aes_cbc(plaintext: str, key: bytes) -> bytes:
    iv = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv)
    padded = pad(plaintext.encode(), AES.block_size)
    ciphertext = cipher.encrypt(padded)
    return iv + ciphertext  # prepend IV for later decryption

def decrypt_aes_cbc(ciphertext: bytes, key: bytes) -> str:
    iv = ciphertext[:16]
    encrypted_data = ciphertext[16:]
    cipher = AES.new(key, AES.MODE_CBC, iv)
    padded_plaintext = cipher.decrypt(encrypted_data)
    return unpad(padded_plaintext, AES.block_size).decode()

# === 4. Benchmark Insertion ===
print("Starting AES encryption and insertion benchmark...")

start_time = time.time()
cpu_percent_before = psutil.cpu_percent(interval=None)
total_cipher_bytes = 0

for _, row in df.iterrows():
    encrypted_row = []
    for value in row[1:]:  # Skip index
        if pd.notnull(value):
            encrypted = encrypt_aes_cbc(str(value), key)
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

# === 5. Benchmark Query + Decryption ===
print("\nStarting AES decryption benchmark...")

start_time = time.time()
cursor.execute("SELECT customer_id, first_name, last_name, company, city, country, phone1, phone2, email, subscription_date, website FROM customers_encrypted_aes")
rows = cursor.fetchall()

for row in rows:
    _ = [decrypt_aes_cbc(col, key) if col is not None else None for col in row]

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
        "Method": "AES-CBC",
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
