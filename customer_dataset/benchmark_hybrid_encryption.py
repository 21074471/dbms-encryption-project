import pandas as pd
import mysql.connector
from Crypto.PublicKey import RSA
from Crypto.Cipher import AES, PKCS1_OAEP
from Crypto.Random import get_random_bytes
import base64
import time
import psutil
import os
import csv
from Crypto.Util.Padding import pad, unpad

# === CONFIGURATION ===
CSV_PATH = "/Users/_zjie0803/Downloads/dbms-encryption-project/customer_dataset/customers-100000.csv"
RESULTS_FILE = "/Users/_zjie0803/Downloads/dbms-encryption-project/customer_dataset/hybrid_benchmark_results.csv"
PRIVATE_KEY_PATH = "rsa_private.pem"
PUBLIC_KEY_PATH = "rsa_public.pem"
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '12345678',
    'database': 'customer_encryption_benchmark'
}

# === Load RSA Key Pair ===
with open(PRIVATE_KEY_PATH, 'rb') as f:
    private_key = RSA.import_key(f.read())
with open(PUBLIC_KEY_PATH, 'rb') as f:
    public_key = RSA.import_key(f.read())

rsa_cipher = PKCS1_OAEP.new(public_key)
rsa_decipher = PKCS1_OAEP.new(private_key)

# === Load Dataset ===
df = pd.read_csv(CSV_PATH)

# === Connect to Database ===
conn = mysql.connector.connect(**DB_CONFIG)
cursor = conn.cursor()

# Create table for hybrid encryption
cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers_encrypted_hybrid (
        id INT AUTO_INCREMENT PRIMARY KEY,
        encrypted_aes_key VARBINARY(512),
        iv VARBINARY(16),
        customer_id LONGBLOB,
        first_name LONGBLOB,
        last_name LONGBLOB,
        company LONGBLOB,
        city LONGBLOB,
        country LONGBLOB,
        phone1 LONGBLOB,
        phone2 LONGBLOB,
        email LONGBLOB,
        subscription_date LONGBLOB,
        website LONGBLOB
    )
""")

insert_query = """
    INSERT INTO customers_encrypted_hybrid (
        encrypted_aes_key, iv, customer_id, first_name, last_name, company, city, country,
        phone1, phone2, email, subscription_date, website
    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

# === Hybrid Encryption Functions ===
def hybrid_encrypt_row(row):
    aes_key = get_random_bytes(32)  # AES-256
    iv = get_random_bytes(16)
    aes_cipher = AES.new(aes_key, AES.MODE_CBC, iv)

    encrypted_aes_key = rsa_cipher.encrypt(aes_key)

    encrypted_data = []
    for value in row[1:]:
        if pd.notnull(value):
            padded = pad(str(value).encode(), AES.block_size)
            ciphertext = aes_cipher.encrypt(padded)
            encrypted_data.append(ciphertext)
        else:
            encrypted_data.append(None)

    return encrypted_aes_key, iv, encrypted_data

def hybrid_decrypt_row(encrypted_aes_key, iv, row_data):
    aes_key = rsa_decipher.decrypt(encrypted_aes_key)
    aes_cipher = AES.new(aes_key, AES.MODE_CBC, iv)
    decrypted = []

    for col in row_data:
        if col is not None:
            decrypted.append(unpad(aes_cipher.decrypt(col), AES.block_size).decode())
        else:
            decrypted.append(None)
    return decrypted

# === Benchmark Insert ===
print("Starting Hybrid encryption + insertion benchmark...")

start_time = time.time()
cpu_before = psutil.cpu_percent(interval=None)
total_cipher_bytes = 0

for _, row in df.iterrows():
    encrypted_aes_key, iv, encrypted_row = hybrid_encrypt_row(row)
    total_cipher_bytes += len(encrypted_aes_key) + len(iv)
    total_cipher_bytes += sum(len(col) for col in encrypted_row if col is not None)

    values = [encrypted_aes_key, iv] + encrypted_row
    cursor.execute(insert_query, values)

conn.commit()
end_time = time.time()
cpu_after = psutil.cpu_percent(interval=1)

insert_time = end_time - start_time
ciphertext_size_mb = total_cipher_bytes / 1024 / 1024

print(f"\n--- INSERTION BENCHMARK ---")
print(f"Time taken to insert {len(df)} records: {insert_time:.2f} seconds")
print(f"CPU usage during insertion: {cpu_after:.2f}%")
print(f"Total ciphertext size: {ciphertext_size_mb:.2f} MB")

# === Benchmark Query + Decrypt ===
print("\nStarting Hybrid decryption benchmark...")

start_time = time.time()
cursor.execute("SELECT encrypted_aes_key, iv, customer_id, first_name, last_name, company, city, country, phone1, phone2, email, subscription_date, website FROM customers_encrypted_hybrid")
rows = cursor.fetchall()

for row in rows:
    encrypted_aes_key = row[0]
    iv = row[1]
    encrypted_fields = row[2:]
    _ = hybrid_decrypt_row(encrypted_aes_key, iv, encrypted_fields)

end_time = time.time()
query_time = end_time - start_time

print(f"\n--- QUERY BENCHMARK ---")
print(f"Time taken to query + decrypt {len(rows)} records: {query_time:.2f} seconds")

# === Save Benchmark Results ===
fieldnames = ["Method", "Records", "Insert Time (s)", "Query Time (s)", "CPU Usage (%)", "Cipher Text Size (MB)"]
file_exists = os.path.isfile(RESULTS_FILE)

with open(RESULTS_FILE, mode="a", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=fieldnames)
    if not file_exists:
        writer.writeheader()
    writer.writerow({
        "Method": "Hybrid (AES + RSA)",
        "Records": len(df),
        "Insert Time (s)": round(insert_time, 2),
        "Query Time (s)": round(query_time, 2),
        "CPU Usage (%)": round(cpu_after, 2),
        "Cipher Text Size (MB)": round(ciphertext_size_mb, 2)
    })

print(f"\nBenchmark results saved to '{RESULTS_FILE}'")

cursor.close()
conn.close()
