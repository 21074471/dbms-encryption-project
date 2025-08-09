import time
import base64
import csv
import os
import random
import string
from cryptography.fernet import Fernet
from rsa_utils import load_rsa_keys, rsa_encrypt, rsa_decrypt
from aes_utils import encrypt_aes_cbc, decrypt_aes_cbc, generate_key_from_password
from hybrid_utils import hybrid_encrypt, hybrid_decrypt
import mysql.connector

# Load RSA keys (PyCryptodome-compatible)
private_key, public_key = load_rsa_keys()

# Load Fernet key or generate one
FERNET_KEY_FILE = "fernet.key"
if not os.path.exists(FERNET_KEY_FILE):
    key = Fernet.generate_key()
    with open(FERNET_KEY_FILE, 'wb') as f:
        f.write(key)
else:
    with open(FERNET_KEY_FILE, 'rb') as f:
        key = f.read()

fernet = Fernet(key)

# Generate AES key once using a static password
aes_key = generate_key_from_password("benchmark-password")

# Generate random string
def random_string(length=50):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

# Connect to MySQL (for insert/query benchmarks)
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="12345678",  # Modify with your MySQL password
    database="encryption_demo"  # Modify with your database name
)
cursor = conn.cursor()

# Benchmark one method
def benchmark_method(name, encrypt_func, decrypt_func, iterations=50):
    encrypt_times = []
    decrypt_times = []
    insert_times = []
    query_times = []
    sizes = []

    for _ in range(iterations):
        message = random_string(50)

        # Encrypt
        start = time.time()
        ciphertext = encrypt_func(message)
        encrypt_time = time.time() - start

        # Decrypt
        start = time.time()
        decrypted = decrypt_func(ciphertext)
        decrypt_time = time.time() - start

        # Measure Insert Time
        start = time.time()
        cursor.execute("INSERT INTO secure_data (name, notes) VALUES (%s, %s)", (ciphertext, ciphertext))
        conn.commit()
        insert_time = time.time() - start

        # Measure Query Time
        start = time.time()
        cursor.execute("SELECT * FROM secure_data WHERE name = %s", (ciphertext,))
        cursor.fetchall()  # We just fetch the data for benchmarking
        query_time = time.time() - start

        # Size of the ciphertext
        if isinstance(ciphertext, str):
            size = len(ciphertext.encode())
        else:
            size = len(ciphertext)

        # Collecting the results
        encrypt_times.append(encrypt_time)
        decrypt_times.append(decrypt_time)
        insert_times.append(insert_time)
        query_times.append(query_time)
        sizes.append(size)

    # Return the benchmarking results
    return {
        "Method": name,
        "Avg Encrypt Time (s)": round(sum(encrypt_times)/iterations, 6),
        "Avg Decrypt Time (s)": round(sum(decrypt_times)/iterations, 6),
        "Avg Insert Time (s)": round(sum(insert_times)/iterations, 6),
        "Avg Query Time (s)": round(sum(query_times)/iterations, 6),
        "Avg Cipher Size (B)": round(sum(sizes)/iterations)
    }

# Wrap Fernet functions
def f_encrypt(msg):
    return fernet.encrypt(msg.encode())

def f_decrypt(cipher):
    return fernet.decrypt(cipher).decode()

# Wrap RSA functions
def r_encrypt(msg):
    return rsa_encrypt(public_key, msg)

def r_decrypt(cipher):
    return rsa_decrypt(private_key, cipher)

# Wrap AES-CBC functions
def a_encrypt(msg):
    return encrypt_aes_cbc(msg, aes_key)

def a_decrypt(cipher):
    return decrypt_aes_cbc(cipher, aes_key)

# Wrap Hybrid functions
def h_encrypt(msg):
    return hybrid_encrypt(public_key, msg)

def h_decrypt(cipher):
    return hybrid_decrypt(private_key, cipher)

# Run benchmarks
results = []
results.append(benchmark_method("Fernet", f_encrypt, f_decrypt))
results.append(benchmark_method("RSA", r_encrypt, r_decrypt))
results.append(benchmark_method("AES-CBC", a_encrypt, a_decrypt))
results.append(benchmark_method("Hybrid", h_encrypt, h_decrypt))

# Print results
print("\nBenchmark Results:")
print(f"{'Method':<10} {'Encrypt Time':<15} {'Decrypt Time':<15} {'Insert Time':<15} {'Query Time':<15} {'Cipher Size':<15}")
for row in results:
    print(f"{row['Method']:<10} {row['Avg Encrypt Time (s)']:<15} {row['Avg Decrypt Time (s)']:<15} {row['Avg Insert Time (s)']:<15} {row['Avg Query Time (s)']:<15} {row['Avg Cipher Size (B)']:<15}")

# Write to CSV
with open("benchmark_results.csv", "w", newline='') as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

print("\nResults saved to benchmark_results.csv")

# Close MySQL connection
cursor.close()
conn.close()
